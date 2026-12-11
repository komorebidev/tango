import sys, types
from unittest import mock
for name in ["azure","azure.core","azure.core.exceptions","azure.identity","azure.storage","azure.storage.blob","openai","azure.ai","azure.ai.inference","azure.ai.inference.models","azure.core.credentials"]:
    sys.modules.setdefault(name, mock.MagicMock())
sys.path.insert(0, "/home/claude/tango/tangoapp")
import os; os.chdir("/home/claude/tango/tangoapp")
import app as a
a.read_visit_count = lambda: 100
c=a.app.test_client()
for u in ['/','/reading','/add-vocabulary','/vocabulary-search','/static/tango.css','/api/vocabulary?deck=main']:
    r=c.get(u); print(u, r.status_code, len(r.data))
    if u=='/': open('/tmp/home.html','wb').write(r.data)
