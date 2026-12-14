"""検索 and 読解 use your own account's My vocabulary, not the old GitHub db.json (2026-12-14).
Runs the app in-process with a pretend Azure sign-in. Usage: python dev/scripts/mywordstest.py"""
import base64, json, os, shutil, sys, time
from unittest import mock

# Pretend Azure: the real Azure libraries aren't needed for this test.
for name in ["azure", "azure.core", "azure.core.exceptions", "azure.identity", "azure.storage", "azure.storage.blob"]:
    sys.modules.setdefault(name, mock.MagicMock())
STORE = "/tmp/tango-mywords-store"
shutil.rmtree(STORE, ignore_errors=True)
os.environ.update({"ACCOUNTS_ENABLED": "true", "WEBSITE_AUTH_ENABLED": "True", "OWNER_EMAIL": "owner@example.com",
                   "ALLOWED_EMAILS": "friend@example.com", "ACCOUNTS_LOCAL_DIR": STORE})
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, REPO + "/tangoapp"); os.chdir(REPO + "/tangoapp")
import app as tango
import accounts

fails = []
def check(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond: fails.append(msg)

def azure_header(user_id, email):
    """What Azure adds to each request when it knows who you are."""
    claims = {"claims": [{"typ": "oid", "val": user_id}, {"typ": "email", "val": email}]}
    return {"X-MS-CLIENT-PRINCIPAL": base64.b64encode(json.dumps(claims).encode()).decode()}

# The old GitHub list has 古語 only; the account deck has 新語 only.
github_words = [{"word": "古語", "reading": "こご", "meaning": "old word"}]
tango.read_vocabulary = lambda deck="main": github_words
tango.lookup_jisho = lambda word: []
client = tango.app.test_client()
me = azure_header("u1", "friend@example.com")
client.get("/api/me", headers=me)  # first visit makes the decks
accounts.add_word("u1", "main", {"word": "新語", "reading": "しんご", "meaning": "new word"})

# 1. 検索 looks in the account's My vocabulary.
r = client.post("/api/vocabulary/search", json={"word": "新語"}, headers=me)
check(r.get_json().get("source") == "database", "search finds a word from the account deck")
r = client.post("/api/vocabulary/search", json={"word": "古語"}, headers=me)
check(r.get_json().get("source") != "database", "search no longer finds a word only on GitHub")

# 2. 読解 writes the passage with the account's words.
prompts = []
def fake_ai(messages, **kwargs):
    prompts.append(messages[-1]["content"])
    answer = {"title": "題", "passage": "あ" * 400, "candidates": [{"word": "新語"}, {"word": "別語"}]}
    return {"choices": [{"message": {"content": json.dumps(answer, ensure_ascii=False)}}]}
tango.run_azure_ai = fake_ai
r = client.post("/api/reading/start", json={"level": "N3", "length": "short"}, headers=me)
status_url = r.get_json()["status_url"]
for _ in range(50):
    job = client.get(status_url, headers=me).get_json()
    if job.get("status") in ("completed", "done", "failed") or job.get("result"):
        break
    time.sleep(0.1)
check(prompts and "新語" in prompts[0] and "古語" not in prompts[0], "reading uses the account's words")
words = [c["word"] for c in (job.get("result") or {}).get("candidates", [])]
check(words == ["別語"], f"reading only offers words you don't have yet {words}")

# 3. If My vocabulary was deleted, the first deck is used.
accounts.create_deck("u1", "Travel", deck_id="travel", order=1)
accounts.add_word("u1", "travel", {"word": "旅行", "reading": "りょこう", "meaning": "trip"})
accounts.delete_deck("u1", "main")
r = client.post("/api/vocabulary/search", json={"word": "旅行"}, headers=me)
check(r.get_json().get("source") == "database", "without My vocabulary, search uses the first deck")

shutil.rmtree(STORE, ignore_errors=True)
print("ALL PASS" if not fails else f"{len(fails)} FAILED")
