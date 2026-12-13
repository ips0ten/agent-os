"""انسخ وحدة Git محلية مراجعة كاملة بلا تشغيل كودها أو تعديل المصدر."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
NAME = re.compile(r'[a-z0-9][a-z0-9._-]*')
RISK = re.compile(rb'(?im)\b(?:sudo|eval|exec)\s|\b(?:curl|wget)\b[^\n]*\|\s*(?:ba)?sh|\brm\s+-[rf]|\b(?:npm|pip)\s+(?:i|install)\b|ignore (?:all )?previous instructions')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def inspect(base):
    if base.resolve()!=base or not base.is_dir(): raise ValueError(str(base))
    result={}
    for p in base.rglob('*'):
        if p.is_symlink(): raise ValueError(f'رابط غير مسموح: {p}')
        if p.is_file():
            if p.stat().st_mode & 0o111: raise ValueError(f'ملف تنفيذي: {p}')
            result[p.relative_to(base).as_posix()]=sha(p.read_bytes())
    return result


def verify(refs):
    base=refs/'upstream'
    lock=refs/'sources.lock.json'
    if not base.exists() and not lock.exists() and not base.is_symlink():return
    if lock.is_symlink() or base.is_symlink() or not lock.is_file():raise ValueError(str(refs))
    entries=json.loads(lock.read_text())
    if not entries or set(entries)!={p.name for p in base.iterdir()}:raise ValueError(f'مصادر غير مطابقة: {base}')
    for name,entry in entries.items():
        if not NAME.fullmatch(name) or not re.fullmatch('[0-9a-f]{40}',entry['commit']) or not entry['url'].startswith('https://'):
            raise ValueError(name)
        files=inspect(base/name)
        if not files or files!=entry['files']:raise ValueError(f'ملف مفقود أو معدّل: {name}')
        original=entry['original']
        changed={k for k in set(original)|set(files) if original.get(k)!=files.get(k)}
        if changed!=set(entry['exceptions']) or not all(v.strip() for v in entry['exceptions'].values()):raise ValueError(f'اختلاف غير مبرر: {name}')


def import_unit(repo,commit,unit,refs,name,url,apply=False,exceptions=None):
    if not NAME.fullmatch(name) or not re.fullmatch('[0-9a-f]{40}',commit):raise ValueError(name)
    if not re.fullmatch(r'https://[\w.-]+/[\w./-]+',url):raise ValueError('رابط غير صالح')
    if unit!='.' and not all(NAME.fullmatch(part.lower()) for part in unit.split('/')):raise ValueError(unit)
    if refs.resolve()!=refs:raise ValueError('مسار غير آمن')
    verify(refs)
    target=refs/'upstream'/name
    if target.exists():raise ValueError('لا يُستبدل مصدر موجود؛ راجع التحديث في فرع مستقل')
    def git(*args):return subprocess.check_output(['git','-C',str(repo),*args])
    tree=commit if unit=='.' else commit+':'+unit
    exceptions=exceptions or {}
    original={}; flagged=[]
    with tempfile.TemporaryDirectory(dir=refs.parent) as tmp:
        stage=Path(tmp)/name;stage.mkdir()
        for item in filter(None,git('ls-tree','-rz',tree).split(b'\0')):
            meta,path=item.decode().split('\t',1)
            mode,typ,oid=meta.split()
            if mode not in ('100644','100755') or typ!='blob' or Path(path).is_absolute() or '..' in Path(path).parts or '.git' in Path(path).parts:raise ValueError(path)
            data=git('cat-file','blob',oid);original[path]=sha(data)
            if path in exceptions:continue
            if RISK.search(data) or Path(path).name.startswith('.env'):flagged.append(path)
            p=stage/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data);p.chmod(0o644)
        if not original or set(exceptions)-set(original) or not all(isinstance(x,str) and x.strip() for x in exceptions.values()):raise ValueError('وحدة أو استثناءات غير صالحة')
        files=inspect(stage)
        if not files:raise ValueError('لا ملفات مقبولة')
        print(json.dumps({'files':len(files),'review':flagged,'excluded':list(exceptions)},ensure_ascii=False))
        if not apply:return
        if flagged:raise ValueError('راجع الأوامر المعلّمة قبل الدمج')
        lock=refs/'sources.lock.json';manifest=json.loads(lock.read_text()) if lock.exists() else {}
        manifest[name]=dict(commit=commit,url=url,unit=unit,original=original,files=files,exceptions=exceptions)
        staged=Path(tmp)/'lock';staged.write_text(json.dumps(manifest,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
        target.parent.mkdir(parents=True,exist_ok=True);stage.rename(target);staged.replace(lock)
        verify(refs)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ('repo','commit','unit','skill','source','url'):parser.add_argument(arg)
    parser.add_argument('--apply',action='store_true');parser.add_argument('--exclude',type=Path)
    a=parser.parse_args()
    if a.skill not in json.loads((ROOT/'config/routes.json').read_text()).values():parser.error('مهارة غير مسجلة')
    import_unit(a.repo,a.commit,a.unit,ROOT/'skills'/a.skill/'references',a.source,a.url,a.apply,json.loads(a.exclude.read_text()) if a.exclude else {})
