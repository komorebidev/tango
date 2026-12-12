import base64
import json
import os
import re
import threading
import time
import unicodedata
import uuid
from pathlib import Path
from urllib.parse import quote

import requests
from azure.core import MatchConditions
from azure.core.exceptions import (
    ResourceExistsError,
    ResourceModifiedError,
    ResourceNotFoundError,
)
from azure.identity import DefaultAzureCredential
from azure.storage.blob import BlobClient
from flask import Flask, jsonify, render_template, request, send_from_directory
from i18n import t, current_lang

from cloudflare_ai import run_ai
from ai_fallback import run_ai_with_fallback
import accounts
import i18n
from azure_ai import run_azure_ai

app = Flask(__name__)
app.json.ensure_ascii = False

# Serve the favicon from the conventional root URL used by browsers.
@app.route("/favicon.ico")
def favicon():
    return send_from_directory(
        app.static_folder,
        "favicon.ico",
        mimetype="image/vnd.microsoft.icon",
    )


# Offline mode: the service worker must be served from the root so it covers every page.
def _build_number():
    """A short fingerprint of this deploy's app files. It goes into sw.js, so every deploy
    makes phones download the new version of the app in the background."""
    import hashlib
    digest = hashlib.sha256()
    root = Path(__file__).resolve().parent
    for path in sorted(root.rglob("*")):
        if not path.is_file() or "__pycache__" in path.parts or path.name in ("visits.json", "db.json"):
            continue
        if path.suffix not in (".py", ".html", ".js", ".css", ".json", ".png", ".ico"):
            continue
        digest.update(str(path.relative_to(root)).encode())
        digest.update(path.read_bytes())
    return digest.hexdigest()[:12]


BUILD_NUMBER = _build_number()


@app.route("/sw.js")
def service_worker():
    source = (Path(app.static_folder) / "sw.js").read_text(encoding="utf-8")
    response = app.response_class(source.replace("__TANGO_BUILD__", BUILD_NUMBER), mimetype="text/javascript")
    response.headers["Cache-Control"] = "no-cache"
    response.headers["Service-Worker-Allowed"] = "/"
    return response


BASE_DIR = Path(__file__).resolve().parent
DB_FILE = BASE_DIR / "db.json"
VISITS_FILE = BASE_DIR / "visits.json"
VISITS_BLOB_NAME = "visits.json"

visits_lock = threading.Lock()
vocabulary_lock = threading.Lock()

# Short-lived in-memory status for live tutor requests; never persisted to db.json.
tutor_jobs = {}
tutor_jobs_lock = threading.Lock()

# Short-lived in-memory status for Add Vocabulary AI operations.
add_ai_jobs = {}
add_ai_jobs_lock = threading.Lock()

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
GITHUB_REPOSITORY = os.getenv("GITHUB_REPOSITORY")
GITHUB_BRANCH = os.getenv("GITHUB_BRANCH", "main")
# Your repository's vocabulary file is at the repository root.
# Set GITHUB_DB_PATH=db.json in the environment to use it.
GITHUB_DB_PATH = os.getenv("GITHUB_DB_PATH", "db.json")
# Read-only alternative study deck. Keep vocabulary saving pointed at GITHUB_DB_PATH.
GITHUB_COMMON_DB_PATH = os.getenv("GITHUB_COMMON_DB_PATH", "common.json")
GITHUB_SCHOOL_DB_PATH = os.getenv("GITHUB_SCHOOL_DB_PATH", "school.json")
GITHUB_STATIONS_DB_PATH = os.getenv("GITHUB_STATIONS_DB_PATH", "stations.json")
GITHUB_CONFIGURED = bool(GITHUB_TOKEN and GITHUB_REPOSITORY)

JISHO_API_URL = "https://jisho.org/api/v1/search/words"

AZURE_STORAGE_ACCOUNT_URL = os.getenv("AZURE_STORAGE_ACCOUNT_URL")
AZURE_STORAGE_CONTAINER_NAME = os.getenv("AZURE_STORAGE_CONTAINER_NAME")

# Use managed identity on Azure. If the storage settings are absent,
# use the local visits.json file for local development.
storage_credential = (
    DefaultAzureCredential()
    if AZURE_STORAGE_ACCOUNT_URL and AZURE_STORAGE_CONTAINER_NAME
    else None
)


def read_visit_count():
    """Read the existing counter without incrementing it."""
    if storage_credential is None:
        with visits_lock:
            try:
                if VISITS_FILE.exists():
                    data = json.loads(VISITS_FILE.read_text(encoding="utf-8"))
                    if not isinstance(data, dict):
                        raise ValueError("visits.json must contain a JSON object.")
                    return int(data.get("count", 0))
            except (OSError, ValueError, TypeError, json.JSONDecodeError):
                app.logger.exception("Could not read local visits.json")
            return 0

    blob = BlobClient(
        account_url=AZURE_STORAGE_ACCOUNT_URL,
        container_name=AZURE_STORAGE_CONTAINER_NAME,
        blob_name=VISITS_BLOB_NAME,
        credential=storage_credential,
    )
    try:
        data = json.loads(blob.download_blob().readall())
        if not isinstance(data, dict):
            raise ValueError("visits.json must contain a JSON object.")
        return int(data.get("count", 0))
    except ResourceNotFoundError:
        return 0
    except (ValueError, TypeError, json.JSONDecodeError):
        app.logger.exception("Could not parse visits.json")
        return 0
    finally:
        blob.close()


def increment_visit_count():
    # Local development: use visits.json on disk.
    if storage_credential is None:
        with visits_lock:
            try:
                if VISITS_FILE.exists():
                    data = json.loads(
                        VISITS_FILE.read_text(encoding="utf-8")
                    )
                    count = int(data.get("count", 0))
                else:
                    count = 0
            except (OSError, ValueError, TypeError, json.JSONDecodeError):
                count = 0

            count += 1

            try:
                VISITS_FILE.write_text(
                    json.dumps(
                        {"count": count},
                        ensure_ascii=False,
                        indent=2,
                    ),
                    encoding="utf-8",
                )
            except OSError:
                app.logger.exception("Could not update local visits.json")

            return count

    # Azure: use visits.json in the private Blob Storage container.
    blob = BlobClient(
        account_url=AZURE_STORAGE_ACCOUNT_URL,
        container_name=AZURE_STORAGE_CONTAINER_NAME,
        blob_name=VISITS_BLOB_NAME,
        credential=storage_credential,
    )

    # Create the initial counter if it does not exist.
    # If another request creates it first, continue with the existing blob.
    try:
        blob.upload_blob(
            json.dumps({"count": 0}),
            overwrite=False,
            content_type="application/json",
        )
    except ResourceExistsError:
        pass
    except Exception:
        # A concurrent creation or transient failure may require a retry.
        # The subsequent read determines whether the blob is available.
        app.logger.debug(
            "Initial visits.json creation did not complete; "
            "attempting to read the existing blob.",
            exc_info=True,
        )

    # Conditional updates prevent concurrent requests from silently
    # overwriting each other's increments.
    max_attempts = 10

    try:
        for attempt in range(max_attempts):
            try:
                # Read the content and the ETag from the same response.
                downloader = blob.download_blob()
                data = json.loads(downloader.readall())
                etag = downloader.properties.etag

                if not isinstance(data, dict):
                    raise ValueError(
                        "visits.json must contain a JSON object."
                    )

                count = int(data.get("count", 0)) + 1

                updated_data = json.dumps(
                    {"count": count},
                    ensure_ascii=False,
                    indent=2,
                )

                # Only write if the blob still has the ETag we read.
                blob.upload_blob(
                    updated_data,
                    overwrite=True,
                    etag=etag,
                    match_condition=MatchConditions.IfNotModified,
                    content_type="application/json",
                )

                return count

            except ResourceModifiedError:
                # Another request updated the blob. Read the latest value
                # and try again.
                app.logger.debug(
                    "visits.json changed concurrently; retry %s of %s.",
                    attempt + 1,
                    max_attempts,
                )
                continue

            except ResourceNotFoundError:
                # The blob may have disappeared between operations.
                # Recreate it and retry.
                try:
                    blob.upload_blob(
                        json.dumps({"count": 0}),
                        overwrite=False,
                        content_type="application/json",
                    )
                except ResourceExistsError:
                    pass
                continue

        raise RuntimeError(
            "Could not update visits.json after repeated concurrent changes."
        )

    finally:
        blob.close()


def github_headers():
    return {
        "Authorization": f"Bearer {GITHUB_TOKEN}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }


def github_file_url(path=None):
    repo = (GITHUB_REPOSITORY or "").strip().strip("/")
    selected_path = GITHUB_DB_PATH if path is None else path
    encoded_path = quote(selected_path.strip("/"), safe="/")
    return f"https://api.github.com/repos/{repo}/contents/{encoded_path}"


def read_vocabulary(deck="main"):
    """Read the editable main deck or a read-only alternative deck."""
    if deck not in ("main", "common", "school", "stations"):
        raise ValueError("Unknown vocabulary deck.")

    selected_paths = {
        "main": GITHUB_DB_PATH,
        "common": GITHUB_COMMON_DB_PATH,
        "school": GITHUB_SCHOOL_DB_PATH,
        "stations": GITHUB_STATIONS_DB_PATH,
    }
    selected_path = selected_paths[deck]

    if not GITHUB_CONFIGURED:
        if deck == "main":
            local_file = DB_FILE
        else:
            local_file = Path(selected_path)
            if not local_file.is_absolute():
                local_file = BASE_DIR / local_file

        if not local_file.exists():
            if deck in ("common", "school", "stations"):
                raise FileNotFoundError(
                    f"{deck.title()} deck JSON file was not found: {selected_path}"
                )
            return []
        with local_file.open("r", encoding="utf-8") as file:
            data = json.load(file)
        if not isinstance(data, list):
            raise ValueError("Vocabulary database must be a JSON array.")
        return data

    response = requests.get(
        github_file_url(selected_path),
        headers=github_headers(),
        params={"ref": GITHUB_BRANCH},
        timeout=20,
    )
    response.raise_for_status()
    file_info = response.json()
    content = base64.b64decode(file_info["content"]).decode("utf-8")
    data = json.loads(content)
    if not isinstance(data, list):
        raise ValueError("GitHub vocabulary database must be a JSON array.")
    return data


def save_vocabulary(vocabulary):
    content = json.dumps(vocabulary, ensure_ascii=False, indent=2) + "\n"

    if not GITHUB_CONFIGURED:
        DB_FILE.write_text(content, encoding="utf-8")
        return "local"

    url = github_file_url()
    current_response = requests.get(
        url,
        headers=github_headers(),
        params={"ref": GITHUB_BRANCH},
        timeout=20,
    )
    current_response.raise_for_status()
    current_file = current_response.json()

    payload = {
        "message": "Add vocabulary entry",
        "content": base64.b64encode(content.encode("utf-8")).decode("ascii"),
        "branch": GITHUB_BRANCH,
        "sha": current_file["sha"],
    }
    save_response = requests.put(
        url,
        headers=github_headers(),
        json=payload,
        timeout=30,
    )
    save_response.raise_for_status()
    return "github"


def extract_ai_json(ai_result):
    try:
        raw_output = ai_result["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as exc:
        raise ValueError(
            "The AI response did not contain message content."
        ) from exc

    cleaned = raw_output.strip()
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```$", "", cleaned)

    # If the model adds prose around the JSON, extract the first JSON object.
    if not cleaned.startswith("{"):
        start = cleaned.find("{")
        end = cleaned.rfind("}")
        if start >= 0 and end > start:
            cleaned = cleaned[start : end + 1]

    try:
        entry = json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise ValueError(
            "The AI response was not valid JSON. Check the Raw AI output."
        ) from exc

    if not isinstance(entry, dict):
        raise ValueError("The AI response must be a JSON object.")

    return entry, raw_output


# Accounts (sign-in, private decks, synced progress). Off unless ACCOUNTS_ENABLED=true.
i18n.init_app(app)
accounts.init_app(app, legacy_reader=lambda deck: read_vocabulary(deck))


def signed_in_user():
    """With accounts on: the signed-in, allowed person (decks set up). Otherwise None."""
    if not accounts.ACCOUNTS_ENABLED:
        return None
    user = accounts.current_user()
    if user is None or not accounts.is_allowed(user):
        return None
    accounts.ensure_user(user)
    return user


@app.route("/")
def index():
    visit_count = None if accounts.ACCOUNTS_ENABLED else read_visit_count()
    return render_template("index.html", visit_count=visit_count)


@app.route("/api/study-session/complete", methods=["POST"])
def complete_study_session():
    if accounts.ACCOUNTS_ENABLED:
        # The shared counter would mix everyone's sessions; each person's own count is in their log.
        return jsonify({"count": None})
    try:
        count = increment_visit_count()
        return jsonify({"count": count})
    except Exception:
        app.logger.exception("Could not record completed study session")
        return jsonify({"error": "Could not record completed study session."}), 500


@app.route("/stats")
def stats_page():
    if accounts.ACCOUNTS_ENABLED:
        return render_template("stats.html", visit_count=None)
    try:
        visit_count = read_visit_count()
    except Exception:
        app.logger.exception("Could not read the session counter for /stats")
        visit_count = None
    return render_template("stats.html", visit_count=visit_count)


@app.route("/mascot")
def mascot_page():
    return render_template("mascot.html")


@app.route("/settings")
def settings_page():
    return render_template("settings.html")


@app.route("/add-vocabulary")
def add_vocabulary_page():
    return render_template("add_vocabulary.html")


@app.route("/vocabulary-search")
@app.route("/jisho-search")  # Keep the older URL working for existing bookmarks.
def vocabulary_search_page():
    return render_template("vocabulary_search.html", initial_word=request.args.get("word", ""))


@app.route("/api/vocabulary", methods=["GET"])
def api_vocabulary():
    user = signed_in_user()
    if user is not None:
        deck_id = (request.args.get("deck") or "main").strip()
        if accounts.get_deck(user["id"], deck_id) is None:
            return jsonify({"error": t("err.deckNotFound")}), 404
        try:
            return jsonify(accounts.list_words(user["id"], deck_id))
        except Exception as exc:
            app.logger.exception("Could not read deck %s", deck_id)
            return jsonify({"error": f"Could not load the deck: {exc}"}), 502

    deck = (request.args.get("deck") or "main").strip().lower()
    if deck not in ("main", "common", "school", "stations"):
        return jsonify({"error": "Unknown vocabulary deck."}), 400

    try:
        return jsonify(read_vocabulary(deck))
    except (requests.RequestException, ValueError, OSError, KeyError) as exc:
        app.logger.exception("Could not read %s vocabulary deck", deck)
        return jsonify({"error": f"Could not load the {deck} vocabulary deck: {exc}"}), 502


def normalize_word(word):
    """Compare words the way a person would: ignore full-/half-width
    differences and spaces, e.g. "ＡＩ 技術" matches "AI技術"."""
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", str(word or "")))


def find_existing_word(word, vocabulary):
    target = normalize_word(word)
    if not target:
        return None
    for item in vocabulary:
        if isinstance(item, dict) and normalize_word(item.get("word")) == target:
            return item
    return None


DECK_NAMES = {
    "main": "My vocabulary",
    "common": "Common",
    "school": "School",
    "stations": "駅名",
}


def find_word_in_all_decks(word, main_vocabulary=None):
    """Look the word up in every deck. Returns the first match as
    (deck_id, entry), or (None, None). My vocabulary is checked first; a deck
    that can't be read is skipped (and logged) so one missing file doesn't
    stop words being added."""
    for deck in DECK_NAMES:
        if deck == "main" and main_vocabulary is not None:
            vocabulary = main_vocabulary
        else:
            try:
                vocabulary = read_vocabulary(deck)
            except (requests.RequestException, ValueError, OSError, KeyError):
                if deck == "main":
                    raise
                app.logger.warning("Skipped the %s deck in the duplicate check", deck, exc_info=True)
                continue
        existing = find_existing_word(word, vocabulary)
        if existing is not None:
            return deck, existing
    return None, None


def existing_word_message(deck, existing, fallback_word=""):
    details = "：".join(
        part for part in (existing.get("reading", ""), existing.get("meaning", "")) if part
    )
    return t("add.existsIn", word=existing.get("word", fallback_word), deck=DECK_NAMES[deck]) + (f" ({details})" if details else "")


def account_existing_message(deck, existing, fallback_word=""):
    details = "：".join(part for part in (existing.get("reading", ""), existing.get("meaning", "")) if part)
    return t("add.existsIn", word=existing.get("word", fallback_word), deck=deck["name"]) + (f" ({details})" if details else "")


@app.route("/api/vocabulary/exists", methods=["GET"])
def api_vocabulary_exists():
    """Tell the add page whether a word is already in any deck."""
    word = (request.args.get("word") or "").strip()
    if not word:
        return jsonify({"error": "word is required."}), 400
    user = signed_in_user()
    if user is not None:
        deck, existing = accounts.find_word_in_decks(user["id"], word)
        return jsonify({
            "exists": existing is not None,
            "deck": deck["id"] if deck else None,
            "deck_name": deck["name"] if deck else None,
            "entry": existing,
            "message": account_existing_message(deck, existing, word) if existing else None,
        })
    try:
        deck, existing = find_word_in_all_decks(word)
    except (requests.RequestException, ValueError, OSError, KeyError) as exc:
        app.logger.exception("Could not check for an existing word")
        return jsonify({"error": f"Could not check the vocabulary database: {exc}"}), 502
    return jsonify({
        "exists": existing is not None,
        "deck": deck,
        "deck_name": DECK_NAMES.get(deck),
        "entry": existing,
        "message": existing_word_message(deck, existing, word) if existing else None,
    })


def _set_add_ai_job(job_id, **updates):
    with add_ai_jobs_lock:
        job = add_ai_jobs.get(job_id)
        if job is not None:
            job.update(updates)


def _clean_vocabulary_alternatives(items):
    """Validate and cap AI-suggested alternative Japanese words."""
    if not isinstance(items, list):
        return []
    alternatives = []
    seen = set()
    for item in items:
        if not isinstance(item, dict):
            continue
        candidate = str(item.get("word", "")).strip()
        if not candidate or candidate in seen:
            continue
        seen.add(candidate)
        alternatives.append({
            "word": candidate[:100],
            "reading": str(item.get("reading", "")).strip()[:100],
            "meaning": str(item.get("meaning", "")).strip()[:300],
        })
        if len(alternatives) == 3:
            break
    return alternatives


def _build_vocabulary_result(word, on_response=None):
    """Generate a card, or explicitly return alternatives when no confident match exists."""
    messages = [
        {"role": "system", "content": (
            "You help a learner create Japanese vocabulary flashcards. Return exactly one JSON object "
            "with no Markdown or explanation. First decide whether the input can be confidently identified "
            "as one real Japanese word or expression. If it can, return keys matched (boolean true), word, "
            "reading, meaning, example, translation, and alternatives (empty array). The word should use "
            "standard Japanese spelling; if there is an obvious, high-confidence typo correction, use the "
            "corrected standard spelling. reading is the complete hiragana reading, meaning is a concise "
            "English meaning, example is one natural Japanese sentence using the word, and translation is "
            "its accurate English translation. If the input is not recognizable, is likely misspelled and "
            "cannot be corrected confidently, or is too ambiguous to identify one intended word, do NOT "
            "invent a vocabulary card. Instead return matched (boolean false) and alternatives: an array of "
            "up to three objects containing word, reading, and meaning strings, ranked by likelihood. "
            "Suggest real Japanese words that plausibly match the spelling, sound, or likely intended meaning. "
            "If none are plausible, return an empty alternatives array. Never make up a word or claim certainty."
        )},
        {"role": "user", "content": f"Create a vocabulary entry for this Japanese input: {word}"}
    ]
    ai_result = run_ai_with_fallback(messages)
    if on_response:
        on_response()
    entry, raw_output = extract_ai_json(ai_result)

    matched_value = entry.get("matched", True)
    matched = not (matched_value is False or str(matched_value).strip().lower() in {"false", "no", "0"})
    alternatives = _clean_vocabulary_alternatives(entry.get("alternatives", []))

    if not matched:
        return {"matched": False, "alternatives": alternatives, "raw_output": raw_output}

    normalized = {
        "word": str(entry.get("word", word)).strip() or word,
        "reading": str(entry.get("reading", "")).strip(),
        "meaning": str(entry.get("meaning", "")).strip(),
        "example": str(entry.get("example", "")).strip(),
        "translation": str(entry.get("translation", "")).strip(),
    }
    # Never silently present an incomplete card as a confident match.
    if not normalized["word"] or not normalized["reading"] or not normalized["meaning"]:
        return {"matched": False, "alternatives": alternatives, "raw_output": raw_output}
    return {"matched": True, "entry": normalized, "raw_output": raw_output}


def _build_vocabulary_suggestions(word, on_response=None):
    """Ask the model for up to three plausible alternatives when card generation cannot match."""
    messages = [
        {"role": "system", "content": (
            "You are a Japanese vocabulary matching assistant. The input could be misspelled, "
            "partially remembered, entered in the wrong script, or an uncertain fragment. Return exactly "
            "one JSON object with key alternatives, an array of up to three objects with string fields "
            "word, reading, and meaning. Rank suggestions by likelihood of being the word the learner intended. "
            "Consider close kana/kanji spellings, similar sounds, common transcription mistakes, and related "
            "meanings when appropriate. Suggest only real, standard Japanese words; do not invent entries. "
            "The suggestions must be alternatives, not just a repetition of the input. If no plausible candidates "
            "exist, return an empty array. Do not include Markdown or text outside JSON."
        )},
        {"role": "user", "content": f"Suggest up to three likely intended Japanese words for this input: {word}"}
    ]
    ai_result = run_ai_with_fallback(messages)
    if on_response:
        on_response()
    entry, raw_output = extract_ai_json(ai_result)
    return {
        "alternatives": _clean_vocabulary_alternatives(entry.get("alternatives", [])),
        "raw_output": raw_output,
    }


def _build_example_result(word, reading, meaning, on_response=None, hint=False, mask=False):
    """Generate an example while keeping example enrichment separate from Jisho.

    hint: written for a quiz card, so the sentence must not give the reading away.
    mask: also return the sentence with the word blanked out (for modes where the
    word itself is the answer).
    """
    rules = ""
    fields = "example and translation"
    if hint:
        rules += (
            " The example is a study hint: write the word in the same script as supplied "
            "(keep kanji as kanji), never add furigana, readings or romaji, and do not define the word."
        )
    if mask:
        fields = "example, masked and translation"
        rules += (
            " Also return masked: the identical example sentence with the supplied word, "
            "including any conjugated ending that belongs to it, replaced by ＿＿."
        )
    messages = [
        {"role": "system", "content": (
            "You are a Japanese language tutor. Create one natural Japanese example sentence "
            "that uses the supplied word naturally, plus a concise accurate English translation."
            + rules +
            f" Return exactly one JSON object with string fields {fields}. "
            "No Markdown or additional text."
        )},
        {"role": "user", "content": (
            f"Word: {word}\nReading: {reading}\nMeaning: {meaning}\n"
            "Create a natural example sentence and its English translation."
        )}
    ]
    ai_result = run_ai_with_fallback(messages)
    if on_response:
        on_response()
    entry, raw_output = extract_ai_json(ai_result)
    result = {
        "example": str(entry.get("example", "")).strip(),
        "translation": str(entry.get("translation", "")).strip(),
        "raw_output": raw_output,
    }
    if mask:
        masked = str(entry.get("masked", "")).strip()
        # Fall back to a plain replace if the AI forgot the blank or left the word in.
        if not masked or "＿" not in masked or (word and word in masked):
            masked = result["example"].replace(word, "＿＿") if word else ""
            # Conjugated verbs/adjectives (食べる → 食べた): blank the stem instead.
            stem = re.sub(r"[ぁ-ゖ]+$", "", word or "")
            if "＿" not in masked and len(stem) >= 1 and stem != word:
                masked = re.sub(re.escape(stem) + r"[ぁ-ゖ]*", "＿＿", result["example"])
        result["masked"] = masked if "＿" in masked else ""
    if not result["example"] or not result["translation"]:
        raise ValueError("The AI response did not include both example and translation.")
    return result


def _run_add_ai_job(job_id, operation, data):
    _set_add_ai_job(
        job_id, stage="inference", stage_label="AI推論を実行中", stage_started=time.time()
    )
    try:
        def mark_response_received():
            _set_add_ai_job(
                job_id,
                stage="response_received",
                stage_label="AI応答を受信",
                stage_started=time.time(),
            )

        if operation == "generate":
            result = _build_vocabulary_result(data["word"], mark_response_received)
            complete_label = "下書きを作成しました" if result.get("matched", True) else "候補確認が必要です"
        elif operation == "suggest":
            result = _build_vocabulary_suggestions(data["word"], mark_response_received)
            complete_label = "代替候補を確認しました"
        elif operation in ("enrich-example", "hint-example"):
            result = _build_example_result(
                data["word"], data.get("reading", ""), data.get("meaning", ""),
                mark_response_received,
                hint=operation == "hint-example",
                mask=operation == "hint-example" and bool(data.get("mask")),
            )
            complete_label = (
                "例文ヒントを生成しました"
                if operation == "hint-example"
                else "例文と英訳を作成しました"
            )
        else:
            raise ValueError("Unsupported AI operation.")

        _set_add_ai_job(
            job_id,
            status="completed",
            stage="completed",
            stage_label=complete_label,
            result=result,
            finished_at=time.time(),
        )
    except Exception as exc:
        app.logger.exception("Add Vocabulary AI operation failed: %s", operation)
        with add_ai_jobs_lock:
            job = add_ai_jobs.get(job_id, {})
            failed_at_stage = job.get("stage", "inference")
            if failed_at_stage in ("accepted", "failed", "completed"):
                failed_at_stage = "inference"
            job.update({
                "status": "failed",
                "stage": "failed",
                "failed_at_stage": failed_at_stage,
                "stage_label": "処理に失敗しました",
                "error": str(exc) or "AI processing failed.",
                # Parse/shape failures may mean the model could not identify the input;
                # the browser can safely try a separate alternatives request in that case.
                "suggest_available": operation == "generate" and isinstance(exc, ValueError),
                "finished_at": time.time(),
            })


def _start_add_ai_job(operation, data):
    job_id = uuid.uuid4().hex
    now = time.time()
    with add_ai_jobs_lock:
        # Keep only recent finished jobs; status is transient and never written to db.json.
        for old_id, job in list(add_ai_jobs.items()):
            if job.get("finished_at", now) < now - 900:
                add_ai_jobs.pop(old_id, None)
        add_ai_jobs[job_id] = {
            "status": "running",
            "stage": "accepted",
            "stage_label": "サーバーでリクエストを受付",
            "created_at": now,
            "stage_started": now,
        }
    threading.Thread(
        target=_run_add_ai_job,
        args=(job_id, operation, data),
        daemon=True,
    ).start()
    return jsonify({"job_id": job_id, "status_url": f"/api/vocabulary/ai-jobs/{job_id}"}), 202


# Backward-compatible synchronous endpoints: older Add Vocabulary pages still work.
@app.route("/api/vocabulary/generate", methods=["POST"])
def generate_vocabulary():
    data = request.get_json(silent=True) or {}
    word = str(data.get("word", "")).strip()
    if not word:
        return jsonify({"error": "Enter a Japanese word first."}), 400
    try:
        return jsonify(_build_vocabulary_result(word[:1500]))
    except Exception as exc:
        app.logger.exception("Vocabulary generation failed")
        return jsonify({"error": str(exc) or "Vocabulary generation failed."}), 502


# Progress-aware endpoints used by the updated Add Vocabulary page.
@app.route("/api/vocabulary/generate/start", methods=["POST"])
def start_generate_vocabulary():
    data = request.get_json(silent=True) or {}
    word = str(data.get("word", "")).strip()
    if not word:
        return jsonify({"error": "Enter a Japanese word first."}), 400
    return _start_add_ai_job("generate", {"word": word[:1500]})


@app.route("/api/vocabulary/enrich-example", methods=["POST"])
def enrich_vocabulary_example():
    data = request.get_json(silent=True) or {}
    word = str(data.get("word", "")).strip()
    if not word:
        return jsonify({"error": "A word is required."}), 400
    bounded = {key: str(data.get(key, "")).strip()[:1500]
               for key in ("word", "reading", "meaning")}
    try:
        return jsonify(_build_example_result(
            bounded["word"], bounded["reading"], bounded["meaning"]
        ))
    except Exception as exc:
        app.logger.exception("Example generation failed")
        return jsonify({"error": str(exc) or "Example generation failed."}), 502


@app.route("/api/vocabulary/enrich-example/start", methods=["POST"])
def start_enrich_vocabulary_example():
    data = request.get_json(silent=True) or {}
    word = str(data.get("word", "")).strip()
    if not word:
        return jsonify({"error": "A word is required."}), 400
    bounded = {key: str(data.get(key, "")).strip()[:1500]
               for key in ("word", "reading", "meaning")}
    return _start_add_ai_job("enrich-example", bounded)


@app.route("/api/vocabulary/hint/start", methods=["POST"])
def start_vocabulary_hint():
    """Generate an example sentence only when the learner explicitly asks for a hint."""
    data = request.get_json(silent=True) or {}
    word = str(data.get("word", "")).strip()
    if not word:
        return jsonify({"error": "A word is required."}), 400
    bounded = {
        key: str(data.get(key, "")).strip()[:1500]
        for key in ("word", "reading", "meaning")
    }
    bounded["mask"] = bool(data.get("mask"))
    return _start_add_ai_job("hint-example", bounded)


@app.route("/api/vocabulary/ai-jobs/<job_id>", methods=["GET"])
def add_vocabulary_ai_status(job_id):
    with add_ai_jobs_lock:
        job = add_ai_jobs.get(job_id)
        if job is None:
            return jsonify({"error": "AI request not found or expired."}), 404
        result = dict(job)
    now = time.time()
    result["elapsed_seconds"] = round(now - result["created_at"], 1)
    result["stage_seconds"] = round(now - result.get("stage_started", result["created_at"]), 1)
    result.pop("created_at", None)
    result.pop("stage_started", None)
    result.pop("finished_at", None)
    return jsonify(result)


@app.route("/api/vocabulary/suggest", methods=["POST"])
def suggest_vocabulary_matches():
    """Synchronous compatibility endpoint for older clients."""
    data = request.get_json(silent=True) or {}
    word = str(data.get("word", "")).strip()
    if not word:
        return jsonify({"error": "Enter a Japanese word to find alternatives."}), 400
    try:
        return jsonify(_build_vocabulary_suggestions(word[:1500]))
    except Exception as exc:
        app.logger.exception("Vocabulary alternative suggestions failed")
        return jsonify({"error": str(exc) or "Could not suggest alternatives."}), 502


@app.route("/api/vocabulary/suggest/start", methods=["POST"])
def start_vocabulary_suggestions():
    """Progress-aware endpoint used by the redesigned Add Vocabulary page."""
    data = request.get_json(silent=True) or {}
    word = str(data.get("word", "")).strip()
    if not word:
        return jsonify({"error": "Enter a Japanese word to find alternatives."}), 400
    return _start_add_ai_job("suggest", {"word": word[:1500]})


def _lookup_jisho_results(word):
    response = requests.get(
        JISHO_API_URL,
        params={"keyword": word},
        headers={"User-Agent": "TangoJapaneseVocabularyApp/1.0"},
        timeout=15,
    )
    response.raise_for_status()
    payload = response.json()

    results = []
    for item in payload.get("data", []):
        japanese_forms = item.get("japanese", [])
        senses = item.get("senses", [])
        spellings = []
        readings = []
        exact_spellings = []
        exact_readings = []

        for form in japanese_forms:
            spelling = form.get("word")
            reading = form.get("reading")
            if spelling and spelling not in spellings:
                spellings.append(spelling)
            if reading and reading not in readings:
                readings.append(reading)

            # Prefer a Jisho reading tied to the exact spelling or exact kana query.
            if spelling == word:
                if spelling and spelling not in exact_spellings:
                    exact_spellings.append(spelling)
                if reading and reading not in exact_readings:
                    exact_readings.append(reading)
            elif reading == word:
                if spelling and spelling not in exact_spellings:
                    exact_spellings.append(spelling)
                if reading and reading not in exact_readings:
                    exact_readings.append(reading)

        definitions = []
        for sense in senses:
            for definition in sense.get("english_definitions", []):
                if definition and definition not in definitions:
                    definitions.append(definition)

        if not readings and not definitions:
            continue

        slug = item.get("slug")
        results.append({
            "word": "、".join(spellings),
            "reading": "、".join(readings),
            "exact_match": bool(exact_readings),
            "exact_word": "、".join(exact_spellings) if exact_spellings else (spellings[0] if spellings else word),
            "exact_reading": "、".join(exact_readings),
            "meaning": "; ".join(definitions),
            "parts_of_speech": list(dict.fromkeys(
                part
                for sense in senses
                for part in sense.get("parts_of_speech", [])
            )),
            "is_common": bool(item.get("is_common")),
            "url": (
                f"https://jisho.org/word/{quote(slug, safe='')}"
                if slug
                else "https://jisho.org/search/" + quote(word, safe="")
            ),
        })

    return results


@app.route("/api/vocabulary/jisho", methods=["POST"])
def jisho_vocabulary():
    """Jisho lookup used by Add Vocabulary; this does not alter flashcard data."""
    data = request.get_json(silent=True) or {}
    word = str(data.get("word", "")).strip()
    if not word:
        return jsonify({"error": "Enter a Japanese word to search Jisho."}), 400

    try:
        return jsonify({"word": word, "results": _lookup_jisho_results(word)})
    except requests.Timeout:
        return jsonify({"error": "Jisho took too long to respond. Please try again."}), 504
    except (requests.RequestException, ValueError) as exc:
        app.logger.exception("Jisho lookup failed")
        return jsonify({"error": f"Could not look up this word on Jisho: {exc}"}), 502


@app.route("/api/vocabulary/search", methods=["POST"])
def search_vocabulary_database_first():
    """Search db.json first, then Jisho. AI lookup is deliberately user-triggered."""
    data = request.get_json(silent=True) or {}
    word = str(data.get("word", "")).strip()
    if not word:
        return jsonify({"error": t("search.enterWord")}), 400

    try:
        vocabulary = read_vocabulary("main")
    except (requests.RequestException, ValueError, OSError, KeyError) as exc:
        app.logger.exception("Could not check the main vocabulary database")
        return jsonify({
            "error": t("search.dbFailed"),
            "detail": str(exc),
        }), 502

    normalized_word = word.casefold()
    matches = [
        item for item in vocabulary
        if isinstance(item, dict) and any(
            normalized_word in str(item.get(field, "")).casefold()
            for field in ("word", "reading", "meaning")
        )
    ]
    if matches:
        def match_rank(item):
            japanese = str(item.get("word", "")).strip().casefold()
            reading = str(item.get("reading", "")).strip().casefold()
            meaning = str(item.get("meaning", "")).strip().casefold()
            if japanese == normalized_word:
                return 0
            if reading == normalized_word:
                return 1
            if normalized_word in japanese:
                return 2
            if normalized_word in reading:
                return 3
            if meaning == normalized_word:
                return 4
            return 5
        matches.sort(key=lambda item: (match_rank(item), str(item.get("word", ""))))
        return jsonify({"source": "database", "results": matches})

    try:
        results = _lookup_jisho_results(word)
    except requests.Timeout:
        return jsonify({
            "source": "jisho_error",
            "error": t("search.jishoTimeout"),
            "ai_fallback_available": True,
        })
    except (requests.RequestException, ValueError) as exc:
        app.logger.exception("Jisho failed during vocabulary search")
        return jsonify({
            "source": "jisho_error",
            "error": t("search.jishoError", detail=exc),
            "ai_fallback_available": True,
        })

    if not results:
        return jsonify({
            "source": "not_found",
            "results": [],
            "ai_fallback_available": True,
        })

    return jsonify({"source": "jisho", "word": word, "results": results})


def _set_tutor_job(job_id, **updates):
    with tutor_jobs_lock:
        job = tutor_jobs.get(job_id)
        if job is not None:
            job.update(updates)


def _run_tutor_job(job_id, data):
    _set_tutor_job(job_id, stage="inference", stage_label="AI推論を実行中", stage_started=time.time())
    word = data["word"]
    messages = [
        {"role": "system", "content": (
            "You are a friendly Japanese tutor explaining vocabulary to an English-speaking learner. "
            "Explain the expression mainly in natural, friendly Japanese. Explain meaning and nuance, "
            "break down parts only when linguistically appropriate, give 2-3 natural Japanese example "
            "sentences with concise English translations, and compare a similar expression when useful. "
            "Use short headings and bullets. Do not invent etymology. Use the supplied dictionary meaning "
            "as the starting point. Keep it focused. Return plain text only; no JSON or code fences."
        )},
        {"role": "user", "content": (
            f"Word: {word}\nReading: {data.get('reading','')}\nMeaning: {data.get('meaning','')}\n"
            f"Example: {data.get('example','')}\nTranslation: {data.get('translation','')}\n\n"
            "Explain this word in a helpful tutor style."
        )}
    ]
    try:
        result = run_ai(messages)
        _set_tutor_job(job_id, stage="response_received", stage_label="AI応答を受信", stage_started=time.time())
        explanation = str(result["choices"][0]["message"]["content"]).strip()
        if not explanation:
            raise ValueError("The AI returned an empty explanation.")
        _set_tutor_job(job_id, status="completed", stage="completed", stage_label="解説を表示できます", explanation=explanation, finished_at=time.time())
    except Exception as exc:
        app.logger.exception("Vocabulary explanation failed for %s", word)
        _set_tutor_job(job_id, status="failed", stage="failed", stage_label="AI推論に失敗しました", error=t("ai.explainFailedServer", lang=data.get("_lang")), finished_at=time.time())


@app.route("/api/vocabulary/explain", methods=["POST"])
def start_vocabulary_explanation():
    data = request.get_json(silent=True) or {}
    word = str(data.get("word", "")).strip()
    if not word:
        return jsonify({"error": "A word is required."}), 400
    # Keep requests bounded; only the current card context is sent to inference.
    data = {key: str(data.get(key, "")).strip()[:1500] for key in ("word", "reading", "meaning", "example", "translation")}
    job_id = uuid.uuid4().hex
    now = time.time()
    with tutor_jobs_lock:
        # Remove old completed jobs to keep this process-local status cache small.
        for old_id, job in list(tutor_jobs.items()):
            if job.get("finished_at", now) < now - 900:
                tutor_jobs.pop(old_id, None)
        tutor_jobs[job_id] = {"status": "running", "stage": "accepted", "stage_label": "サーバーでリクエストを受付", "created_at": now, "stage_started": now}
    data = dict(data, _lang=current_lang())
    threading.Thread(target=_run_tutor_job, args=(job_id, data), daemon=True).start()
    return jsonify({"job_id": job_id, "status_url": f"/api/vocabulary/explain/{job_id}"}), 202


@app.route("/api/vocabulary/explain/<job_id>", methods=["GET"])
def vocabulary_explanation_status(job_id):
    with tutor_jobs_lock:
        job = tutor_jobs.get(job_id)
        if job is None:
            return jsonify({"error": "Explanation request not found or expired."}), 404
        result = dict(job)
    now = time.time()
    result["elapsed_seconds"] = round(now - result["created_at"], 1)
    result["stage_seconds"] = round(now - result.get("stage_started", result["created_at"]), 1)
    result.pop("created_at", None)
    result.pop("stage_started", None)
    result.pop("finished_at", None)
    return jsonify(result)


@app.route("/api/vocabulary/save", methods=["POST"])
def save_vocabulary_entry():
    data = request.get_json(silent=True) or {}
    fields = ["word", "reading", "meaning", "example", "translation"]
    entry = {field: str(data.get(field, "")).strip() for field in fields}

    # A manual or Jisho-only card does not need an example sentence.
    required_fields = ["word", "reading", "meaning"]
    missing = [field for field in required_fields if not entry[field]]
    if missing:
        return jsonify(
            {"error": "Please fill in all fields before saving."}
        ), 400

    user = signed_in_user()
    if user is not None:
        deck_id = str(data.get("deck") or "main").strip()
        target = accounts.get_deck(user["id"], deck_id)
        if target is None:
            return jsonify({"error": t("err.saveDeckNotFound")}), 404
        try:
            with vocabulary_lock:
                deck, existing = accounts.find_word_in_decks(user["id"], entry["word"])
                if existing is not None:
                    return jsonify({
                        "error": account_existing_message(deck, existing, entry["word"]),
                        "deck": deck["id"],
                        "existing": existing,
                    }), 409
                accounts.add_word(user["id"], deck_id, entry)
            return jsonify({"success": True, "destination": "account", "deck": deck_id, "entry": entry})
        except Exception as exc:
            app.logger.exception("Could not save vocabulary to the account")
            return jsonify({"error": f"Could not save vocabulary: {exc}"}), 502

    try:
        with vocabulary_lock:
            vocabulary = read_vocabulary()
            deck, existing = find_word_in_all_decks(entry["word"], vocabulary)
            if existing is not None:
                return jsonify(
                    {
                        "error": existing_word_message(deck, existing, entry["word"]),
                        "deck": deck,
                        "existing": existing,
                    }
                ), 409

            vocabulary.append(entry)
            vocabulary.sort(
                key=lambda item: (
                    str(item.get("reading", "")),
                    str(item.get("word", "")),
                )
            )
            destination = save_vocabulary(vocabulary)

        return jsonify(
            {
                "success": True,
                "destination": destination,
                "entry": entry,
            }
        )
    except requests.RequestException as exc:
        app.logger.exception("Could not save vocabulary to GitHub")
        return jsonify(
            {"error": f"Could not save vocabulary: {exc}"}
        ), 502
    except (OSError, ValueError, KeyError) as exc:
        app.logger.exception("Could not save vocabulary")
        return jsonify(
            {"error": f"Could not save vocabulary: {exc}"}
        ), 500


# Reading practice jobs are temporary; generated passages are never saved.
reading_jobs = {}
reading_jobs_lock = threading.Lock()

@app.route("/reading")
def reading_page():
    return render_template("reading.html")

def _set_reading_stage(job_id, stage, label):
    with reading_jobs_lock:
        if job_id in reading_jobs:
            reading_jobs[job_id].update(stage=stage, stage_label=label)

def _generate_reading(job_id, level, length):
    try:
        _set_reading_stage(job_id, "vocabulary", "単語データベースを読み込み中")
        vocabulary = [item for item in read_vocabulary("main") if isinstance(item, dict) and str(item.get("word", "")).strip()]
        if not vocabulary:
            raise ValueError("My vocabulary has no words available for reading practice.")
        import random
        target_chars = {"short": 300, "medium": 600, "long": 1000}[length]
        count = min(len(vocabulary), {"short": 4, "medium": 7, "long": 10}[length])
        selected = random.sample(vocabulary, count)
        words = [{"word": str(item["word"]), "reading": str(item.get("reading", "")), "meaning": str(item.get("meaning", ""))} for item in selected]
        messages = [
            {"role": "system", "content": (
                "You are an expert Japanese reading-comprehension author. Return one JSON object, no Markdown, "
                "with fields title (Japanese string), passage (Japanese string), and candidates (array of objects "
                "with word, reading, meaning as strings). Write a coherent, natural Japanese passage around the "
                "requested length and JLPT level. Write a textbook-style reading passage with a clear title "
                "and 3 to 7 coherent paragraphs separated by two newline characters (\\n\\n in JSON). "
                "Use natural paragraph breaks at changes in topic or time, not after every sentence. "
                "Incorporate the supplied vocabulary naturally where possible, "
                "but use any other natural Japanese words needed. candidates should contain meaningful dictionary-form "
                "Japanese words actually used in the passage, including naturally introduced words; exclude particles, "
                "auxiliaries and basic grammar. Do not invent words or definitions. Do not include comprehension questions."
            )},
            {"role": "user", "content": f"Level: {level}; approximate Japanese character count: {target_chars}.\nVocabulary to incorporate naturally: {json.dumps(words, ensure_ascii=False)}"}
        ]
        _set_reading_stage(job_id, "inference", "Azure GPT-5 miniで読解文章を生成中…")
        result = run_azure_ai(messages, json_mode=True, read_timeout=180, max_completion_tokens=12000)
        _set_reading_stage(job_id, "validating", "AI応答と単語候補を確認中")
        parsed, _ = extract_ai_json(result)
        title = str(parsed.get("title", "")).strip()
        passage = str(parsed.get("passage", "")).strip()
        if not passage or len(passage) < target_chars // 3:
            raise ValueError("AI returned an incomplete reading passage.")
        known = {str(item.get("word", "")).strip() for item in vocabulary}
        candidates = []
        seen = set()
        for item in parsed.get("candidates", []):
            if not isinstance(item, dict):
                continue
            word = str(item.get("word", "")).strip()[:100]
            if not word or word in known or word in seen:
                continue
            # Inflected forms may appear instead of the dictionary form; users can add missing words manually.
            seen.add(word)
            candidates.append({"word": word, "reading": str(item.get("reading", "")).strip()[:100], "meaning": str(item.get("meaning", "")).strip()[:300]})
        with reading_jobs_lock:
            reading_jobs[job_id].update(status="completed", stage="completed", stage_label="読解文章の準備完了", result={"title": title, "passage": passage, "candidates": candidates}, finished_at=time.time())
    except Exception as exc:
        app.logger.exception("Reading practice generation failed")
        with reading_jobs_lock:
            reading_jobs[job_id].update(status="failed", stage="failed", stage_label="生成に失敗しました", error=str(exc), finished_at=time.time())

@app.route("/api/reading/start", methods=["POST"])
def start_reading():
    data = request.get_json(silent=True) or {}
    level = str(data.get("level", "N3"))
    length = str(data.get("length", "medium"))
    if level not in ("N3", "N2", "N1") or length not in ("short", "medium", "long"):
        return jsonify({"error": "Invalid reading settings."}), 400
    job_id = uuid.uuid4().hex
    with reading_jobs_lock:
        for old_id, job in list(reading_jobs.items()):
            if job.get("finished_at", time.time()) < time.time() - 900:
                reading_jobs.pop(old_id, None)
        reading_jobs[job_id] = {"status": "running", "stage": "accepted", "stage_label": "リクエストを受け付けました", "created_at": time.time()}
    threading.Thread(target=_generate_reading, args=(job_id, level, length), daemon=True).start()
    return jsonify({"job_id": job_id, "status_url": f"/api/reading/{job_id}"}), 202

@app.route("/api/reading/<job_id>")
def reading_status(job_id):
    with reading_jobs_lock:
        job = reading_jobs.get(job_id)
        if job is None:
            return jsonify({"error": "Reading request not found or expired."}), 404
        return jsonify({**{key: value for key, value in job.items() if key not in ("created_at", "finished_at")}, "elapsed_seconds": round(time.time() - job["created_at"], 1)})

@app.route("/api/health")
def api_health():
    return jsonify({"status": "ok"})


@app.route("/api/stats")
def api_stats():
    user = signed_in_user()
    if user is not None:
        return jsonify({"count": len(accounts.list_words(user["id"], "main"))})
    try:
        vocabulary = read_vocabulary()
        return jsonify({"count": len(vocabulary)})
    except Exception as exc:
        app.logger.exception("Could not read vocabulary stats")
        return jsonify({"error": str(exc)}), 502


if __name__ == "__main__":
    app.run(debug=True)