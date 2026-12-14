"""Accounts for Tango: sign-in, private decks and synced progress.

Turned on with ACCOUNTS_ENABLED=true. Without it, Tango works exactly as before
(one person, decks read from GitHub or local JSON files).

Who you are comes from App Service's built-in sign-in ("Easy Auth"), which puts
the signed-in person's ID in the X-MS-CLIENT-PRINCIPAL header. The browser can
never choose the ID: the header is only trusted when App Service sign-in is on.

Where data lives:
  * Decks and words: Azure Cosmos DB for Table (COSMOS_TABLE_ENDPOINT), or a
    local JSON file for development.
      decks  PartitionKey = user ID, RowKey = deck ID
      words  PartitionKey = "<user ID>_<deck ID>", RowKey = hash of the word
      users  PartitionKey = "user", RowKey = user ID
  * Progress (study log, settings, mascot...): one JSON file per person in Blob
    storage, users/<user ID>/progress.json. Undo copies of imports sit next to it.
"""
import base64
import hashlib
from i18n import t
import json
import os
import re
import secrets
import threading
import time
import unicodedata
from functools import wraps
from pathlib import Path
from urllib.parse import quote

from flask import (
    Blueprint,
    Response,
    current_app,
    g,
    jsonify,
    redirect,
    render_template,
    request,
)
from itsdangerous import BadSignature, URLSafeTimedSerializer

ACCOUNTS_ENABLED = os.getenv("ACCOUNTS_ENABLED", "").strip().lower() in ("1", "true", "yes")
OWNER_EMAIL = os.getenv("OWNER_EMAIL", "").strip().lower()
ALLOWED_EMAILS = {
    email.strip().lower()
    for email in re.split(r"[,;\s]+", os.getenv("ALLOWED_EMAILS", ""))
    if email.strip()
}
if OWNER_EMAIL:
    ALLOWED_EMAILS.add(OWNER_EMAIL)
# "open": anyone who signs up in the External ID tenant gets their own Tango profile.
# "invite": only OWNER_EMAIL and ALLOWED_EMAILS (everyone else sees 招待されていません).
# Missing or unknown = "invite", so nothing opens up by accident; setup-accounts.ps1 sets it.
SIGNUP_MODE = "open" if os.getenv("ACCOUNTS_SIGNUP_MODE", "").strip().lower() == "open" else "invite"
# Local development only: pretend this email is signed in (never set on Azure).
DEV_USER_EMAIL = os.getenv("DEV_USER_EMAIL", "").strip().lower()
COSMOS_TABLE_ENDPOINT = os.getenv("COSMOS_TABLE_ENDPOINT", "").strip()
LOCAL_STORE_DIR = Path(os.getenv("ACCOUNTS_LOCAL_DIR", Path(__file__).resolve().parent / ".accounts-local"))

DECK_COLORS = ("sakura", "peach", "sand", "cocoa")
# The four original decks keep their IDs so existing study history still matches.
LEGACY_DECKS = [
    ("main", "My vocabulary", "sakura", False, "db.json"),
    ("common", "Common", "peach", False, "common.json"),
    ("school", "School", "sand", False, "school.json"),
    ("stations", "駅名", "cocoa", True, "stations.json"),
]
LEGACY_FILENAMES = {deck_id: filename for deck_id, _, _, _, filename in LEGACY_DECKS}
MAX_IMPORT_WORDS = 5000
MAX_DECKS = 50

bp = Blueprint("accounts", __name__)
_legacy_reader = None
_lock = threading.RLock()


# --------------------------------------------------------------------------- who is signed in

def _decode_principal(header_value):
    """Azure's X-MS-CLIENT-PRINCIPAL header (base64 JSON) as a simple {claim name: value} dict."""
    try:
        padded = header_value + "=" * (-len(header_value) % 4)
        data = json.loads(base64.b64decode(padded).decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        return {}
    claims = {}
    for claim in data.get("claims") or []:
        typ, val = claim.get("typ"), claim.get("val")
        if typ and val is not None:
            claims.setdefault(typ, val)
    return claims


def current_user():
    """The signed-in person as {"id", "email", "given_name"}, or None.

    given_name is the first name saved on the account in the External ID tenant
    (optional claim on the ID token). It is "" when the account has none."""
    if "tango_user" in g:
        return g.tango_user
    user = None
    # App Service sets WEBSITE_AUTH_ENABLED when its sign-in is on; only then are the
    # X-MS-CLIENT-PRINCIPAL headers written by Azure rather than by the browser.
    if _azure_sign_in_on():
        claims = _decode_principal(request.headers.get("X-MS-CLIENT-PRINCIPAL", ""))
        user_id = (
            claims.get("http://schemas.microsoft.com/identity/claims/objectidentifier")
            or claims.get("oid")
            or request.headers.get("X-MS-CLIENT-PRINCIPAL-ID", "")
        )
        email = (
            claims.get("emails")
            or claims.get("email")
            or claims.get("http://schemas.xmlsoap.org/ws/2005/05/identity/claims/emailaddress")
            or claims.get("preferred_username")
            or request.headers.get("X-MS-CLIENT-PRINCIPAL-NAME", "")
        )
        given_name = (
            claims.get("given_name")
            or claims.get("http://schemas.xmlsoap.org/ws/2005/05/identity/claims/givenname")
            or ""
        )
        if user_id:
            user = {"id": _safe_key(user_id), "email": str(email or "").strip().lower(),
                    "given_name": _clean_name(given_name)}
    elif DEV_USER_EMAIL:
        user = {"id": "dev-" + hashlib.sha1(DEV_USER_EMAIL.encode()).hexdigest()[:16], "email": DEV_USER_EMAIL,
                "given_name": _clean_name(os.getenv("DEV_USER_GIVEN_NAME", ""))}
    # Azure didn't say who this is: try Tango's own login cookie (see below).
    if user is None and _azure_sign_in_on():
        user = _user_from_login_cookie()
    g.tango_user = user
    return user


def _azure_sign_in_on():
    # App Service sets this when its sign-in is switched on.
    return os.getenv("WEBSITE_AUTH_ENABLED", "").lower() == "true"


# --------------------------------------------------------------------------- staying signed in
# Azure's sign-in can forget you after a few hours. So whenever Azure does know you,
# Tango also gives your browser its own login cookie, signed so nobody can fake or
# change it. If Azure forgets you, Tango reads that cookie instead. Each visit
# starts the 90 days again. Logging out deletes it.

LOGIN_COOKIE = "tango_login"
LOGIN_DAYS = 90
_login_signer = None


def _get_login_signer():
    """The tool that signs and checks the cookie. Its secret key is made once and
    kept in storage, so every server restart uses the same key."""
    global _login_signer
    if _login_signer is None:
        key_file = "app/login-cookie-key.txt"
        key, _ = store().blob_get(key_file)
        if key is None:
            try:
                store().blob_put(key_file, secrets.token_hex(32).encode("utf-8"), "new")
            except ConflictError:
                pass  # another request made the key at the same moment; use that one
            key, _ = store().blob_get(key_file)
        _login_signer = URLSafeTimedSerializer(key.decode("utf-8"), salt="tango-login")
    return _login_signer


def _user_from_login_cookie():
    """The person in Tango's login cookie, or None if there is none, or it's
    too old, or it was changed."""
    value = request.cookies.get(LOGIN_COOKIE)
    if not value:
        return None
    try:
        saved = _get_login_signer().loads(value, max_age=LOGIN_DAYS * 24 * 60 * 60)
    except BadSignature:  # changed by hand, signed with another key, or too old
        return None
    except Exception:  # storage not reachable: act as signed out rather than crash
        current_app.logger.exception("Could not check the login cookie")
        return None
    if not isinstance(saved, dict) or not saved.get("id"):
        return None
    return {"id": _safe_key(saved["id"]), "email": str(saved.get("email") or "").lower(),
            "given_name": _clean_name(saved.get("given_name"))}


def remember_login(response):
    """after_request: give (or renew) the login cookie to anyone signed in and allowed."""
    if not ACCOUNTS_ENABLED or not _azure_sign_in_on():
        return response
    if request.path == "/logout":  # logging out deletes the cookie; don't put it back
        return response
    user = g.get("tango_user")
    if not user or not is_allowed(user):
        return response
    try:
        value = _get_login_signer().dumps(user)
    except Exception:  # storage not reachable: skip it this time
        current_app.logger.exception("Could not make the login cookie")
        return response
    # httponly: page scripts can't read it. secure: only sent over https.
    response.set_cookie(LOGIN_COOKIE, value, max_age=LOGIN_DAYS * 24 * 60 * 60,
                        httponly=True, secure=True, samesite="Lax")
    return response


def _clean_name(value):
    # One line, no control characters, short enough for the splash.
    name = re.sub(r"[\x00-\x1f\x7f]", "", str(value or "")).strip()
    return name[:40]


def is_allowed(user):
    """May this person use Tango? Everyone in "open" mode; otherwise only invited emails."""
    if not user:
        return False
    if SIGNUP_MODE == "open":
        return True
    return bool(user["email"] and user["email"] in ALLOWED_EMAILS)


def is_owner(user):
    return bool(user and OWNER_EMAIL and user["email"] == OWNER_EMAIL)


def _safe_key(value):
    # Table keys can't hold / \ # ? or control characters.
    return re.sub(r"[/\\#?\x00-\x1f\x7f]", "_", str(value))[:200]


PUBLIC_PREFIXES = ("/static/", "/login", "/not-invited", "/api/health")
PUBLIC_PATHS = {"/sw.js", "/manifest.json", "/favicon.ico"}


def gate():
    """before_request: everything except the login page needs an allowed account."""
    if not ACCOUNTS_ENABLED:
        return None
    path = request.path
    if path in PUBLIC_PATHS or path.startswith(PUBLIC_PREFIXES):
        return None
    user = current_user()
    wants_page = request.method == "GET" and not path.startswith("/api/")
    if user is None:
        if wants_page:
            return redirect("/login?next=" + quote(request.full_path.rstrip("?"), safe="/?=&"))
        return jsonify({"error": t("auth.signIn"), "login": "/login"}), 401
    if not is_allowed(user):
        if wants_page:
            return redirect("/not-invited")
        return jsonify({"error": t("auth.notInvited")}), 403
    return None


# --------------------------------------------------------------------------- storage backends

class LocalStore:
    """Development stand-in for Cosmos DB and Blob storage: JSON files on disk."""

    def __init__(self, folder):
        self.folder = Path(folder)
        self.folder.mkdir(parents=True, exist_ok=True)
        self.table_file = self.folder / "tables.json"

    def _load(self):
        if self.table_file.exists():
            return json.loads(self.table_file.read_text(encoding="utf-8"))
        return {}

    def _save(self, data):
        tmp = self.table_file.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        tmp.replace(self.table_file)

    def get(self, table, pk, rk):
        with _lock:
            return self._load().get(table, {}).get(pk, {}).get(rk)

    def query(self, table, pk):
        with _lock:
            return list(self._load().get(table, {}).get(pk, {}).values())

    def upsert_many(self, table, entities):
        with _lock:
            data = self._load()
            for entity in entities:
                data.setdefault(table, {}).setdefault(entity["PartitionKey"], {})[entity["RowKey"]] = dict(entity)
            self._save(data)

    def delete_many(self, table, pk, rks):
        with _lock:
            data = self._load()
            rows = data.get(table, {}).get(pk, {})
            for rk in rks:
                rows.pop(rk, None)
            self._save(data)

    def blob_get(self, name):
        path = self.folder / "blobs" / name
        if not path.exists():
            return None, None
        raw = path.read_bytes()
        return raw, hashlib.sha1(raw).hexdigest()

    def blob_put(self, name, raw, etag=None):
        """etag None = overwrite; "new" = only if absent; otherwise must match."""
        with _lock:
            path = self.folder / "blobs" / name
            current = path.read_bytes() if path.exists() else None
            if etag == "new" and current is not None:
                raise ConflictError()
            if etag not in (None, "new") and (current is None or hashlib.sha1(current).hexdigest() != etag):
                raise ConflictError()
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)
            return hashlib.sha1(raw).hexdigest()

    def blob_delete(self, name):
        path = self.folder / "blobs" / name
        if path.exists():
            path.unlink()

    def check(self):
        return "local files"


class AzureStore:
    """Cosmos DB for Table + Blob storage, signed in with the app's managed identity."""

    def __init__(self):
        from azure.data.tables import TableServiceClient
        from azure.identity import DefaultAzureCredential

        self.credential = DefaultAzureCredential()
        self.service = TableServiceClient(endpoint=COSMOS_TABLE_ENDPOINT, credential=self.credential)
        self.blob_account = os.getenv("AZURE_STORAGE_ACCOUNT_URL")
        self.blob_container = os.getenv("AZURE_STORAGE_CONTAINER_NAME")
        self._tables = {}

    def _table(self, name):
        if name not in self._tables:
            self._tables[name] = self.service.get_table_client(name)
        return self._tables[name]

    @staticmethod
    def _plain(entity):
        return {key: value for key, value in dict(entity).items()}

    def get(self, table, pk, rk):
        from azure.core.exceptions import ResourceNotFoundError
        try:
            return self._plain(self._table(table).get_entity(partition_key=pk, row_key=rk))
        except ResourceNotFoundError:
            return None

    def query(self, table, pk):
        rows = self._table(table).query_entities("PartitionKey eq @pk", parameters={"pk": pk})
        return [self._plain(row) for row in rows]

    def upsert_many(self, table, entities):
        from azure.data.tables import UpdateMode
        client = self._table(table)
        by_pk = {}
        for entity in entities:
            by_pk.setdefault(entity["PartitionKey"], []).append(entity)
        for group in by_pk.values():
            for start in range(0, len(group), 100):  # a transaction holds at most 100 rows
                client.submit_transaction(
                    [("upsert", entity, {"mode": UpdateMode.REPLACE}) for entity in group[start:start + 100]]
                )

    def delete_many(self, table, pk, rks):
        client = self._table(table)
        rks = list(rks)
        for start in range(0, len(rks), 100):
            client.submit_transaction(
                [("delete", {"PartitionKey": pk, "RowKey": rk}) for rk in rks[start:start + 100]]
            )

    def _blob(self, name):
        from azure.storage.blob import BlobClient
        return BlobClient(
            account_url=self.blob_account,
            container_name=self.blob_container,
            blob_name=name,
            credential=self.credential,
        )

    def blob_get(self, name):
        from azure.core.exceptions import ResourceNotFoundError
        blob = self._blob(name)
        try:
            downloader = blob.download_blob()
            return downloader.readall(), downloader.properties.etag
        except ResourceNotFoundError:
            return None, None
        finally:
            blob.close()

    def blob_put(self, name, raw, etag=None):
        from azure.core import MatchConditions
        from azure.core.exceptions import ResourceExistsError, ResourceModifiedError
        blob = self._blob(name)
        try:
            if etag == "new":
                result = blob.upload_blob(raw, overwrite=False, content_type="application/json")
            elif etag:
                result = blob.upload_blob(
                    raw, overwrite=True, content_type="application/json",
                    etag=etag, match_condition=MatchConditions.IfNotModified,
                )
            else:
                result = blob.upload_blob(raw, overwrite=True, content_type="application/json")
            return result.get("etag")
        except (ResourceExistsError, ResourceModifiedError) as exc:
            raise ConflictError() from exc
        finally:
            blob.close()

    def blob_delete(self, name):
        from azure.core.exceptions import ResourceNotFoundError
        blob = self._blob(name)
        try:
            blob.delete_blob()
        except ResourceNotFoundError:
            pass
        finally:
            blob.close()

    def check(self):
        self.query("users", "health-check")
        return "Cosmos DB"


class ConflictError(Exception):
    """Somebody else changed (or created) the file first."""


_store = None


def store():
    """Where data lives: Azure when COSMOS_TABLE_ENDPOINT is set, local files otherwise."""
    global _store
    if _store is None:
        _store = AzureStore() if COSMOS_TABLE_ENDPOINT else LocalStore(LOCAL_STORE_DIR)
    return _store


# --------------------------------------------------------------------------- decks and words

def normalize_word(word):
    """Compare words the way a person would: ignore full-/half-width
    differences and spaces, e.g. "ＡＩ 技術" matches "AI技術"."""
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", str(word or "")))


def word_key(word):
    """A short, fixed-length ID for a word (used as its row ID in the table)."""
    return hashlib.sha1(normalize_word(word).encode("utf-8")).hexdigest()[:32]


def _words_pk(user_id, deck_id):
    return f"{user_id}_{deck_id}"


def _deck_out(entity, count=None):
    """A deck as the pages see it."""
    deck = {
        "id": entity["RowKey"],
        "name": entity.get("name", ""),
        "color": entity.get("color", "sakura"),
        "lineMode": bool(entity.get("lineMode")),
        "order": int(entity.get("order", 0)),
    }
    if count is not None:
        deck["count"] = count
    return deck


def list_decks(user_id, with_counts=False):
    """This person's decks, in their order."""
    rows = sorted(store().query("decks", user_id), key=lambda row: (int(row.get("order", 0)), row.get("created", 0)))
    decks = []
    for row in rows:
        count = int(row.get("count", 0)) if with_counts else None
        decks.append(_deck_out(row, count))
    return decks


def get_deck(user_id, deck_id):
    return store().get("decks", user_id, _safe_key(deck_id))


def list_words(user_id, deck_id):
    """Every word in a deck, in order. Each row keeps the whole card as JSON in "data"."""
    rows = store().query("words", _words_pk(user_id, deck_id))
    rows.sort(key=lambda row: int(row.get("pos", 0)))
    words = []
    for row in rows:
        try:
            words.append(json.loads(row["data"]))
        except (KeyError, ValueError):
            continue
    return words


def _word_entity(user_id, deck_id, entry, pos):
    return {
        "PartitionKey": _words_pk(user_id, deck_id),
        "RowKey": word_key(entry["word"]),
        "word": entry["word"],
        "pos": pos,
        "data": json.dumps(entry, ensure_ascii=False),
    }


def _set_deck_count(user_id, deck_id, count):
    deck = get_deck(user_id, deck_id)
    if deck is not None:
        deck["count"] = count
        store().upsert_many("decks", [deck])


def write_deck_words(user_id, deck_id, words):
    """Make the deck hold exactly these words, in this order."""
    pk = _words_pk(user_id, deck_id)
    existing = {row["RowKey"] for row in store().query("words", pk)}
    entities = [_word_entity(user_id, deck_id, entry, pos) for pos, entry in enumerate(words)]
    store().upsert_many("words", entities)
    stale = existing - {entity["RowKey"] for entity in entities}
    if stale:
        store().delete_many("words", pk, stale)
    _set_deck_count(user_id, deck_id, len(words))


def create_deck(user_id, name, color="sakura", line_mode=False, deck_id=None, order=None):
    """A new, empty deck, placed last unless an order is given."""
    decks = store().query("decks", user_id)
    if len(decks) >= MAX_DECKS:
        raise ValueError(t("deck.max", n=MAX_DECKS))
    deck_id = _safe_key(deck_id or "d" + secrets.token_hex(4))
    entity = {
        "PartitionKey": user_id,
        "RowKey": deck_id,
        "name": name.strip()[:40] or t("deck.new"),
        "color": color if color in DECK_COLORS else "sakura",
        "lineMode": bool(line_mode),
        "order": order if order is not None else (max([int(d.get("order", 0)) for d in decks] or [-1]) + 1),
        "created": int(time.time()),
        "count": 0,
    }
    store().upsert_many("decks", [entity])
    return entity


def delete_deck(user_id, deck_id):
    """Remove a deck, its words and its undo copy."""
    pk = _words_pk(user_id, deck_id)
    rks = [row["RowKey"] for row in store().query("words", pk)]
    if rks:
        store().delete_many("words", pk, rks)
    store().delete_many("decks", user_id, [deck_id])
    store().blob_delete(f"users/{user_id}/undo/{deck_id}.json")


def find_word_in_decks(user_id, word, decks=None):
    """(deck, card) of the first deck holding this word, or (None, None)."""
    target = normalize_word(word)
    for deck in decks or list_decks(user_id):
        row = store().get("words", _words_pk(user_id, deck["id"]), word_key(word))
        if row and normalize_word(row.get("word")) == target:
            return deck, json.loads(row["data"])
    return None, None


def add_word(user_id, deck_id, entry):
    """Put one new card into a deck, in reading order."""
    words = list_words(user_id, deck_id)
    words.append(entry)
    # Same order as the old db.json: by reading, then word.
    words.sort(key=lambda item: (str(item.get("reading", "")), str(item.get("word", ""))))
    pos = words.index(entry)
    # Only the new word and the ones after it move; write just those.
    store().upsert_many("words", [_word_entity(user_id, deck_id, item, i) for i, item in enumerate(words) if i >= pos])
    _set_deck_count(user_id, deck_id, len(words))


# --------------------------------------------------------------------------- first sign-in

def ensure_user(user):
    """First visit: record the person and give them decks. Returns the user row."""
    with _lock:
        row = store().get("users", "user", user["id"])
        if row is None:
            row = {"PartitionKey": "user", "RowKey": user["id"], "email": user["email"], "joined": int(time.time())}
        row["email"] = user["email"]
        row["seen"] = int(time.time())
        if not row.get("setup"):
            if not store().query("decks", user["id"]):
                if is_owner(user) and _legacy_reader is not None:
                    _copy_legacy_decks(user["id"])
                else:
                    create_deck(user["id"], "My vocabulary", "sakura", deck_id="main", order=0)
            row["setup"] = True
        store().upsert_many("users", [row])
        return row


def _copy_legacy_decks(user_id):
    """The owner's first sign-in: bring db.json, common.json, school.json and stations.json over."""
    for order, (deck_id, name, color, line_mode, _) in enumerate(LEGACY_DECKS):
        try:
            words = _legacy_reader(deck_id)
        except Exception:  # A missing file shouldn't stop the others.
            words = None
        if words is None and deck_id != "main":
            continue
        create_deck(user_id, name, color, line_mode, deck_id=deck_id, order=order)
        clean, _ = validate_words(words or [])
        if clean:
            write_deck_words(user_id, deck_id, clean)


# --------------------------------------------------------------------------- import / export

def validate_words(raw):
    """Check an imported list. Returns (clean words, problems)."""
    problems = []
    if not isinstance(raw, list):
        return [], [t("json.mustList")]
    if len(raw) > MAX_IMPORT_WORDS:
        return [], [t("json.tooMany", max=MAX_IMPORT_WORDS, n=len(raw))]
    clean, seen = [], {}
    for index, item in enumerate(raw, start=1):
        if not isinstance(item, dict):
            problems.append(t("json.notEntry", i=index))
            continue
        entry = {key: (value.strip() if isinstance(value, str) else value) for key, value in item.items()}
        missing = [field for field in ("word", "reading", "meaning") if not str(entry.get(field) or "").strip()]
        if missing:
            label = entry.get("word") or ""
            problems.append(t("json.missing", i=index, label=(f" ({label})" if label else ""), fields=", ".join(missing)))
            continue
        key = normalize_word(entry["word"])
        if key in seen:
            problems.append(t("json.duplicate", i=index, word=entry['word'], other=seen[key]))
            continue
        seen[key] = index
        clean.append(entry)
    return clean, problems


def diff_words(current, incoming):
    """What an import would do: which words change, which are new, which would go."""
    current_by_key = {normalize_word(item.get("word")): item for item in current}
    incoming_keys = set()
    changed, added, unchanged = [], [], 0
    for item in incoming:
        key = normalize_word(item["word"])
        incoming_keys.add(key)
        before = current_by_key.get(key)
        if before is None:
            added.append(item)
        elif before != item:
            changed.append({"before": before, "after": item})
        else:
            unchanged += 1
    missing = [item for key, item in current_by_key.items() if key not in incoming_keys]
    return {"changed": changed, "added": added, "missing": missing, "unchanged": unchanged}


def export_filename(deck_row):
    """The file name for a deck's export, e.g. "My deck.json"."""
    if deck_row["RowKey"] in LEGACY_FILENAMES:
        return LEGACY_FILENAMES[deck_row["RowKey"]]
    name = re.sub(r'[\\/:*?"<>|]+', "", deck_row.get("name", "deck")).strip() or "deck"
    return f"{name}.json"


# --------------------------------------------------------------------------- routes

def login_required(view):
    """Put @login_required on an API route: it then only runs for a signed-in,
    allowed person, and gets that person as its first argument."""
    @wraps(view)
    def wrapper(*args, **kwargs):
        if not ACCOUNTS_ENABLED:
            return jsonify({"error": "Accounts are not turned on."}), 404
        user = current_user()
        if user is None:
            return jsonify({"error": t("auth.signIn")}), 401
        if not is_allowed(user):
            return jsonify({"error": t("auth.notInvited")}), 403
        ensure_user(user)
        return view(user, *args, **kwargs)
    return wrapper


def _deck_or_404(user, deck_id):
    """(deck row, None), or (None, a "deck not found" answer to send back)."""
    row = get_deck(user["id"], deck_id)
    if row is None:
        return None, (jsonify({"error": t("err.deckNotFound")}), 404)
    return row, None


@bp.route("/login")
def login_page():
    if ACCOUNTS_ENABLED and current_user() and is_allowed(current_user()):
        return redirect(_safe_next(request.args.get("next")))
    next_path = _safe_next(request.args.get("next"))
    return render_template("login.html", login_url="/.auth/login/aad?post_login_redirect_uri=" + quote(next_path, safe=""))


@bp.route("/deck/<deck_id>")
def deck_page(deck_id):
    """Every card in one deck, to search and edit (accounts only; the gate handles sign-in)."""
    if not ACCOUNTS_ENABLED:
        return redirect("/")
    user = current_user()
    ensure_user(user)
    if get_deck(user["id"], deck_id) is None:
        return redirect("/")
    return render_template("deck.html")


@bp.route("/not-invited")
def not_invited_page():
    user = current_user() if ACCOUNTS_ENABLED else None
    return render_template("not_invited.html", email=(user or {}).get("email", ""))


@bp.route("/logout")
def logout():
    # Sign out of Azure, and delete Tango's own login cookie too.
    response = redirect("/.auth/logout?post_logout_redirect_uri=/login")
    response.delete_cookie(LOGIN_COOKIE)
    return response


def _safe_next(value):
    """Only allow going back to a page on this site after signing in."""
    value = str(value or "/")
    return value if value.startswith("/") and not value.startswith("//") else "/"


@bp.route("/api/me")
def api_me():
    """Who am I, and which decks do I have? Each page asks this first."""
    if not ACCOUNTS_ENABLED:
        return jsonify({"accounts": False})
    user = current_user()
    if user is None:
        return jsonify({"accounts": True, "signedIn": False}), 401
    if not is_allowed(user):
        return jsonify({"accounts": True, "signedIn": True, "allowed": False, "email": user["email"]}), 403
    ensure_user(user)
    return jsonify({
        "accounts": True,
        "signedIn": True,
        "allowed": True,
        "id": user["id"],
        "email": user["email"],
        "givenName": user.get("given_name", ""),
        "owner": is_owner(user),
        "decks": list_decks(user["id"], with_counts=True),
    })


@bp.route("/api/health/accounts")
def api_health_accounts():
    """Setup check: are accounts on, and can Tango reach its storage?"""
    report = {"accounts": ACCOUNTS_ENABLED, "owner_set": bool(OWNER_EMAIL), "signup_mode": SIGNUP_MODE,
              "allowed_emails": len(ALLOWED_EMAILS),
              "sign_in": _azure_sign_in_on()}
    try:
        report["storage"] = store().check()
        report["storage_ok"] = True
    except Exception as exc:  # Show the kind of problem, not secrets.
        report["storage_ok"] = False
        report["storage_error"] = type(exc).__name__ + ": " + str(exc)[:300]
    return jsonify(report)


@bp.route("/api/health/whoami")
def api_health_whoami():
    """Setup check: what sign-in tells Tango about you (claim names, not their values)."""
    if not _azure_sign_in_on():
        return jsonify({"sign_in": False})
    claims = _decode_principal(request.headers.get("X-MS-CLIENT-PRINCIPAL", ""))
    user = current_user()
    return jsonify({
        "sign_in": True,
        "signed_in": user is not None,
        "email": (user or {}).get("email", ""),
        "given_name": (user or {}).get("given_name", ""),
        "allowed": is_allowed(user),
        "claim_types": sorted(claims.keys()),
    })


@bp.route("/api/decks", methods=["GET"])
@login_required
def api_decks(user):
    return jsonify(list_decks(user["id"], with_counts=True))


@bp.route("/api/decks", methods=["POST"])
@login_required
def api_create_deck(user):
    data = request.get_json(silent=True) or {}
    name = str(data.get("name") or "").strip()
    if not name:
        return jsonify({"error": t("deck.needName")}), 400
    words = data.get("words")
    clean = []
    if words is not None:
        clean, problems = validate_words(words)
        if problems:
            return jsonify({"error": t("json.problems"), "problems": problems[:50]}), 400
    try:
        row = create_deck(user["id"], name, data.get("color") or "sakura", bool(data.get("lineMode")))
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    if clean:
        write_deck_words(user["id"], row["RowKey"], clean)
    return jsonify(_deck_out(get_deck(user["id"], row["RowKey"]), len(clean))), 201


@bp.route("/api/decks/<deck_id>", methods=["PATCH"])
@login_required
def api_update_deck(user, deck_id):
    row, error = _deck_or_404(user, deck_id)
    if error:
        return error
    data = request.get_json(silent=True) or {}
    if "name" in data:
        name = str(data["name"]).strip()[:40]
        if not name:
            return jsonify({"error": t("deck.needName")}), 400
        row["name"] = name
    if "color" in data and data["color"] in DECK_COLORS:
        row["color"] = data["color"]
    if "lineMode" in data:
        row["lineMode"] = bool(data["lineMode"])
    store().upsert_many("decks", [row])
    return jsonify(_deck_out(row, int(row.get("count", 0))))


@bp.route("/api/decks/<deck_id>", methods=["DELETE"])
@login_required
def api_delete_deck(user, deck_id):
    row, error = _deck_or_404(user, deck_id)
    if error:
        return error
    delete_deck(user["id"], row["RowKey"])
    return jsonify({"deleted": row["RowKey"]})


@bp.route("/api/decks/<deck_id>/export")
@login_required
def api_export_deck(user, deck_id):
    row, error = _deck_or_404(user, deck_id)
    if error:
        return error
    body = json.dumps(list_words(user["id"], row["RowKey"]), ensure_ascii=False, indent=2) + "\n"
    filename = export_filename(row)
    return Response(
        body,
        mimetype="application/json",
        headers={"Content-Disposition": f"attachment; filename=\"deck.json\"; filename*=UTF-8''{quote(filename)}"},
    )


@bp.route("/api/decks/<deck_id>/import/preview", methods=["POST"])
@login_required
def api_import_preview(user, deck_id):
    row, error = _deck_or_404(user, deck_id)
    if error:
        return error
    data = request.get_json(silent=True) or {}
    clean, problems = validate_words(data.get("words"))
    if problems:
        return jsonify({"error": t("json.problems") + " " + t("json.nothingChanged"), "problems": problems[:50],
                        "more": max(0, len(problems) - 50)}), 400
    return jsonify(diff_words(list_words(user["id"], row["RowKey"]), clean))


@bp.route("/api/decks/<deck_id>/import/apply", methods=["POST"])
@login_required
def api_import_apply(user, deck_id):
    row, error = _deck_or_404(user, deck_id)
    if error:
        return error
    data = request.get_json(silent=True) or {}
    clean, problems = validate_words(data.get("words"))
    if problems:
        return jsonify({"error": t("json.problems"), "problems": problems[:50]}), 400
    remove = {normalize_word(word) for word in data.get("remove") or []}
    current = list_words(user["id"], row["RowKey"])
    # Keep a copy for 元に戻す before changing anything.
    store().blob_put(f"users/{user['id']}/undo/{row['RowKey']}.json",
                     json.dumps({"saved": int(time.time()), "words": current}, ensure_ascii=False).encode("utf-8"))
    incoming_keys = {normalize_word(item["word"]) for item in clean}
    kept = [item for item in current
            if normalize_word(item.get("word")) not in incoming_keys and normalize_word(item.get("word")) not in remove]
    final = clean + kept
    write_deck_words(user["id"], row["RowKey"], final)
    return jsonify({"count": len(final), "undo": True})


@bp.route("/api/decks/<deck_id>/import/undo", methods=["POST"])
@login_required
def api_import_undo(user, deck_id):
    row, error = _deck_or_404(user, deck_id)
    if error:
        return error
    name = f"users/{user['id']}/undo/{row['RowKey']}.json"
    raw, _ = store().blob_get(name)
    if raw is None:
        return jsonify({"error": t("import.nothingToUndo")}), 404
    words = json.loads(raw.decode("utf-8")).get("words", [])
    write_deck_words(user["id"], row["RowKey"], words)
    store().blob_delete(name)
    return jsonify({"count": len(words)})


# --------------------------------------------------------------------------- editing single words

WORD_FIELDS = ("word", "reading", "meaning", "example", "translation")


def _word_rows(user_id, deck_id):
    rows = store().query("words", _words_pk(user_id, deck_id))
    rows.sort(key=lambda row: int(row.get("pos", 0)))
    return rows


def _row_entry(row):
    try:
        return json.loads(row["data"])
    except (KeyError, ValueError):
        return None


def _recount(user_id, deck_id):
    _set_deck_count(user_id, deck_id, len(store().query("words", _words_pk(user_id, deck_id))))


def _clean_entry(data, base=None):
    """The edited card: the five fields from the form, any other keys kept from before."""
    entry = dict(base or {})
    for field in WORD_FIELDS:
        if field in data:
            value = str(data.get(field) or "").strip()
            if value:
                entry[field] = value[:2000]
            else:
                entry.pop(field, None)
    missing = [field for field in ("word", "reading", "meaning") if not entry.get(field)]
    return entry, missing


def _taken_elsewhere(user_id, word, skip=None):
    """Another card (in any deck) already uses this word. skip = (deck_id, word_id) of the card itself."""
    for deck in list_decks(user_id):
        row = store().get("words", _words_pk(user_id, deck["id"]), word_key(word))
        if row and (deck["id"], row["RowKey"]) != skip:
            return deck
    return None


@bp.route("/api/decks/<deck_id>/words", methods=["GET"])
@login_required
def api_deck_words(user, deck_id):
    row, error = _deck_or_404(user, deck_id)
    if error:
        return error
    words = []
    for word_row in _word_rows(user["id"], row["RowKey"]):
        entry = _row_entry(word_row)
        if entry:
            words.append(dict(entry, id=word_row["RowKey"]))
    return jsonify({"deck": _deck_out(row, len(words)), "words": words})


@bp.route("/api/decks/<deck_id>/words", methods=["POST"])
@login_required
def api_add_deck_word(user, deck_id):
    """Put a card back (undo a delete) or add one."""
    row, error = _deck_or_404(user, deck_id)
    if error:
        return error
    entry, missing = _clean_entry((request.get_json(silent=True) or {}).get("entry") or {})
    if missing:
        return jsonify({"error": t("edit.required")}), 400
    # Only this deck: other decks may already share a word (older lists did).
    if store().get("words", _words_pk(user["id"], row["RowKey"]), word_key(entry["word"])):
        return jsonify({"error": t("edit.duplicate", word=entry["word"], deck=row.get("name", ""))}), 409
    add_word(user["id"], row["RowKey"], entry)
    return jsonify({"id": word_key(entry["word"]), "entry": entry}), 201


@bp.route("/api/decks/<deck_id>/words/<word_id>", methods=["PUT"])
@login_required
def api_update_deck_word(user, deck_id, word_id):
    row, error = _deck_or_404(user, deck_id)
    if error:
        return error
    pk = _words_pk(user["id"], row["RowKey"])
    old = store().get("words", pk, _safe_key(word_id))
    if old is None:
        return jsonify({"error": t("edit.notFound")}), 404
    before = _row_entry(old) or {}
    entry, missing = _clean_entry(request.get_json(silent=True) or {}, base=before)
    if missing:
        return jsonify({"error": t("edit.required")}), 400
    new_id = word_key(entry["word"])
    if new_id != old["RowKey"]:
        other = _taken_elsewhere(user["id"], entry["word"], skip=(row["RowKey"], old["RowKey"]))
        if other:
            return jsonify({"error": t("edit.duplicate", word=entry["word"], deck=other["name"])}), 409
    store().upsert_many("words", [_word_entity(user["id"], row["RowKey"], entry, int(old.get("pos", 0)))])
    if new_id != old["RowKey"]:
        store().delete_many("words", pk, [old["RowKey"]])
    return jsonify({"id": new_id, "entry": entry, "before": before})


@bp.route("/api/decks/<deck_id>/words/<word_id>", methods=["DELETE"])
@login_required
def api_delete_deck_word(user, deck_id, word_id):
    row, error = _deck_or_404(user, deck_id)
    if error:
        return error
    pk = _words_pk(user["id"], row["RowKey"])
    old = store().get("words", pk, _safe_key(word_id))
    if old is None:
        return jsonify({"error": t("edit.notFound")}), 404
    store().delete_many("words", pk, [old["RowKey"]])
    _recount(user["id"], row["RowKey"])
    return jsonify({"entry": _row_entry(old)})


@bp.route("/api/decks/<deck_id>/words/<word_id>/move", methods=["POST"])
@login_required
def api_move_deck_word(user, deck_id, word_id):
    row, error = _deck_or_404(user, deck_id)
    if error:
        return error
    target_id = str((request.get_json(silent=True) or {}).get("to") or "")
    target = get_deck(user["id"], target_id)
    if target is None or target["RowKey"] == row["RowKey"]:
        return jsonify({"error": t("err.deckNotFound")}), 404
    pk = _words_pk(user["id"], row["RowKey"])
    old = store().get("words", pk, _safe_key(word_id))
    if old is None:
        return jsonify({"error": t("edit.notFound")}), 404
    entry = _row_entry(old)
    if store().get("words", _words_pk(user["id"], target["RowKey"]), old["RowKey"]):
        return jsonify({"error": t("edit.duplicate", word=entry["word"], deck=target.get("name", ""))}), 409
    add_word(user["id"], target["RowKey"], entry)
    store().delete_many("words", pk, [old["RowKey"]])
    _recount(user["id"], row["RowKey"])
    return jsonify({"entry": entry, "to": _deck_out(target)})


# Progress (study log, settings, mascot) is one JSON file per person. The "etag" is
# its version: a save only goes through if nobody saved a newer one in between.

@bp.route("/api/progress", methods=["GET"])
@login_required
def api_get_progress(user):
    raw, etag = store().blob_get(f"users/{user['id']}/progress.json")
    if raw is None:
        return jsonify({"data": None, "etag": None})
    return jsonify({"data": json.loads(raw.decode("utf-8")), "etag": etag})


@bp.route("/api/progress", methods=["PUT"])
@login_required
def api_put_progress(user):
    data = request.get_json(silent=True) or {}
    payload = data.get("data")
    if not isinstance(payload, dict):
        return jsonify({"error": "data is required."}), 400
    raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    if len(raw) > 8 * 1024 * 1024:
        return jsonify({"error": t("sync.tooBig")}), 413
    try:
        etag = store().blob_put(f"users/{user['id']}/progress.json", raw, data.get("etag") or "new")
    except ConflictError:
        return jsonify({"error": "conflict"}), 412
    return jsonify({"etag": etag})


@bp.route("/api/account", methods=["DELETE"])
@login_required
def api_delete_account(user):
    """Delete everything this person has. They must type 削除 (or DELETE) to confirm."""
    data = request.get_json(silent=True) or {}
    if data.get("confirm") not in ("削除", "DELETE"):
        return jsonify({"error": t("settings.confirmWrong")}), 400
    for deck in list_decks(user["id"]):
        delete_deck(user["id"], deck["id"])
    store().blob_delete(f"users/{user['id']}/progress.json")
    store().delete_many("users", "user", [user["id"]])
    return jsonify({"deleted": True, "logout": "/logout"})


def init_app(app, legacy_reader):
    """Called once by app.py: add these routes, the sign-in check and the login cookie."""
    global _legacy_reader
    _legacy_reader = legacy_reader
    app.register_blueprint(bp)
    app.before_request(gate)
    app.after_request(remember_login)

    # Every page template can use accounts_enabled and given_name (for the splash greeting).
    @app.context_processor
    def accounts_context():
        given_name = ""
        if ACCOUNTS_ENABLED:
            user = current_user()
            if user and is_allowed(user):
                given_name = user.get("given_name", "")
        return {"accounts_enabled": ACCOUNTS_ENABLED, "given_name": given_name}
