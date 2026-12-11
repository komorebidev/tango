import os as _os
REPO = _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))  # repo root
import os
import sys, os
from unittest import mock
for name in ["azure","azure.core","azure.core.exceptions","azure.identity","azure.storage","azure.storage.blob"]:
    sys.modules.setdefault(name, mock.MagicMock())
os.environ.update({"ACCOUNTS_ENABLED":"true","WEBSITE_AUTH_ENABLED":"True","OWNER_EMAIL":"owner@example.com","ALLOWED_EMAILS":"friend@example.com","ACCOUNTS_LOCAL_DIR":"/tmp/acct-store-auth"})
sys.path.insert(0, REPO + "/tangoapp"); os.chdir(REPO + "/tangoapp")
import app as a
a.app.run(port=5074)
