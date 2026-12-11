import sys
from unittest import mock
for name in ["azure","azure.core","azure.core.exceptions","azure.identity","azure.storage","azure.storage.blob"]:
    sys.modules.setdefault(name, mock.MagicMock())
sys.path.insert(0, "/tmp/tango_old/tangoapp")
import os; os.chdir("/tmp/tango_old/tangoapp"); os.environ["GITHUB_STATIONS_DB_PATH"]="/tmp/tango_old/stations.json"
import app as a
a.read_visit_count = lambda: 100
a.app.run(port=5056)
