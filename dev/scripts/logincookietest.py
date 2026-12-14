"""Tango's own login cookie (2026-12-14): it keeps you signed in when Azure forgets you.
Runs the app in-process with a pretend Azure sign-in. Usage: python dev/scripts/logincookietest.py"""
import base64, json, os, shutil, sys, time
from unittest import mock

# Pretend Azure: the real Azure libraries aren't needed for this test.
for name in ["azure", "azure.core", "azure.core.exceptions", "azure.identity", "azure.storage", "azure.storage.blob"]:
    sys.modules.setdefault(name, mock.MagicMock())
STORE = "/tmp/tango-logincookie-store"
shutil.rmtree(STORE, ignore_errors=True)
os.environ.update({"ACCOUNTS_ENABLED": "true", "WEBSITE_AUTH_ENABLED": "True", "OWNER_EMAIL": "owner@example.com",
                   "ALLOWED_EMAILS": "friend@example.com", "ACCOUNTS_LOCAL_DIR": STORE})
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, REPO + "/tangoapp"); os.chdir(REPO + "/tangoapp")
import app as tango
import accounts
import itsdangerous.timed

fails = []
def check(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond: fails.append(msg)

def azure_header(user_id, email):
    """What Azure adds to each request when it knows who you are."""
    claims = {"claims": [{"typ": "oid", "val": user_id}, {"typ": "email", "val": email}, {"typ": "given_name", "val": "Rin"}]}
    return {"X-MS-CLIENT-PRINCIPAL": base64.b64encode(json.dumps(claims).encode()).decode()}

def cookie_of(response):
    return [h for h in response.headers.getlist("Set-Cookie") if h.startswith("tango_login=")]

client = tango.app.test_client()

# 1. Azure knows you: Tango gives you its own cookie.
r = client.get("/api/me", headers=azure_header("u1", "friend@example.com"))
check(r.status_code == 200, "signed in through Azure")
set_cookie = cookie_of(r)
check(bool(set_cookie), "Tango gives its own login cookie")
check(set_cookie and all(flag in set_cookie[0] for flag in ("HttpOnly", "Secure", "SameSite=Lax", "Max-Age=7776000")),
      f"cookie is HttpOnly, Secure, SameSite=Lax, 90 days {set_cookie[:1]}")

# 2. Azure forgets you: the cookie keeps you signed in, as the same person.
r = client.get("/api/me")
check(r.status_code == 200 and r.get_json().get("email") == "friend@example.com" and r.get_json().get("givenName") == "Rin",
      "Azure forgot, Tango's cookie still signs you in (same email and first name)")
r = client.get("/", follow_redirects=False)
check(r.status_code == 200, "pages open without the login screen")

# 3. A changed cookie is refused.
value = client.get_cookie("tango_login").value
client.set_cookie("tango_login", value[:-3] + ("aaa" if not value.endswith("aaa") else "bbb"))
r = client.get("/api/me")
check(r.status_code == 401, "a changed cookie is refused")
r = client.get("/stats", follow_redirects=False)
check(r.status_code == 302 and "/login" in r.headers["Location"], "…and pages go to the login screen")

# 4. A cookie older than 90 days is refused.
real_time = time.time
with mock.patch.object(itsdangerous.timed.time, "time", lambda: real_time() - 91 * 24 * 60 * 60):
    old_value = accounts._get_login_signer().dumps({"id": "u1", "email": "friend@example.com", "given_name": ""})
client.set_cookie("tango_login", old_value)
check(client.get("/api/me").status_code == 401, "a cookie older than 90 days is refused")

# 5. Someone removed from the invite list is stopped, cookie or not.
client.set_cookie("tango_login", value)
check(client.get("/api/me").status_code == 200, "good cookie works again")
accounts.ALLOWED_EMAILS.discard("friend@example.com")
check(client.get("/api/me").status_code == 403, "removed from the invite list: refused even with the cookie")
accounts.ALLOWED_EMAILS.add("friend@example.com")

# 6. Logging out deletes the cookie and doesn't put it back.
r = client.get("/logout", follow_redirects=False)
deleted = cookie_of(r)
check(len(deleted) == 1 and ("Max-Age=0" in deleted[0] or "expires=Thu, 01 Jan 1970" in deleted[0]), f"logout deletes the cookie {deleted}")
check(client.get_cookie("tango_login") is None, "after logout the browser has no login cookie")
check(client.get("/api/me").status_code == 401, "after logout you are signed out")

# 7. The cookie can't make you someone else: Azure's answer wins when it's there.
client.set_cookie("tango_login", value)
r = client.get("/api/me", headers=azure_header("u2", "owner@example.com"))
check(r.get_json().get("email") == "owner@example.com", "when Azure knows you, Azure's answer is used")

# 8. Same key after a restart (the key is kept in storage).
accounts._login_signer = None
client.set_cookie("tango_login", value)
check(client.get("/api/me").status_code == 200, "cookie still works after a restart (key kept in storage)")

# 9. No cookie at all without Azure sign-in switched on.
with mock.patch.dict(os.environ, {"WEBSITE_AUTH_ENABLED": ""}):
    r = client.get("/api/me", headers=azure_header("u1", "friend@example.com"))
    check(not cookie_of(r), "no Azure sign-in, no cookie")

print("ALL PASS" if not fails else f"{len(fails)} FAILED")
