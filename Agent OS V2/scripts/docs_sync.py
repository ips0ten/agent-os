"""توليد لقطات المستودع من فهرس فعلي؛ --check للقراءة فقط داخل شجرة Git."""
from contextlib import closing
import json
from pathlib import Path
import re
import runpy
import sqlite3
import sys
import zipfile

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT.parent
sys.path.insert(0,str(ROOT/'scripts'))
import browser_pack
import local_tools
import skill_knowledge as knowledge


def load(path):
    return json.loads((ROOT/path).read_text())


def block(text,key,body):
    start,end=f'<!-- {key}:start -->',f'<!-- {key}:end -->'
    if text.count(start)!=1 or text.count(end)!=1 or text.index(start)>text.index(end):
        raise ValueError('حدود القسم '+key)
    return text.split(start)[0]+start+'\n'+body+'\n'+end+text.split(end)[1]


def inventory():
    routes=load('config/routes.json')
    domains=load('config/domains.json')['skills']
    forks=load('config/decision-forks.json')
    index=(ROOT/'INDEX.md').read_text()
    books={'playbooks/'+p.name for p in (ROOT/'playbooks').glob('*.md')}
    tools=set(local_tools.TOOLS)
    linked={'tools':set(),'playbooks':set()}
    skills=[]
    for output,name in routes.items():
        for key,items in forks[name].get('links',{}).items():linked[key].update(items)
        url=f'../Agent%20OS%20V2/skills/{name}/'
        row=re.search(r'^\| `'+re.escape(output)+r'` \| \['+re.escape(name)+r'\]\(skills/'+re.escape(name)+r'/SKILL.md\) (.+?) \|$',index,re.M)
        if not row:raise ValueError('INDEX: '+name)
        skills.append(dict(name=name,output=output,domain=domains[name].split('.')[0],description=row[1],url=url+'SKILL.md',lock=url+'references/sources.lock.json'))
    by_owner = {skill['name']: skill for skill in skills}
    for owner, _, relative, _ in knowledge.sources(ROOT, by_owner, include_playbooks=False):
        skill = by_owner[owner]
        skill['files'] = skill.get('files', 0) + 1
        with (ROOT / relative).open(encoding='utf-8') as stream:
            skill['lines'] = skill.get('lines', 0) + sum(1 for _ in stream)
    for key,values in [('tools',tools),('playbooks',books)]:
        if values!=linked[key]:raise ValueError('decision-forks: '+str(values^linked[key]))
    for name in tools:
        if f'`{name}`' not in index:raise ValueError('INDEX: '+name)
    for book in books:
        if '('+book+')' not in index:raise ValueError('INDEX: '+book)
    registered=Path.home()/'.config/agent-os/local-tools.json'
    available=local_tools.discover(registered)
    if registered.exists():
        missing=set(json.loads(registered.read_text())['tools'])-available.keys()
        if missing:raise ValueError('local-tools.json: '+str(missing))
    with closing(sqlite3.connect(knowledge.cache_file(ROOT))) as db,db:
        db.execute('BEGIN IMMEDIATE')
        knowledge.refresh(db,ROOT,routes.values(),'')
        keys={r[0] for r in db.execute('SELECT DISTINCT key FROM sections')}
        missing=(set(routes.values())|books)-keys
        if missing:raise ValueError('FTS5: '+str(missing))
        for tool in tools:
            if not db.execute("SELECT 1 FROM sections WHERE sections MATCH ? AND key='playbooks/creative-tools.md'",(tool,)).fetchone():
                raise ValueError('FTS5 tool: '+tool)
        sections=db.execute('SELECT count(*) FROM sections').fetchone()[0]
        files,upstream=db.execute("SELECT count(*),sum(key LIKE '%/references/upstream/%') FROM files").fetchone()
    hosts=load('adapters/hosts.json')
    if set(hosts)!={'pi','omp','t3-code','antigravity'}:raise ValueError('hosts')
    contract=dict(server='agent-os-v2',entry='agent_os_context',receipt='agent_os_telemetry',routes='config/routes.json',playbooks='playbooks/*.md',tools='local-tools.json',rules='AGENTS.md')
    for host,entry in hosts.items():
        if entry!=contract:raise ValueError('host: '+host)
    from agent_os_mcp import agent_os_context,TOOLS
    ctx=agent_os_context()
    if ctx['routes']!=routes or not books<=set(ctx['documents']) or set(ctx['local_tools'])!=set(available) or 'agent_os_telemetry' not in TOOLS or 'query_expert_graph' in TOOLS:
        raise ValueError('MCP coverage')
    stats=dict(skills=len(routes),upstream=upstream,sections=sections,files=files)
    return sorted(skills,key=lambda x:(x['domain'],x['name'])),stats,books,tools


def sync(check=True,standalone=False):
    skills,stats,books,tools=inventory()
    out=ROOT/'browser-pack'
    if not check:browser_pack.export(out)
    files=browser_pack.build()
    with zipfile.ZipFile(out/'Agent-OS-V2-Browser.zip') as archive:
        if sorted(files)!=sorted(archive.namelist()):raise ValueError('ZIP')
        for name,data in files.items():
            if (out/name).read_bytes()!=data or archive.read(name)!=data:raise ValueError('browser-pack: '+name)
    guide=files['Playbooks.txt'].decode()
    for key in books|tools:
        if key not in guide:raise ValueError('Playbooks.txt: '+key)
    for skill in skills:
        if ('=== '+skill['name']+' | ').encode() not in files['Agent-OS-V2.txt']:raise ValueError(skill['name'])
    if standalone:
        print('حزمة مستقلة: تحققت الروابط وحزمة المتصفح؛ موقع المستودع خارج الحزمة.')
        return
    metrics='| المهارات | الملفات الأصلية | الملفات المفهرسة | المقاطع | مسارات العمل |\n|---:|---:|---:|---:|---:|\n'+f"| {len(skills)} | {stats['upstream']:,} | {stats['files']:,} | {stats['sections']:,} | {len(books)} |"
    catalog=[]
    previous=None
    for skill in skills:
        if previous!=skill['domain']:
            previous=skill['domain']
            catalog.extend(['',f'## {previous}','','| المهارة | المخرج | متى تستخدمها | المصادر |','|---|---|---|---|'])
        catalog.append('| [{name}]({url}) | `{output}` | {description} | [البصمات]({lock}) |'.format(**skill))
    pages=[]
    outputs={}
    for path in [BASE/'README.md',*sorted((BASE/'docs').glob('0[1-7]-*.md'))]:
        text=path.read_text()
        if path.name=='README.md' or path.name.startswith('01-'):text=block(text,'metrics',metrics)
        if path.name.startswith('03-'):text=block(text,'catalog','\n'.join(catalog))
        outputs[path]=text
        if path.parent.name=='docs':
            title,body=text.split('\n',1)
            pages.append(dict(slug=path.stem,title=title.removeprefix('# '),body=body))
    if len(pages)!=7:raise ValueError('الفصول السبعة')
    site=BASE/'docs'
    if not (site/'.nojekyll').is_file():raise ValueError('docs/.nojekyll')
    for asset in ('site.css','app.js','orbit.js','assets/ten.jpg','assets/ten-mark.svg','assets/share.png'):
        if not (site/asset).is_file():raise ValueError(asset)
    if 'https://ips0ten.github.io/agent-os/' not in outputs[BASE/'README.md'] or 'docs/index.html' not in outputs[BASE/'README.md']:
        raise ValueError('README.md: روابط الموقع المحلي والمنشور')
    if sorted(p['slug'][:2] for p in pages)!=[f'{i:02}' for i in range(1,8)]:
        raise ValueError('ترقيم فصول docs')
    stats.update(load('../docs/telemetry.json'))
    historical = load('benchmarks/lightrag/batch1-compare-results.json')
    stats['old'] = historical['lightrag_qwen3_0_6b']['fast_hybrid']['metrics']['fast_p95_ms']
    stats['baseline'] = historical['sqlite_fts5_baseline']['metrics']['fast_p95_ms']
    stats['sample'] = historical['holdout_questions']
    render=runpy.run_path(str(site/'build.py'))['render']
    outputs.update({site/name:body for name,body in render(skills,stats,pages).items()})
    stale=[]
    for path,text in outputs.items():
        if not path.exists() or path.read_bytes()!=text.encode():
            if check:stale.append(str(path.relative_to(BASE)))
            else:path.write_text(text)
    if stale:raise ValueError('شغّل scripts/sync_docs.py: '+', '.join(stale))
    print('FTS5 / docs / browser / host contracts:',stats['skills'],stats['files'],stats['sections'],stats['upstream'],len(books),len(tools))


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--watch',action='store_true')
    args=parser.parse_args()
    if args.watch and args.check:parser.error('--watch / --check')
    sync(args.check)
    if args.watch:
        import time
        def stamp():
            files=[BASE/'README.md',ROOT/'INDEX.md']
            for folder in (ROOT/'skills',ROOT/'config',ROOT/'playbooks',BASE/'docs'):
                files.extend(p for p in folder.rglob('*') if p.is_file() and not p.is_symlink())
            return {str(p):p.stat().st_mtime_ns for p in files}
        last=stamp()
        while True:
            time.sleep(2)
            try:
                current=stamp()
                if current!=last:
                    time.sleep(.25)
                    if stamp()!=current:continue
                    sync(False)
                    last=stamp()
            except (ValueError,KeyError,OSError,sqlite3.Error) as exc:
                print('تعذّر التحديث:',exc,file=sys.stderr)
