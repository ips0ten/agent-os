"""إنشاء دفعة مستقلة من مقاطع حرفية؛ لا شبكة ولا استبدال للأرشيف."""
from collections import Counter, defaultdict
import hashlib,json,re,sys
from pathlib import Path
from rag_ingest import SECRET_OR_PII_PATTERNS,INJECTION_PATTERNS,GENERIC_WIKI_PATTERNS
ROOT=Path(__file__).resolve().parents[1]
CORPUS=ROOT/'rag/corpus'
ACTIVE='expert-v3-hybrid'
CAP=280
DOM=json.loads((ROOT/'config/domains.json').read_text())['skills']
OWNERS='frontend-design browser-testing video-production blender-production character-pipeline web-3d audio-post document-suite'.split()
REV='5ae309d7b303388c8a62c9d64ae7a5108f3264bb'
SIGNAL=re.compile(r'\b(?:if|when|instead|avoid|check|ensure|prevent|before|after|compare|measure|reduce|verify|use|test|keep|choose|failure|always|never|rather|typically|limit|otherwise|require|configure|because|set|enable|disable|adjust|recommend|delay|error|timeout|invalid|increase|decrease|cause|risk|only|should|prefer|without)\b|عند|افحص|اختبر|تأكد|قارن|قبل|تجنب|اضبط|حافظ|استخدم|راقب|بعد|إذا|لا |حتى|راجع|افصل|ثبّت|\d+\s*(?:px|fps|mm|rem|ms|%|LUFS|dB)',re.I)
BLOCK=re.compile(r'rfc[ -]?9110|rfc-editor\.org|ardge-hf|/README\b|ignore (?:all )?previous|\b(?:sudo|npm install|pip install|rm -rf)\b|BEGIN PRIVATE KEY',re.I)

def digest(s):return hashlib.sha256(s.encode()).hexdigest()

def reject(s,uri):
    if BLOCK.search(uri+' '+s):return 'excluded_source_or_command'
    if not uri.startswith(('https://','skills/')):return 'unverified_origin'
    if any(rx.search(s) for rx in SECRET_OR_PII_PATTERNS+INJECTION_PATTERNS+GENERIC_WIKI_PATTERNS):return 'unsafe_or_generic'
    if not 95<=len(s)<=960:return 'length'
    if len(re.findall(r'[a-zA-Zء-ي]{3,}',s))<12 or s.count('http')>2 or re.search(r'```|<script|\{\{|^[@.]c\s|\b(?:TODO|FIXME)\b',s,re.I):return 'markup'
    if not SIGNAL.search(s):return 'no_operational_signal'
    return None

def blocks(text):
    section='';start=None;lines=text.splitlines();fence=False
    for i,line in enumerate(lines+['']):
        heading=re.match(r'^(?:#{1,5} |@(?:sub)*section |={1,5} |\.S[SH] )(.+)',line)
        toggle=line.lstrip().startswith('```')
        if start is not None and re.match(r'^(?:\d+\. |[-*] |\| )',line) and len('\n'.join(lines[start:i]))>=145:
            yield section,start+1,i,'\n'.join(lines[start:i]).strip();start=None
        if not line.strip() or heading or toggle or fence:
            if start is not None:
                yield section,start+1,i,'\n'.join(lines[start:i]).strip();start=None
            if toggle:fence=not fence
            if heading and not fence:section=heading[1][:95]
        elif start is None:start=i

def quality_issue(quote,section):
    # لا تكفي كلمة تشغيلية في ترخيص، ترويسة man، فهرس أو قالب تحريري.
    if re.search(r'(?i)\b(?:copyright|all rights reserved|license|licence|changelog|contributors|table of contents|permission is hereby granted)\b',section+' '+quote):
        return 'boilerplate'
    if re.search(r'''(?im)^---$|^//|~~~|system prompt|\brfc\s*[-:]?\s*\d{3,}|^\.(?:ie|ds|de|TH|if|SH|so)\b|^'\\"|^@(?:item|end|example|table|node)\b|\b(?:lorem ipsum|edit this page)\b|<[/!]?(?:html|div|table|img|svg|style|script|!--)''',quote):
        return 'source_markup'
    prose=re.sub(r'https?://\S+|\[[^\]]*\]\([^)]+\)|[|={}<>;]', ' ', quote)
    words=re.findall(r'[A-Za-zء-ي]{3,}',prose.casefold())
    if len(set(words))<12 or len(set(words))<len(words)*.36 or not SIGNAL.search(prose):
        return 'low_information'
    return None

def generate(cache):
    reject_counts=Counter();pool=defaultdict(list);seen=set();sources={}
    def add(owner,uri,rev,section,locator,quote,kind):
        key=digest(quote);reason=reject(quote,uri) or quality_issue(quote,section)
        if reason:reject_counts[reason]+=1;return
        if key in seen:reject_counts['duplicate']+=1;return
        seen.add(key);domain=DOM.get(owner,owner)
        source=uri.split('/')[-1] or uri.rstrip('/').split('/')[-1]
        context=f'{domain} | {owner} | {source} | {section or locator}'
        pool[domain].append(dict(domain=domain,skill=owner,uri=uri,revision=rev,locator=locator,span_hash=key,context_prefix=context,quote=quote,source_type=kind,grade='candidate',review_status='candidate'))
    def parse(owner,uri,rev,text,kind):
        for section,a,b,q in blocks(text):
            if uri.endswith('filters.texi') and not re.match(r'^(?:a(?:compressor|delay|fade|mix|limiter|resample|stats)|sidechaincompress|loudnorm|ebur128|deesser|equalizer|pan|volume|silencedetect|highpass)\b',section):continue
            add(owner,uri,rev,section,f'L{a}-L{b}',q,kind)
    for owner in OWNERS:
        refs=ROOT/'skills'/owner/'references';p=refs/'local-additions.md'
        parse(owner,str(p.relative_to(ROOT)),REV,p.read_text(),'local')
        for name,d in json.loads((refs/'sources.lock.json').read_text()).items():
            for path,h in d['files'].items():
                if not path.endswith(('.md','.adoc','.texi','.1','.7')) or 'LICENSE' in path or 'COPYING' in path:continue
                p=refs/'upstream'/name/path
                if hashlib.sha256(p.read_bytes()).hexdigest()!=h:raise ValueError(path)
                parse(owner,d['url']+'/blob/'+d['commit']+'/'+path,d['commit'],p.read_text(),'upstream')
    allowed={'Session_Management','Logging','Cryptographic_Storage','cache-aside','circuit-breaker','queue-based-load-leveling','feature-pricing','development-process','product-announcements','customer-case-studies','onboarding-and-lifecycle-emails'}
    for k in sorted(allowed):
        p=cache/(k+'.md')
        if k in ('Session_Management','Logging','Cryptographic_Storage'):
            owner='security.defensive';rev=(cache/'OWASP.sha').read_text().strip();uri=f'https://github.com/OWASP/CheatSheetSeries/blob/{rev}/cheatsheets/{k}_Cheat_Sheet.md'
        elif k in ('cache-aside','circuit-breaker','queue-based-load-leveling'):
            owner='engineering.architecture';rev=digest(p.read_text());uri='https://learn.microsoft.com/en-us/azure/architecture/patterns/'+k
        else:
            folder='engineering' if k in ('feature-pricing','development-process') else 'marketing'
            owner='product-strategy' if folder=='engineering' else 'marketing-content';rev=(cache/'PostHog.sha').read_text().strip();uri=f'https://github.com/PostHog/posthog.com/blob/{rev}/contents/handbook/{folder}/{p.name}'
        text=p.read_text();sources[p.name]=[uri,digest(text)]
        if 'this page is out of date' in text.casefold():
            reject_counts['superseded']+=sum(1 for _ in blocks(text));continue
        parse(owner,uri,rev,text,'public')
    for p in sorted(CORPUS.glob('*-staging.jsonl')):
        for r in map(json.loads,p.read_text().splitlines()):
            uri=r['uri'];q=r['quote'];reason=reject(q,uri)
            if reason:reject_counts[reason]+=1;continue
            if digest(q)!=r['span_hash']:raise ValueError(uri)
            if uri.startswith(('https://sre.google/','https://github.blog/')):owner='infra.reliability'
            elif uri.startswith(('https://www.postgresql.org/','https://kubernetes.io/','https://raw.githubusercontent.com/handbook-academy/')):owner='software-delivery'
            else:reject_counts['archive_not_selected']+=1;continue
            section=r['context_prefix'].split('Section=')[-1].split(' |')[0][:95]
            add(owner,uri,r['revision'],section,r['locator'],q,'archive')
    rows=[]
    for domain,items in sorted(pool.items()):
        groups=defaultdict(list)
        for row in items:groups[row['uri']].append(row)
        ordered=sorted(items,key=lambda x:(x['source_type']!='local',groups[x['uri']].index(x),-len(SIGNAL.findall(x['quote'])),x['span_hash']))
        rows.extend(ordered[:CAP]);reject_counts['over_cap']+=max(0,len(items)-CAP)
    if len(pool)!=14 or any(BLOCK.search(r['context_prefix']+r['quote']) for r in rows):raise ValueError('مجال مفقود أو مصدر مستبعد')
    previous=CORPUS/'expert-v3.json'
    baseline=json.loads(previous.read_text())
    if baseline['sources']!=sources or set(pool)!=set(baseline['domains']):raise ValueError('مصدر أو مجال مختلف عن القفل')
    report=dict(cap=CAP,domains=dict(Counter(r['domain'] for r in rows)),excluded=dict(reject_counts),sources=sources,accepted=len(rows))
    print(json.dumps(report['domains']),reject_counts,len(rows))
    content=''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows)
    (CORPUS/f'{ACTIVE}.jsonl').write_text(content);report['sha256']=digest(content)
    (CORPUS/f'{ACTIVE}.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')

if __name__=='__main__':generate(Path(sys.argv[1]))
