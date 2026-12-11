import os as _os
REPO = _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))  # repo root
import os
def _store():
    # Works on a temporary copy so tests never change dev/test-data.
    import shutil, tempfile
    d = os.environ.get('ACCT_STORE') or os.path.join(tempfile.gettempdir(), 'tango-acct-store')
    if not os.path.exists(d): shutil.copytree(REPO + '/dev/test-data/acct-store', d)
    return d
import sys, os
from unittest import mock
for name in ["azure","azure.core","azure.core.exceptions","azure.identity","azure.storage","azure.storage.blob"]:
    sys.modules.setdefault(name, mock.MagicMock())
port = int(sys.argv[1]); email = sys.argv[2]
os.environ.update({"ACCOUNTS_ENABLED":"true","DEV_USER_EMAIL":email,"OWNER_EMAIL":"owner@example.com",
  "ALLOWED_EMAILS":"friend@example.com,newbie@example.com","ACCOUNTS_LOCAL_DIR":_store(),
  "GITHUB_STATIONS_DB_PATH":REPO + "/stations.json","GITHUB_COMMON_DB_PATH":REPO + "/common.json","GITHUB_SCHOOL_DB_PATH":REPO + "/school.json"})
sys.path.insert(0, REPO + "/tangoapp")
os.chdir(REPO + "/tangoapp")
import app as a
a.read_visit_count = lambda: 100
a.app.run(port=port)
