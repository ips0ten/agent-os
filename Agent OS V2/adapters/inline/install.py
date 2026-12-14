"""ربط اختياري دون الكتابة فوق ملف أو رابط موجود."""
import argparse
import json
import os
from pathlib import Path
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def inspect(host, content):
    home = Path.home().resolve(strict=True)
    agent = home / f'.{host}' / 'agent'
    ext = agent / 'extensions'
    for parent in (agent.parent, agent, ext):
        if parent == ext and not os.path.lexists(parent):
            break
        info = parent.lstat()
        if parent.is_symlink() or not parent.is_dir() or info.st_uid != os.getuid() or info.st_mode & 0o022:
            raise ValueError(f'مجلد غير آمن: {parent}')
    target = ext / 'agent-os-v2-inline.js'
    if not os.path.lexists(target):
        return target, False
    info = target.lstat()
    if (target.is_symlink() or not target.is_file() or info.st_uid != os.getuid() or info.st_nlink != 1
            or info.st_size != len(content) or target.read_bytes() != content):
        raise ValueError(f'تعارض؛ لم يُستبدل الملف: {target}')
    return target, True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', nargs='?', default='preview', choices=['preview', 'apply', 'rollback'])
    parser.add_argument('--host', choices=['pi', 'omp', 'both'], default='both')
    args = parser.parse_args()
    hosts = ['pi', 'omp'] if args.host == 'both' else [args.host]
    source = (HERE / 'activity.js').read_text(encoding='utf-8')
    content = source.replace("'__V2_ROOT__'", json.dumps(str(ROOT))).encode()
    plan = [inspect(host, content) for host in hosts]
    for target, installed in plan:
        if args.action == 'apply' and not installed:
            target.parent.mkdir(mode=0o700, exist_ok=True)
            with tempfile.NamedTemporaryFile(dir=target.parent) as tmp:
                tmp.write(content)
                tmp.flush()
                os.link(tmp.name, target)
            installed = True
        elif args.action == 'rollback' and installed:
            target.unlink()
            installed = False
        print('مثبّت' if installed else 'غير مثبّت', target)


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError) as exc:
        raise SystemExit(str(exc))
