"""نسخ مراجع القفل المحلية فقط دون تنزيل أو حذف أو تعديل النسخة السابقة."""
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def directory(root):
    lock = (root/'production/sources.lock.json').read_bytes()
    base = Path(os.getenv('XDG_DATA_HOME') or Path.home()/'.local/share')
    if not base.is_absolute():
        raise ValueError('مسار البيانات غير مطلق')
    return base/'agent-os/creative-sources'/hashlib.sha256(lock).hexdigest()


def verified(folder, specs):
    if folder.resolve() != folder:
        raise ValueError('مسار مرتبط')
    for name, spec in specs.items():
        if not re.fullmatch(r'[\w-]+\.(md|txt|json)', name):
            raise ValueError('اسم مصدر غير صالح')
        path = folder/name
        if path.is_symlink() or not path.is_file() or path.stat().st_size != spec['size']:
            raise ValueError(name)
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != spec['sha256']:
            raise ValueError(name)
        yield name, spec, data


def sources(root):
    folder = directory(root)
    if not folder.exists() and not folder.is_symlink():
        folder = root/'.expert-graph/creative-sources'
    specs = json.loads((root/'production/sources.lock.json').read_text())
    if not folder.exists():
        return
    # يبقى التثبيت الجزئي القديم صالحًا حتى اكتمال النقل.
    if folder == root/'.expert-graph/creative-sources':
        specs = {name: spec for name, spec in specs.items() if (folder/name).is_file()}
    for name, spec, data in verified(folder, specs):
        yield name, spec, data.decode()


def migrate(root):
    target = directory(root)
    specs = json.loads((root/'production/sources.lock.json').read_text())
    if target.parent.resolve() != target.parent:
        raise ValueError('مسار مرتبط')
    target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    if not target.exists():
        with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
            stage = Path(tmp)/'verified'
            stage.mkdir(mode=0o700)
            for name, _, data in verified(root/'.expert-graph/creative-sources', specs):
                (stage/name).write_bytes(data)
            list(verified(stage, specs))
            stage.rename(target)
    return len(list(verified(target, specs)))


if __name__ == '__main__':
    print('مصادر مطابقة', migrate(ROOT))
