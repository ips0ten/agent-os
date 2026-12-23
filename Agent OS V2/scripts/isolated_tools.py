"""بوابة وصفات محلية ثابتة للملفات غير الموثوقة. لا تقبل وسائط تشغيل من العميل."""
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import tempfile
import time

import telemetry

BIN = Path('/usr/bin')
WORKER = Path(__file__).resolve().with_name('recipe_worker.py')
RECIPES = {'media': 'ffprobe', 'archive': 'python3', 'isolation': 'python3'}
LIMIT = 128 * 1024 * 1024


def contract(recipe):
    if recipe not in RECIPES:
        raise ValueError('وصفة غير مسموحة')
    paths = [BIN/name for name in ('bwrap', 'prlimit', 'python3', RECIPES[recipe])]
    hashes = {}
    for path in [*paths, WORKER]:
        target = path.resolve(strict=True)
        st = target.stat()
        if (path != WORKER and (st.st_uid != 0 or not target.is_relative_to('/usr'))) or st.st_mode & 0o022:
            raise ValueError('هوية أداة غير موثوقة')
        hashes[str(path)] = hashlib.sha256(target.read_bytes()).hexdigest()
    return dict(recipe=recipe, binary=str(paths[-1]), sha256=hashes, network=False,
                input='read-only', output='private-json', timeout_s=12, max_bytes=LIMIT)


def last_test(recipe):
    base = Path(os.getenv('XDG_CACHE_HOME') or Path.home()/'.cache')
    return base/'agent-os-v2'/('isolated-'+recipe+'.json')


def capabilities():
    results = {}
    for recipe in RECIPES:
        try:
            spec = contract(recipe)
        except (OSError, ValueError):
            results[recipe] = {'status': 'unavailable'}
            continue
        results[recipe] = dict(spec, status='untested', ttl_s=3600)
        try:
            path = last_test(recipe)
            if path.resolve() != path or path.stat().st_size > 8192:
                continue
            record = json.loads(path.read_text())
            tested = record['tested_at']
            if record['contract'] == spec and type(tested) is int:
                results[recipe].update(tested_at=tested, status=(
                    'expired' if not 0 <= time.time()-tested < 3600 else record['status']))
        except (OSError, ValueError, KeyError, TypeError):
            continue
    return results


def remember(spec, status):
    target = last_test(spec['recipe'])
    if target.resolve() != target:
        return
    target.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with tempfile.NamedTemporaryFile('w', dir=target.parent, delete=False) as stream:
        json.dump(dict(contract=spec, tested_at=int(time.time()), status=status), stream)
    os.replace(stream.name, target)


def run(recipe, file):
    spec = contract(recipe)
    file = Path(file).absolute()
    if file.resolve() != file or not stat.S_ISREG(file.lstat().st_mode) or file.stat().st_size > LIMIT:
        raise ValueError('مدخل غير مباشر أو كبير')
    start = time.monotonic()
    status = 'error'
    try:
        with tempfile.TemporaryDirectory() as temp:
            snapshot = Path(temp)/'input'
            output_dir = Path(temp)/'output'
            output_dir.mkdir()
            with os.fdopen(os.open(file, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), 'rb') as source:
                if not stat.S_ISREG(os.fstat(source.fileno()).st_mode):
                    raise ValueError('ملف غير عادي')
                with snapshot.open('xb') as dest:
                    remaining = LIMIT
                    while chunk := source.read(65536):
                        remaining -= len(chunk)
                        if remaining < 0:
                            raise ValueError('حجم غير صالح')
                        dest.write(chunk)
            cmd = ['/usr/bin/prlimit', '--cpu=8', '--as=1073741824', '--fsize=65536',
                   '--nofile=64', '--', '/usr/bin/bwrap', '--unshare-all', '--die-with-parent',
                   '--new-session', '--clearenv', '--setenv', 'PATH', '/usr/bin',
                   '--setenv', 'LD_LIBRARY_PATH', '/usr/lib64/pipewire-0.3/jack', '--ro-bind', '/usr', '/usr', '--symlink', 'usr/lib64', '/lib64',
                   '--symlink', 'usr/lib', '/lib', '--dev', '/dev',
                   '--ro-bind', str(WORKER), '/task.py', '--ro-bind', str(snapshot), '/input',
                   '--bind', str(output_dir), '/out', '--remount-ro', '/', '--chdir', '/out',
                   '/usr/bin/python3', '-IB', '/task.py', recipe]
            subprocess.run(cmd, timeout=spec['timeout_s'], stdin=subprocess.DEVNULL,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env={}, check=True)
            output = output_dir/'result.json'
            if not stat.S_ISREG(output.lstat().st_mode) or output.stat().st_size > 65536:
                raise ValueError('نتيجة غير صالحة')
            result = json.loads(output.read_bytes())
            if result.get('recipe') != recipe or result.get('passed') is not True:
                raise ValueError('فشل التحقق')
            status = 'ok'
            return dict(result, contract=spec, tested_at=int(time.time()), ttl_s=3600)
    except subprocess.SubprocessError:
        raise ValueError('رفض المدخل أو تعذر تشغيل الوصفة المعزولة') from None
    finally:
        remember(spec, status)
        if os.getenv('AGENT_OS_SESSION'):
            tool = 'ffprobe' if recipe == 'media' else 'other'
            telemetry.record(telemetry.SESSION, 'tool:'+tool, status, (time.monotonic()-start)*1000)


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('recipe', choices=RECIPES)
    parser.add_argument('input', type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.recipe, args.input), ensure_ascii=False))
