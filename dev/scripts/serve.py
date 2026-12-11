import os as _os
REPO = _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))  # repo root
import os
import sys
from unittest import mock
for name in ["azure","azure.core","azure.core.exceptions","azure.identity","azure.storage","azure.storage.blob"]:
    sys.modules.setdefault(name, mock.MagicMock())
sys.path.insert(0, REPO + "/tangoapp")
import os; os.chdir(REPO + "/tangoapp"); os.environ["GITHUB_STATIONS_DB_PATH"]=REPO + "/stations.json"
import app as a
a.read_visit_count = lambda: 100
a.app.run(port=5055)
