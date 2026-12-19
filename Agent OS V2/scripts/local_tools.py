"""الاكتشاف بلا تنفيذ. الفحص التشغيلي محلي وصريح فقط."""
import json
import os
from pathlib import Path
import shutil
import sys
import subprocess
import time

import telemetry

TOOLS = ('blender', 'ffmpeg', 'ffprobe', 'aria2c', 'resolve', 'unreal')


DETECT_ONLY = ('gitleaks', 'semgrep', 'ast-grep', 'whisper-cli', 'bwrap', 'podman', 'craft-ai-mcp', 'node', 'google-chrome')
DETECT_ONLY += tuple(name + 'craft-cli' for name in (
    'film', 'sound', 'light', 'texture', 'vector', 'photo', 'design', 'effect',
    'word', 'deck', 'grid', 'pdf'))


def registry(config=None):
    config = config or Path.home()/'.config/agent-os/local-tools.json'
    tools = {}
    if config.is_symlink():
        raise ValueError('ملف إعداد مرتبط')
    if config.exists():
        info = config.stat()
        if not config.is_file() or info.st_uid != os.getuid() or info.st_mode & 0o022:
            raise ValueError('إعداد محلي غير موثوق')
        data = json.loads(config.read_text())
        if data.get('version') != 1 or not isinstance(data.get('tools'), dict):
            raise ValueError('صيغة الإعداد غير مدعومة')
        tools = data['tools']
    result = {}
    for name in TOOLS + DETECT_ONLY:
        system = shutil.which('UnrealEditor' if name == 'unreal' else name)
        raw = tools.get(name, system)
        entry = result[name] = dict(status='unobserved', test='untested',
                                    source='config' if name in tools else 'PATH')
        if name == 'blender' and system:
            entry['path_candidate'] = str(Path(system).resolve())
        if not raw or not Path(raw).is_absolute():
            continue
        p = Path(raw).resolve()
        if p.is_file() and os.access(p, os.X_OK) and not p.stat().st_mode & 0o022:
            entry.update(path=str(p), status='detected')
    return result


def discover(config=None):
    return {name: item['path'] for name, item in registry(config).items()
            if item['status'] == 'detected'}


def run_tool(name, args, **kwargs):
    """للوصفات المحلية الموثوقة فقط. لا تُسجّل الأوامر أو مسارات العميل."""
    if name not in ('ffmpeg', 'ffprobe', 'blender', 'node'):
        raise ValueError('خارج مسار الفحص')
    binary = discover().get(name)
    if not binary:
        raise FileNotFoundError(name)
    start = time.monotonic()
    status = 'error'
    try:
        kwargs.setdefault('timeout', 120)
        kwargs.setdefault('check', True)
        if not {'stdout', 'stderr'} & kwargs.keys():
            kwargs.setdefault('capture_output', True)
        result = subprocess.run([binary, *args], **kwargs)
        if result.returncode == 0:
            status = 'ok'
        return result
    finally:
        if 'AGENT_OS_SESSION' in os.environ:
            telemetry.record(telemetry.SESSION, 'tool:' + name, status,
                             (time.monotonic() - start) * 1000)


def probe():
    result = registry()
    for name in ('blender', 'ffmpeg', 'ffprobe'):
        entry = result[name]
        if 'path' not in entry:
            continue
        try:
            flag = '--version' if name == 'blender' else '-version'
            entry['version'] = run_tool(name, [flag], text=True, timeout=15).stdout.splitlines()[0]
            entry['test'] = 'version'
        except (OSError, subprocess.SubprocessError, IndexError):
            entry['test'] = 'failed'
    codecs = {}
    for container, encoder in [('mp4', 'h264_nvenc'), ('webm', 'libvpx-vp9')]:
        try:
            run_tool('ffmpeg', ['-nostdin', '-v', 'error', '-f', 'lavfi', '-i',
                     'testsrc2=size=320x180:rate=30', '-frames:v', '6', '-c:v',
                     encoder, '-f', 'null', '-'], timeout=30)
            codecs[container] = encoder
        except (OSError, subprocess.SubprocessError):
            codecs[container] = 'unobserved'
    return dict(tools=result, verified_encoders=codecs)


if __name__ == '__main__' and sys.argv[1:] in (['--capabilities'], ['--probe']):
    print(json.dumps(probe() if sys.argv[1] == '--probe' else registry(), ensure_ascii=False))
elif __name__ == '__main__':
    paths = discover()
    if len(sys.argv) == 1:
        print(json.dumps(paths,ensure_ascii=False))
    elif len(sys.argv) == 2 and sys.argv[1] in paths:
        print(paths[sys.argv[1]])
    else:
        raise SystemExit('الأداة غير متاحة')
