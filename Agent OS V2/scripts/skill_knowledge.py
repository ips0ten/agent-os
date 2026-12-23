"""فهرس محلي مشتق من الملاك المسجّلين. الإزاحات محارف Unicode دون تحويل CRLF."""
from contextlib import closing
import hashlib
import os
from pathlib import Path
import re
import sqlite3
import stat

MAX_BYTES = 8_000_000
EXTENSIONS = set('md mdx ipynb adoc texi 1 7 xsd xml txt py js mjs ts tsx css html json jsx glsl sh yaml yml svg geojson GPL LGPL'.split())
HEADINGS = {
    'md': re.compile(r'^#{1,6}[ \t]+(.+?)\s*$'),
    'adoc': re.compile(r'^={1,6}[ \t]+(.+?)\s*$'),
    'texi': re.compile(r'^@(?:chapter|(?:sub)*section)[ \t]+(.+?)\s*$'),
    '1': re.compile(r'^\.S[HS][ \t]+(.+?)\s*$'),
}
HEADINGS['7'] = HEADINGS['1']
HEADINGS['mdx'] = HEADINGS['md']
STOP = set('في ما من على عن مع عند كيف هل كم الى التي هذا هذه او ان و the what is of on how do to with a an for and in or'.split())
MARKS = re.compile('[ً-ْـ]')


def allowed(name):
    return not name.startswith('.') and (name in ('LICENSE','NOTICE','COPYING') or name.rpartition('.')[2] in EXTENSIONS)


def public_part(part, parent):
    if not part or part=='__pycache__':
        return False
    if not part.startswith('.'):
        return True
    return part in ('.agents','.claude') and '/references/upstream/' in parent


def references(root, owner):
    """المسارات العامة فقط، دون اجتياز رابط ولو كان الهدف داخل المشروع."""
    base = f'skills/{owner}/references'
    if any(os.path.islink(os.path.join(root,p)) for p in ('skills',f'skills/{owner}',base)):
        return
    def walk(relative):
        try:
            entries = os.scandir(os.path.join(root,relative))
        except FileNotFoundError:
            return
        with entries:
            for item in entries:
                if not public_part(item.name,relative) or (relative.endswith(('/.agents','/.claude')) and item.name!='skills'):
                    continue
                path = relative+'/'+item.name
                if item.is_dir(follow_symlinks=False):
                    yield from walk(path)
                elif allowed(item.name) and item.is_file(follow_symlinks=False):
                    yield path,item
    yield from walk(base)


def sources(root, owners, include_playbooks=True):
    if include_playbooks and not (root/'playbooks').is_symlink():
        for path in sorted((root/'playbooks').glob('*.md')):
            if not path.is_symlink() and path.is_file():
                rel='playbooks/'+path.name
                yield 'playbooks',rel,rel,path.stat()
    if os.path.islink(os.path.join(root,'skills')):
        return
    for owner in owners:
        if os.path.islink(os.path.join(root,'skills',owner)):
            continue
        rel = f'skills/{owner}/SKILL.md'
        try:
            info=os.lstat(os.path.join(root,rel))
        except FileNotFoundError:
            pass
        else:
            if stat.S_ISREG(info.st_mode):
                yield owner,owner,rel,info
        for rel,item in references(root,owner):
            if '/references/upstream/' in rel or rel.endswith('.md'):
                yield owner,rel,rel,item.stat(follow_symlinks=False)


def normalize(text):
    return MARKS.sub('',text.casefold()).translate(str.maketrans('أإآ','ااا'))


def original_offset(text, normalized_offset):
    """Map a normalized Unicode character position back to the original text."""
    # Hamza translation is one-to-one; casefold can expand a character and
    # MARKS can remove one. Neither change is represented in the stored original.
    if not MARKS.search(text) and len(text.casefold()) == len(text):
        return normalized_offset
    for index, char in enumerate(text):
        if MARKS.fullmatch(char):
            continue
        normalized_offset -= len(char.casefold())
        if normalized_offset < 0:
            return index
    return 0


def chunks(path):
    heading = HEADINGS.get(path.suffix[1:])
    start = pos = 0
    title = ''
    buf = []
    fence = None
    with path.open(encoding='utf-8',newline='') as stream:
        for line in stream:
            if path.suffix=='.md' and line.lstrip().startswith(('```','~~~')):
                marker=line.lstrip()[:3]
                if fence is None or fence==marker:
                    fence=None if fence else marker
            match = heading and not fence and heading.match(line)
            if buf and (match or pos-start+len(line)>3000):
                yield start,title,''.join(buf)
                start,buf = pos,[]
            if match:
                title=match[1].strip()[:160]
            for i in range(0,len(line),3000):
                if i:
                    yield start,title,''.join(buf)
                    start,buf=pos,[]
                piece=line[i:i+3000]
                buf.append(piece)
                pos+=len(piece)
        if buf:
            yield start,title,''.join(buf)


def cache_file(root):
    base=Path(os.getenv('XDG_CACHE_HOME') or Path.home()/'.cache')/'agent-os-v2'
    base.mkdir(mode=0o700,parents=True,exist_ok=True)
    name=hashlib.sha256(os.fsencode(root)).hexdigest()[:24]
    db=base/f'skills-v3-{name}.sqlite3'
    if base.is_symlink() or db.is_symlink():
        raise ValueError('مسار فهرس غير مباشر')
    return db


def refresh(db,root,owners,scope):
    db.execute('CREATE TABLE IF NOT EXISTS files(key TEXT PRIMARY KEY,owner TEXT,stamp TEXT,first_id INTEGER,last_id INTEGER)')
    db.execute('CREATE VIRTUAL TABLE IF NOT EXISTS sections USING fts5(title,body,owner UNINDEXED,key UNINDEXED,pos UNINDEXED,original UNINDEXED)')
    # عند أول تشغيل ابنِ كامل الفهرس. بعدها تحقّق من ملفات المالك فقط حتى نحتاج البحث العام.
    if not db.execute('SELECT 1 FROM files LIMIT 1').fetchone():
        scope=''
    entries=db.execute("SELECT key,stamp,first_id,last_id FROM files WHERE ?='' OR owner=?",(scope,scope))
    existing={k:(stamp,a,b) for k,stamp,a,b in entries}
    pending=[]
    for owner,key,rel,stat in sources(root,[scope] if scope else owners,not scope):
        if stat.st_size>MAX_BYTES:
            continue
        stamp=f'{stat.st_ino}:{stat.st_mtime_ns}:{stat.st_ctime_ns}:{stat.st_size}'
        if key in existing and existing[key][0]==stamp:
            del existing[key]
        else:
            pending.append((owner,key,rel,stamp))
    for key,(_,a,b) in existing.items():
        db.execute('DELETE FROM sections WHERE rowid BETWEEN ? AND ?', (a,b))
        db.execute('DELETE FROM files WHERE key=?',(key,))
    for owner,key,rel,stamp in pending:
        path=root/rel
        if path.resolve()!=path:
            raise ValueError('مرجع غير مباشر')
        first=last=None
        for pos,title,body in chunks(path):
            last=db.execute('INSERT INTO sections VALUES (?,?,?,?,?,?)',
                            (normalize(title),normalize(body),owner,key,pos,body)).lastrowid
            if first is None:first=last
        db.execute('INSERT INTO files VALUES (?,?,?,?,?)',(key,owner,stamp,first,last))


def search(root, owners, query, skill, top_k, *, baseline=False):
    """المسار القديم للمقارنة المحلية فقط. لا يقبل MCP خيار baseline."""
    key_query = normalize(query.strip()).strip('؟? ')
    key_query = re.sub(r'^(?:كيف (?:افحص|اقيس|اكشف)|ما هو|ما هي|اريد) ', '', key_query)
    alternative = None if baseline else ALIASES.get(skill, {}).get(key_query)
    # نزيل بادئة السؤال فقط حين تكون العبارة الباقية مدخلاً معتمدًا.
    result = _lookup(root, owners, key_query if alternative else query, skill, top_k, baseline)
    if alternative and result['abstained']:
        result = _lookup(root, owners, alternative, skill, top_k, False)
        result.update(fallback=True, retry=alternative)
    return result


def _lookup(root, owners, query, skill, top_k, baseline):
    words=list(dict.fromkeys(w for w in re.findall(r'[^\W_]+',normalize(query)) if len(w)>1 and w not in STOP))
    hits=[]
    fallback=False
    if words:
        # لا تكفي كلمة عامة مشتركة في سؤال عربي قصير، ولا نشترط اجتماع الترجمتين.
        joiner=' AND ' if len(words)<=3 and all(re.fullmatch('[ء-ي]+',w) for w in words) else ' OR '
        expression=joiner.join(f'"{w}"' for w in words)
        with closing(sqlite3.connect(cache_file(root),timeout=10)) as db,db:
            db.execute('PRAGMA cache_size=-512')
            db.execute('BEGIN IMMEDIATE')
            marks=','.join('?' for _ in words)
            sql=f'''SELECT owner,key,pos,original,instr(highlight(sections,1,char(1),char(2)),char(1))
                    FROM sections WHERE sections MATCH ? AND (?='' OR owner=?)
                    ORDER BY (title=?) DESC,(title IN ({marks})) DESC,bm25(sections,8,1),rowid LIMIT ?'''
            for scope in ([skill,''] if baseline and skill else [skill]):
                refresh(db,root,owners,scope)
                for owner,key,pos,body,match in db.execute(sql,(expression,scope,scope,normalize(query.strip()),*words,top_k)):
                    start=max(0,original_offset(body,match-1)-100) if match else 0
                    quote=body[start:start+400].strip()
                    hits.append(dict(key=key,offset=pos,domain=owner,uri=key,locator=f'offset:{pos}',
                                     quote=quote,external_data='/references/upstream/' in key))
                if hits:
                    fallback=bool(skill and not scope)
                    break
    return dict(mode='fts5-bm25',skill=skill,fallback=fallback,evidence=hits,
                status='ok' if hits else 'no_evidence',abstained=not hits)


# حصر المرادفات بالمالك. لا نعيد تفسير كلمات مقتطعة من سؤال أطول.
ALIASES = {
    'video-production': {
        'لقطة ثابتة': 'freezedetect', 'تجمد الصورة': 'freezedetect', 'freeze': 'freezedetect',
        'لوحة الاطارات': 'contact sheets', 'اطار اسود': 'blackdetect',
        'تجمد': 'freezedetect', 'التجمد': 'freezedetect', 'تجمد الفيديو': 'freezedetect',
        'توقف حركة الكادر': 'freezedetect', 'سواد عابر وحيد': 'blackdetect',
        'لوحة مصغرات اللقطات': 'contact sheets', 'ترقيع مشاهد منفصلة': 'patching',
        'الفا مضروبة مسبقا': 'premultiplied', 'منظار متجهات اللون': 'vectorscope',
        'تحرير القطع الدرامي': 'film editing', 'توجيه الممثلين سينمائيا': 'cinematic directing',
        'مراجعة جودة المرئيات': 'visual quality review', 'تسليم وسيط المونتاج': 'dnxhr',
    },
    'audio-post': {
        'قياس الجهارة': 'ebur128', 'كشف الصمت': 'silencedetect', 'ضجيج الصوت': 'afftdn',
        'توحيد علو الصوت': 'loudnorm', 'مقياس الجهارة المتكامل': 'ebur128',
        'رصد الصمت المديد': 'silencedetect', 'احصائيات عينات الصوت': 'astats',
        'فلتر تمرير المنخفض': 'lowpass', 'مرشح تمرير المرتفع': 'highpass',
        'مزج مسارات متعددة': 'amix', 'تقاطع تلاشي الصوت': 'acrossfade',
        'تاخير قناة منفردة': 'adelay', 'ازالة ضجيج طيفي': 'afftdn',
    },
    'blender-production': {
        'تكوين عدسة التصوير': 'cinematography', 'صياغة البيئة السينمائية': 'environment',
        'محاكاة مؤثرات اللقطة': 'simulation', 'تطوير مظهر الخامات': 'look development',
        'تصيير بتسريع انفيديا': 'optix', 'محرك العرض اللحظي': 'eevee',
        'تناثر النقاط الغاوسية': 'gaussian splatting', 'منع التنفيذ التلقائي': 'disable-autoexec',
        'اقنعة فصل المجسمات': 'cryptomatte', 'طبقات المجال الديناميكي': 'openexr',
    },
}
