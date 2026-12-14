"""اكتشاف محلي فقط. لا ينفذ المسار أو ينقل ملف الإعداد إلى الموجز."""
import json
import os
from pathlib import Path
import shutil
import sys

TOOLS = ('blender', 'ffmpeg', 'ffprobe', 'aria2c', 'resolve', 'unreal')


def discover(config=None):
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
    for name in TOOLS:
        raw = tools.get(name) or shutil.which('UnrealEditor' if name == 'unreal' else name)
        if not raw or not Path(raw).is_absolute():
            continue
        p = Path(raw).resolve()
        if p.is_file() and os.access(p, os.X_OK) and not p.stat().st_mode & 0o022:
            result[name] = str(p)
    return result


if __name__ == '__main__':
    paths = discover()
    if len(sys.argv) == 1:
        print(json.dumps(paths,ensure_ascii=False))
    elif len(sys.argv) == 2 and sys.argv[1] in paths:
        print(paths[sys.argv[1]])
    else:
        raise SystemExit('الأداة غير متاحة')
