"""عامل داخلي في بيئة bwrap فقط."""
import errno
import json
import os
from pathlib import Path
import socket
import stat
import subprocess
import sys
import zipfile


def inspect_zip():
    names = set()
    total = 0
    with zipfile.ZipFile('/input') as z:
        for info in z.infolist():
            name = info.orig_filename
            mode = info.external_attr >> 16
            if (not name or name != info.filename or '\\' in name or ':' in name
                    or any(p in ('', '.', '..') for p in name.removesuffix('/').split('/'))
                    or name.casefold() in names or info.flag_bits & 1):
                raise ValueError('مسار غير صالح')
            names.add(name.casefold())
            total += info.file_size
            if len(names) > 256 or total > 128*1024*1024:
                raise ValueError('تجاوز الميزانية')
            if info.is_dir() and stat.S_IFMT(mode) in (0, stat.S_IFDIR):
                continue
            if (stat.S_IFMT(mode) not in (0, stat.S_IFREG) or mode & 0o111
                    or Path(name).suffix.lower() not in {'.png','.jpg','.jpeg','.wav','.txt','.json','.glb'}):
                raise ValueError('نوع محظور')
            with z.open(info) as stream:
                if stream.read(4).startswith((b'MZ', b'#!', b'\x7fELF')):
                    raise ValueError('ترويسة تنفيذية')
    if not names:
        raise ValueError('أرشيف فارغ')
    return dict(members=len(names), bytes=total)


def isolate():
    for path in ('/input', '/outside'):
        try:
            with open(path, 'ab'):
                raise RuntimeError('كتابة غير مسموحة')
        except OSError as exc:
            if exc.errno not in (errno.EROFS, errno.EACCES):
                raise
    with socket.socket() as sock:
        sock.settimeout(1)
        if sock.connect_ex(('192.0.2.1', 443)) not in (errno.ENETUNREACH, errno.EACCES):
            raise RuntimeError('الشبكة غير معزولة')
    return dict(write_denied=True, network_denied=True)


def media():
    with open('probe.json', 'xb') as out:
        subprocess.run(['/usr/bin/ffprobe', '-v', 'error', '-protocol_whitelist', 'file',
                        '-show_entries', 'stream=codec_type,codec_name,width,height:format=duration',
                        '-of', 'json', '/input'], stdout=out, check=True, timeout=8)
    data = json.loads(Path('probe.json').read_bytes())
    if not data.get('streams'):
        raise ValueError('لا مسارات')
    return data


if __name__ == '__main__':
    if os.getcwd() != '/out' or {n for _, n in socket.if_nameindex()} != {'lo'}:
        sys.exit(2)
    recipe, = sys.argv[1:]
    data = {'media': media, 'archive': inspect_zip, 'isolation': isolate}[recipe]()
    Path('result.json').write_text(json.dumps(dict(recipe=recipe, passed=True, data=data)))
