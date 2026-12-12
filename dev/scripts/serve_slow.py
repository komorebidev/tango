"""Like serve_acct.py, but every request waits SLOW_MS (default 2500) while the file
/tmp/tango-slow exists: a stand-in for a sleepy server. Usage:
python dev/scripts/serve_slow.py 5074 owner@example.com"""
import os, sys, time, runpy
os.environ.setdefault("ACCT_STORE", "/tmp/tango-acct-store-slow")
SLOW = int(os.environ.get("SLOW_MS", "2500")) / 1000
import flask
_orig = flask.Flask.__call__
def _slow(self, environ, start_response):
    if os.path.exists("/tmp/tango-slow"):
        time.sleep(SLOW)
    return _orig(self, environ, start_response)
flask.Flask.__call__ = _slow
runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "serve_acct.py"), run_name="__main__")
