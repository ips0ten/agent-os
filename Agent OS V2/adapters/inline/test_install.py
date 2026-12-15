"""اكتشاف الإضافة دون مزود أو إرسال prompt أو تعديل منزل المستخدم."""
import os
from pathlib import Path
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
with tempfile.TemporaryDirectory(dir=HERE) as tmp:
    home = Path(tmp)
    env = dict(HOME=tmp, PATH=os.environ['PATH'], PI_OFFLINE='1', OPENAI_API_KEY='offline-placeholder')

    def run(*args, ok=True, data=''):
        result = subprocess.run(args, cwd=tmp, env=env, input=data, text=True,
                                capture_output=True, timeout=30)
        assert (result.returncode == 0) == ok, result.stderr[:300]
        return result.stdout

    def install(*args, **kwargs):
        return run('python3', '-B', str(HERE / 'install.py'), *args, **kwargs)

    hosts = ['pi', 'omp']
    for host in hosts:
        (home / f'.{host}/agent').mkdir(parents=True)
    ext = home / '.pi/agent/extensions'
    install()
    assert not ext.exists()
    ext.symlink_to(home)
    install('apply', ok=False)
    ext.unlink()
    install('apply')
    install('apply')
    for host in hosts:
        flags = ['--no-lsp', '--model', 'openai/gpt-4o'] if host == 'omp' else []
        output = run(host, '--mode', 'rpc', '--no-session', '--offline', *flags,
                     data='{"type":"get_commands","id":"test"}\n')
        assert 'agent-os-session' in output, host
        print(host, 'RPC: /agent-os-session')
    install('rollback')
    install('rollback')
    target = ext / 'agent-os-v2-inline.js'
    assert not target.exists()
    target.write_text('خاص')
    install('apply', ok=False)
    install('rollback', ok=False)
    assert target.read_text() == 'خاص'
    print('نجحت المعاينة والتكرار والتراجع ورفض التعارض والروابط')
