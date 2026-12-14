"""فهرس قراءة إضافي، لا يستبدل SQLite أو يحمّل أوزانًا من الشبكة."""
from pathlib import Path
import hashlib
import json
import os
import re
import sys
import tempfile
import tomllib

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT/'.expert-graph'
CACHE = DATA/'creative-sources'
INDEX = DATA/'production-qwen3.npz'
MODEL = tomllib.loads((ROOT/'config/rag.toml').read_text())['embeddings']['primary_candidate']
LOCK = ROOT/'production/sources.lock.json'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def prepare_tokenizer():
    """تجهيز قاموس LightRAG خارج وقت الاستعلام فقط، بسقف أربعة ميغابايت."""
    url='https://openaipublic.blob.core.windows.net/encodings/o200k_base.tiktoken'
    cache=DATA/'tiktoken'
    cache.mkdir(parents=True,exist_ok=True)
    path=cache/hashlib.sha1(url.encode()).hexdigest()
    if path.exists(): data=path.read_bytes()
    else:
        import urllib.request
        with urllib.request.urlopen(url,timeout=60) as response: data=response.read(4000001)
    if digest(data)!='446a9538cb6c348e3516120d7c08b09f57c36495e2acfffe59a5bf8b0cfb1a2d':
        raise ValueError('بصمة قاموس LightRAG مختلفة')
    if not path.exists():
        with path.open('xb') as f: f.write(data)
    print('o200k_base OK')


def sources(fetch=False):
    for name, spec in json.loads(LOCK.read_text()).items():
        if not re.fullmatch(r'[\w-]+\.(md|txt|json)',name) or not spec['url'].startswith(('https://raw.githubusercontent.com/','https://huggingface.co/')):
            raise ValueError(name)
        p = CACHE/name
        if p.is_symlink() or CACHE.is_symlink(): raise ValueError(name)
        if not p.exists():
            if not fetch: continue
            CACHE.mkdir(parents=True,exist_ok=True)
            import urllib.request
            with urllib.request.urlopen(spec['url'],timeout=25) as res:
                data=res.read(min(spec['size'],250000)+1)
            if digest(data)!=spec['sha256']: raise ValueError(name)
            with p.open('xb') as f: f.write(data)
        data=p.read_bytes()
        if digest(data)!=spec['sha256']: raise ValueError('بصمة غير مطابقة: '+name)
        yield name,spec,data.decode()


def records():
    seen=set()
    for path in [ROOT/'production/blender.jsonl', *sorted((ROOT/'rag/corpus').glob('*-staging.jsonl'))]:
        if path.resolve()!=path: continue
        for line in path.read_text().splitlines():
            row=json.loads(line)
            key=row['span_hash']
            if key in seen or not row['uri'].startswith('https://') or digest(row['quote'].encode())!=key: continue
            seen.add(key)
            yield {k:row[k] for k in ('quote','uri','locator','revision','domain','span_hash','source') if k in row}
    for name,spec,text in sources():
        if not name.endswith('.md'): continue  # لا تخلط مهام القياس بالمعرفة
        section=''
        code=False
        for i,line in enumerate(text.splitlines(),1):
            if line.startswith('```'): code=not code
            if code or line.startswith(('|','<','```','const ')): continue
            if line.startswith('#'): section=line.lstrip('# ')
            if len(line)<45 or line.startswith((' ','#','---','description:','import ','export ')): continue
            key=digest(line.encode())
            if key in seen: continue
            seen.add(key)
            yield dict(quote=line,uri=spec['url'],locator=f'{section} L{i}',revision=spec['sha256'],span_hash=key,domain='video-production',source=name)


def embed(texts):
    import urllib.request
    import numpy as np
    req=urllib.request.Request('http://127.0.0.1:11434/api/embed',data=json.dumps({'model':MODEL,'input':texts}).encode(),headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=90) as res:
        vectors=np.asarray(json.load(res)['embeddings'],dtype=np.float32)
    if vectors.shape!=(len(texts),1024) or not np.isfinite(vectors).all():raise ValueError('متجهات غير متوافقة')
    return vectors


def build():
    import numpy as np
    rows=sorted(records(),key=lambda r:len(r['quote']))
    vectors=[]
    for i in range(0,len(rows),24):
        vectors.append(embed([r['quote'] for r in rows[i:i+24]]))
        if i%240==0:print(i,MODEL,flush=True)
    with tempfile.NamedTemporaryFile(dir=DATA,delete=False) as f:
        np.savez(f,model=MODEL,keys=[r['span_hash'] for r in rows],vectors=np.vstack(vectors))
    os.replace(f.name,INDEX)
    print('indexed',len(rows))


CONCEPTS = {
    'motion animation animate': r'موشن|تحريك|حركة|انيميشن|animation|motion graphic|motion design',
    'lighting light shadows': r'اضاء|انار|ظلال|lighting|shadows',
    'lens camera framing': r'عدس|كاميرا|كادر|camera|lens',
    'transition easing timing': r'انتقال|توقيت|ايقاع|transition|easing',
    '3d geometry': r'ثلاثي|3d|three\.js',
    'interface screen ui': r'واجهة|واجهات|اعلان تطبيق|فيديو تطبيق|\bui\b|user interface',
    'audio volume gain': r'صوت|مكساج|موسيق|audio|loudness|music',
    'lighting camera product': r'اعلان عطر|تصوير منتج|product shot|product commercial',
    'mysql backups restore': r'نسخ.{0,15}احتياط|استعاد.{0,15}بيانات|mysql backup',
    'clearcoat specular roughness': r'ورنيش|خشون|clearcoat|roughness',
    'captions subtitles': r'ترجمة|ترجمه|captions|subtitles',
}


def normalize(text):
    return re.sub('[ً-ْـ]','',text.casefold()).translate(str.maketrans('أإآ','ااا'))


def concepts(query):
    return [words.split() for words,pattern in CONCEPTS.items() if re.search(pattern,normalize(query))]


def search(query):
    import numpy as np
    groups=concepts(query)
    vec=embed([query+' '+' '.join(g[0] for g in groups)])[0]
    current={r['span_hash']:r for r in records()}
    q=normalize(query)
    visual_ui=bool(re.search(r'واجهة|تطبيق|\bui\b|saas',q) and re.search(r'موشن|كاميرا|فيديو|video|motion|اعلان',q))
    blender=bool(re.search(r'بلندر|blender',q))
    with np.load(INDEX,allow_pickle=False) as data:
        if str(data['model'])!=MODEL:raise ValueError('أعد بناء الفهرس للنموذج المختار')
        scores=data['vectors'] @ vec
        keys=data['keys']
        ranked=[]
        terms=set(re.findall(r'[a-z0-9]{3,}',query.lower()))-set('how why can the with are for and what when that this video make create'.split())
        for i,key in enumerate(keys):
            if key not in current: continue
            row=current[key]
            if re.search(r'rfc[ -]?9110|rfc-editor\.org',row['uri']+' '+row['quote'],re.I):continue
            text=row['quote'].strip()
            if not 45<=len(text)<=1350 or text.startswith(('<','|','```','const ','//','import ','export ')) or text.count(' ')<6: continue
            words=set(re.findall('[a-z0-9]+',text.lower()))
            match=sum(bool(words.intersection(g)) for g in groups)
            overlap=len(words & terms)
            score=float(scores[i])
            if groups and not match: continue
            if not groups and score<.50: continue
            if score<.35: continue
            if blender and row['domain']=='video-production': continue
            if row.get('source')=='3d.md' and not re.search('3d|ثلاثي|three',q): continue
            if row.get('source') in ('SKILL.md','look.md') and not visual_ui and ('ui ' in text.lower() or 'software' in text.lower()): continue
            score_boost=0
            if visual_ui and row.get('source') in ('SKILL.md','look.md'): score_boost=.09
            elif re.search(r'اضاء|انار|lighting|shadow|كاميرا|camera|عدس|lens',q) and row['domain']=='blender-production': score_boost=.065
            if 'mysql' in words and 'backups' in words and 'restore' in words:score_boost+=.04
            rank=score+score_boost+.04*match+.012*min(4,overlap)+.012*bool(row.get('source'))
            ranked.append((rank,dict(row,similarity=round(score,4))))
    return [row for _,row in sorted(ranked,key=lambda x:-x[0])[:3]]


if __name__=='__main__':
    if sys.argv[1:]==['--tokenizer']: prepare_tokenizer()
    elif sys.argv[1:]==['--fetch']:
        print('verified',len(list(sources(True))))
    elif sys.argv[1:]==['--build']: build()
    else:
        for line in sys.stdin:
            print(json.dumps(search(line.strip()),ensure_ascii=False))
