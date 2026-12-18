"""تحقق من حزمة ملفات تجريبية وبيان مكوناتها الموقّع بمفتاح موثوق مستقل."""
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess


def inventory(root):
    files = []
    root = Path(root)
    if root.is_symlink() or not root.is_dir():
        raise ValueError('جذر غير صالح')

    def fail(error):
        raise error

    entries = []
    for folder, dirs, names in os.walk(root, onerror=fail):
        entries.extend(Path(folder) / name for name in dirs + names)
    for item in sorted(entries):
        if item.is_symlink():
            raise ValueError('رابط في الحزمة')
        if item.is_file():
            files.append({'path': item.relative_to(root).as_posix(),
                          'sha256': sha256(item.read_bytes()).hexdigest()})
        elif not item.is_dir():
            raise ValueError('عنصر غير مدعوم')
    if not files:
        raise ValueError('حزمة فارغة')
    return files


def ready(root, manifest, signature, trusted_key):
    """المدخلات محلية ثابتة طوال الفحص. لا ينشر هذا الإجراء الملفات."""
    try:
        data = manifest.read_bytes()
        verify = subprocess.run(['openssl', 'dgst', '-sha256', '-verify', str(trusted_key),
                                 '-signature', str(signature)], input=data, capture_output=True, timeout=10)
        if verify.returncode:
            return False
        return json.loads(data) == {'components': inventory(root)}
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return False
