"""بروفة محلية لقراءة ملف واحد من مجلد اختبار بلا شبكة أو صلاحيات كتابة."""
import os
from pathlib import Path
import socket
import stat
import subprocess
import sys


def read_sample(name):
    parts = name.split('/')
    if any(part in ('', '.', '..') for part in parts):
        raise ValueError('مسار خارج النطاق')
    directory = os.O_DIRECTORY | os.O_NOFOLLOW | os.O_RDONLY
    fd = os.open('/work', directory)
    try:
        for part in parts[:-1]:
            child = os.open(part, directory, dir_fd=fd)
            os.close(fd)
            fd = child
        item = os.open(parts[-1], os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd)
        with os.fdopen(item, 'rb') as stream:
            if not stat.S_ISREG(os.fstat(item).st_mode):
                raise ValueError('ليس ملفًا عاديًا')
            return stream.read(65)
    finally:
        os.close(fd)


def probe(folder, name):
    return subprocess.run([
        'bwrap', '--unshare-all', '--die-with-parent', '--clearenv',
        '--ro-bind', '/usr', '/usr', '--symlink', 'usr/lib64', '/lib64',
        '--symlink', 'usr/lib', '/lib', '--dev', '/dev',
        '--ro-bind', str(Path(folder).resolve()), '/work',
        '--ro-bind', str(Path(__file__).resolve()), '/probe.py',
        '/usr/bin/python3', '-IB', '/probe.py', name,
    ], capture_output=True, timeout=10)


if __name__ == '__main__':
    if {name for _, name in socket.if_nameindex()} != {'lo'}:
        sys.exit('العزل غير مثبت')
    try:
        data = read_sample(sys.argv[1])
    except (ValueError, OSError):
        sys.exit(2)
    sys.exit(0 if data == b'fixture' else 3)
