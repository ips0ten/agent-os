"""اختبار سلبي وإيجابي ببيانات مولّدة، دون طباعة القيم أو الاتصال بمزوّد."""
import json
from pathlib import Path
import secrets
import shutil
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
binary = shutil.which('gitleaks') or Path.home()/'.local/lib/agent-os/gitleaks'
with tempfile.TemporaryDirectory() as tmp:
    base = Path(tmp)
    folder = base/'Agent OS V2/skills/seo/references'
    folder.mkdir(parents=True)
    lock = folder/'sources.lock.json'
    report = base/'report.json'
    def scan():
        result = subprocess.run([binary,'dir','--redact','--exit-code','17','--config',root/'.gitleaks.toml',
                                 '--report-path',report,folder],cwd=root,capture_output=True)
        if result.returncode not in (0,17):raise RuntimeError('فشل تشغيل Gitleaks')
        return json.loads(report.read_text())
    lock.write_text(json.dumps({'files':{'manual.md':secrets.token_hex(32)}}))
    if scan():raise RuntimeError('إنذار على بصمة عادية')
    lock.write_text(json.dumps({'github_token':'ghp_'+secrets.token_hex(18),
                                'api_key':secrets.token_hex(20), 'api_key_hex':secrets.token_hex(32)},indent=2))
    results=scan()
    if not {2,3,4} <= {r['StartLine'] for r in results}:raise RuntimeError('أخفت القواعد سرًا اصطناعيًا')
    print('sources.lock.json: digest=0 synthetic=3/3 (including 64 hex)')
