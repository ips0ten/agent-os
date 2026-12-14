"""توليد دليل ثابت من مدخلات sync_docs دون الكتابة في المستودع."""
import json
import re
from hashlib import sha256
from html import escape as esc
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = 'https://ips0ten.github.io/agent-os/'
GROUPS = {
    'engineering infra': ('هندسة وبرمجة', 'Engineering'),
    'creative graphics': ('إنتاج إبداعي و3D', 'Creative & 3D'),
    'design': ('تصميم وتجربة', 'Design & UX'),
    'growth': ('نمو وتسويق', 'Growth & marketing'),
    'security governance': ('أمان وحوكمة', 'Security & governance'),
    'ai': ('هندسة البرومبتات', 'Prompt engineering'),
    'research data': ('بحث وبيانات', 'Research & data'),
    'business finance': ('أعمال ومالية', 'Business & finance'),
    'education content skills': ('تعليم ومحتوى ومهارات', 'Education, content & skills'),
}


def pair(ar, en):
    return f'<span lang="ar">{esc(ar)}</span><span lang="en">{esc(en)}</span>'


def href(url, docs=False):
    url = url.strip()
    if re.search(r'[\x00-\x1f\\]', url) or url.startswith('/'):
        return '#'
    if re.match(r'^https?://', url, re.I) or url.startswith('#'):
        return esc(url)
    if ':' in url.split('/')[0]:
        return '#'
    if docs:
        chapter = re.fullmatch(r'(?:\./)?(0[1-7])-[\w-]+\.md(#[^ ]*)?', url)
        if chapter:
            return chapter[1] + '.html' + esc(chapter[2] or '')
    if url.startswith('../'):
        view = 'tree' if url.endswith('/') else 'blob'
        url = f'https://github.com/ips0ten/agent-os/{view}/main/{url[3:]}'
    return esc(url)


def inline(text):
    parts = re.split(r'(`[^`]+`|\*\*.+?\*\*|\[[^\]]+\]\([^)]+\))', text)
    for i, part in enumerate(parts):
        if i % 2 == 0:
            parts[i] = esc(part)
        elif part.startswith('`'):
            parts[i] = f'<code>{esc(part[1:-1])}</code>'
        elif part.startswith('*'):
            parts[i] = f'<strong>{inline(part[2:-2])}</strong>'
        else:
            label, url = part[1:-1].split('](', 1)
            parts[i] = f'<a href="{href(url, True)}">{esc(label.strip("`"))}</a>'
    return ''.join(parts)


def markdown(body, title, lang, filename, search):
    """تحويل عناصر أدلة المشروع فقط؛ لا نمرّر HTML خاماً."""
    lines = re.sub(r'<!--.*?-->', '', body, flags=re.S).splitlines()[::-1]
    html, used = [], set()
    record = [lang, filename, title, '']
    search.append(record)
    while lines:
        line = lines.pop().strip()
        if not line or line.startswith('# '):
            continue
        if line.startswith('```'):
            code = []
            while lines:
                row = lines.pop()
                if row.strip().startswith('```'):
                    break
                code.append(row)
            text = '\n'.join(code)
            html.append(f'<pre dir="ltr"><code>{esc(text)}</code></pre>')
            record[3] += ' ' + text
            continue
        if line.startswith('##'):
            label = line.lstrip('# ').strip('`')
            anchor = re.sub(r'[^\w -]', '', label.lower()).replace(' ', '-') or 'section'
            anchor = lang + '-' + anchor
            while anchor in used:
                anchor += '-1'
            used.add(anchor)
            level = min(4, len(line) - len(line.lstrip('#')))
            record = [lang, filename + '#' + anchor, title + ' / ' + label, '']
            search.append(record)
            html.append(f'<h{level} id="{anchor}">{inline(label)}</h{level}>')
        elif line.startswith('|'):
            html.append('<div class="scroll"><table>')
            tag = 'th'
            while True:
                if not re.fullmatch(r'[ |:-]+', line):
                    record[3] += ' ' + line
                    cells = ''.join(f'<{tag}>{inline(c.strip())}</{tag}>' for c in line.strip('|').split('|'))
                    html.append(f'<tr>{cells}</tr>')
                    tag = 'td'
                if not lines or not lines[-1].strip().startswith('|'):
                    break
                line = lines.pop().strip()
            html.append('</table></div>')
        elif re.match(r'(?:[-*]|\d+\.) ', line):
            tag, prefix = ('ol', r'\d+\. ') if line[0].isdigit() else ('ul', r'[-*] ')
            html.append(f'<{tag}>')
            while True:
                record[3] += ' ' + line
                html.append('<li>' + inline(re.sub('^' + prefix, '', line)) + '</li>')
                if not lines or not re.match(prefix, lines[-1].strip()):
                    break
                line = lines.pop().strip()
            html.append(f'</{tag}>')
        else:
            record[3] += ' ' + line
            tag = 'blockquote' if line.startswith('> ') else 'p'
            html.append(f'<{tag}>{inline(line.removeprefix("> "))}</{tag}>')
    return '\n'.join(html)


def diagram():
    layers = [
        ('Routing', '03', 'يحدّد المخرج المطلوب المهارة المسؤولة قبل اختيار الأدوات.', 'The deliverable selects an owner before any tool runs.'),
        ('FTS5 Knowledge', '02', 'يرتّب BM25 المقاطع النصية ويعيد موضع الشاهد في الملف الأصلي.', 'BM25 ranks passages and returns the exact source location.'),
        ('Lossless Memory', '04', 'تحفظ لقطة ما قبل الضغط سياق الجلسة المصرّح بأرشفته.', 'A snapshot preserves authorized session context before compaction.'),
        ('Inline MCP Telemetry', '05', 'تظهر المهارة والملف وزمن القراءة داخل المحادثة.', 'See the skill, source and read time in the conversation.'),
        ('Verification & Creative Suite', '06', 'اختبر عيّنة صغيرة قبل الرندر الكامل، ثم افحص ملف التسليم.', 'Render a small sample first, then verify the exported file.')]
    nodes, details = [], []
    for i, (name, page, ar, en) in enumerate(layers):
        nodes.append(f'<button aria-pressed="{str(i == 0).lower()}" aria-controls="layer{i}"><small>0{i+1}</small>{esc(name)}</button>')
        details.append(f'''<div id="layer{i}" {"hidden" if i else ""}><p>{pair(ar,en)}</p>
            <a href="{page}.html">{pair('افتح الفصل', 'Read chapter')} {page}</a></div>''')
    return f'''<section id="architecture"><small>02 / PIPELINE</small><h2>{pair('كيف يمرّ طلبك عبر النظام؟','Inside the request pipeline')}</h2>
    <div class="layers" dir="ltr">{''.join(nodes)}</div><div class="details glass">{''.join(details)}</div></section>'''


def receipt():
    scenarios = [
        ('هندسة البرمجيات','Software engineering','software-delivery','ESM compatibility','change-record.md','node test.mjs','1.31'),
        ('إنتاج ثلاثي الأبعاد','3D / Blender','blender-production','camera framing','shot.md','Blender → FFmpeg','1.54'),
        ('هندسة البرومبتات','Prompt engineering','prompt-engineering','evaluation cases','eval-design.md','grade.py','1.28'),
        ('تدقيق أمني','Security review','defensive-review','trust boundaries','review-ledger.md','gitleaks','1.68')]
    controls = ''.join(f'''<button data-owner="{owner}" data-query="{query}" data-ref="{ref}" data-run="{run}" data-ms="{ms}" aria-pressed="{str(i==0).lower()}"><small>0{i+1}</small>{pair(ar,en)}</button>'''
                       for i,(ar,en,owner,query,ref,run,ms) in enumerate(scenarios))
    return f'''<section id="receipt"><small>01 / LIVE CONSOLE</small>
    <h2>{pair('شاهد كيف يعمل الوكيل','Watch the agent work')}</h2>
    <div class="console glass"><div class="scenarios">{controls}</div><div class="terminal">
    <div class="bar"><b dir="ltr">&gt;_ Agent OS</b>{pair('محاكاة تفاعلية', 'Interactive demo')}
    <button id="replay" aria-controls="proof">↻ {pair('إعادة', 'Replay')}</button></div>
    <ol dir="ltr">{''.join(f'<li><b>{key}</b><span></span></li>' for key in ['Route','FTS5','Read','Run'])}</ol>
    <div id="proof" role="status" dir="ltr"></div></div></div></section>'''


def showcase(stats):
    return f'''<section><small>03 / CAPABILITIES</small><h2>{pair('من الذاكرة إلى الاستوديو','From memory to studio')}</h2>
    <div class="bento">
    <a class="glass" href="04.html"><h3>{pair('ذاكرة بلا فقدان','Zero-loss tiered memory')}</h3>
    <p>{pair('ثبّت القرارات، وابحث في الأرشيف، واستعد اللقطة قبل ضغط المحادثة.', 'Pin decisions, search the archive and restore a pre-compaction snapshot.')}</p>
    <div class="stack" dir="ltr"><code>Pinned Core</code><code>FTS5 Archive</code><code>Pre-compaction snapshot</code></div></a>
    <a class="glass" href="05.html"><h3>{pair('أثر واضح داخل المحادثة','Inline MCP telemetry')}</h3>
    <div class="trace" dir="ltr"><s>Agent OS read ×4</s><code>frontend-design / animate.md</code><code>✓ Agent OS Receipt</code></div></a>
    <a class="glass studio" href="06.html"><h3>{pair('الاستوديو الإبداعي المحلي','Local creative suite')}</h3>
    <p>{pair('مسار إنتاج مقترح','Example production path')}</p><code>Blender 5.3 · Cycles/OptiX<br>DaVinci Resolve · Unreal Engine 5</code></a>
    <a class="glass" href="adr/001-retire-rag-adopt-fts5.md"><h3>ADR 001 · LightRAG → FTS5</h3>
    <p>{pair('اختبار تاريخي منفصل، عدد الأسئلة:', 'Separate historical comparison, questions:')} {stats['sample']}</p>
    <div class="compare" dir="ltr"><code>LightRAG</code><meter value="{stats['old']}" max="{stats['old']}"></meter>{stats['old']} ms P95
    <code>FTS5</code><meter value="{stats['baseline']}" max="{stats['old']}"></meter>{stats['baseline']} ms P95</div>
    <p>{pair('الذاكرة: نموذج محمّل ← فهرس نصي بلا أوزان. لا يتوفّر قياس مقارن للذاكرة.', 'Memory: loaded model → text index without weights. No paired RAM measurement.')}</p></a>
    </div></section>'''


def landing(stats, skills):
    metrics = [('skills', 'مهارة', 'Skills', ''), ('sections', 'مقطع مفهرس', 'Indexed passages', ''),
               ('upstream', 'ملف أصلي', 'Source files', ''), ('p95', 'زمن البحث P95', 'Lookup P95', 'ms'),
               ('ram', 'ذاكرة الخادم', 'Server RAM', 'MB'), ('ollama', 'طلبات Ollama', 'Ollama calls', '')]
    data = ''.join(f'<div><dt>{pair(ar, en)}</dt><dd dir="ltr"><span data-value="{stats[key]}">{stats[key]:,}</span><small>{unit}</small></dd></div>'
                   for key, ar, en, unit in metrics)
    return f'''<main id="main" class="home"><section class="hero"><div class="intro">
    <small class="badge" dir="ltr">{stats['skills']} Skills · SQLite FTS5 · {stats['p95']}ms P95 · Zero Ollama</small>
    <h1>{pair('وكيلك يعمل.', 'Your agent works.')}<em>{pair('والدليل أمامك.', 'See the proof.')}</em></h1>
    <p>{pair('يختار Agent OS المهارة المناسبة، ويبحث في مراجعها محليًا، ويعرض ما قرأه وما اختبره في إيصال داخل محادثتك.', 'Agent OS routes each task to a skill, searches local sources and shows what your agent read and tested in a single chat receipt.')}</p>
    <div class="actions"><a class="primary" href="#receipt">{pair('جرّب المحاكي', 'Try the console')} <b>→</b></a><a href="01.html">{pair('اقرأ الدليل', 'Read the guide')}</a></div>
    </div><div class="orbit" dir="ltr"><canvas aria-hidden="true"></canvas><img src="assets/ten-mark.svg" alt=""><small>FIG 01 &nbsp; / &nbsp; TELEMETRY CORE</small>
    <button id="pause" aria-label="إيقاف الحركة / Pause motion" aria-pressed="false">Ⅱ</button></div></section>
    <dl class="glass">{data}</dl><p class="note">{pair('زمن البحث والذاكرة من مواصفات العرض، لا من جهازك.', 'Latency and RAM are supplied reference values, not a live measurement.')} <bdi>{esc(stats['source'])}</bdi></p>
    {receipt()}{diagram()}{showcase(stats)}<section id="catalog"><small>04 / SKILL MATRIX</small><h2>{pair('كتالوج المهارات', 'Skills catalog')}</h2>{catalog(skills)}</section></main>'''


def catalog(skills, search=None):
    descriptions = json.loads((HERE / 'skills.en.json').read_text(encoding='utf8'))
    labels = {'': ('كل المجالات', 'All domains'), **GROUPS}
    options = ''.join(f'<option value="{key}" data-ar="{ar}" data-en="{esc(en)}">{ar}</option>'
                      for key, (ar, en) in labels.items())
    rows = []
    for s in skills:
        name, output, domain, desc = (s[key] for key in ('name', 'output', 'domain', 'description'))
        domain = next(group for group in GROUPS if domain in group.split())
        anchor = 'skill-' + name
        english = descriptions.get(name, 'Deliverable: ' + output.replace('-', ' '))
        if search is not None:
            search.append(['', '03.html#' + anchor, name, ' '.join((output, domain, desc, english))])
        rows.append(f'''<section class="glass" id="{esc(anchor)}" data-domain="{esc(domain)}">
        <h2 dir="ltr"><a href="{href(s['url'])}">{esc(name)}</a></h2><code>{esc(output)}</code>
        <p>{pair(desc, english)}</p>
        <div class="meta"><span><bdi>{s['files']:,}</bdi> {pair('ملف','files')}</span><span><bdi>{s['lines']:,}</bdi> {pair('سطر','lines')}</span>
        <a href="{href(s['lock'])}">{pair('المصادر', 'Sources')} ↗</a></div></section>''')
    shortcut = '<kbd>⌘ K</kbd>'
    return f'''<div class="filters"><label>{pair('بحث في المهارات', 'Find a skill')} {shortcut}<input type="search" id="filter" dir="auto"></label>
    <label>{pair('المجال', 'Domain')}<select id="domain">{options}</select></label>
    <button id="clear">{pair('مسح', 'Reset')}</button></div><output id="count">{len(skills)} / {len(skills)}</output>
    <p id="empty" hidden>{pair('لا نتائج. امسح الفلاتر أو عدّل بحثك.', 'No results. Reset filters or change your search.')}</p>
    <div class="catalog">{''.join(rows)}</div>'''


def asset(name):
    digest = sha256((HERE / name).read_bytes()).hexdigest()[:12]
    return f'{name}?v={digest}'


def shell(title, content, path=''):
    scene = '' if path else f'<script defer src="{asset("orbit.js")}"></script>'
    return f'''<!doctype html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)} · Agent OS V2</title>
<meta property="og:title" content="Agent OS V2 · {esc(title)}"><meta property="og:image" content="{BASE}assets/share.png">
<meta name="twitter:card" content="summary_large_image"><link rel="canonical" href="{BASE}{path}">
<link rel="icon" href="assets/ten.jpg"><link rel="stylesheet" href="{asset('site.css')}">
<script defer src="search.js"></script><script defer src="{asset('app.js')}"></script>{scene}</head>
<body><a class="skip" href="#main">{pair('انتقل للمحتوى', 'Skip to content')}</a>
<header><div><a class="brand" href="index.html" dir="ltr"><img src="assets/ten.jpg" alt="Ten">Agent OS <small>V2</small></a>
<nav><a href="{'index.html' if path else ''}#receipt">{pair('المحاكي','Console')}</a><a href="{'index.html' if path else ''}#architecture">{pair('المعمارية','Architecture')}</a><a href="{'03.html' if path else '#catalog'}">{pair('المهارات','Skills')}</a><a href="01.html">{pair('التوثيق','Docs')}</a></nav>
<button id="find" aria-label="بحث / Search"><svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="10" cy="10" r="7"/><path d="M15 15L22 22"/></svg>{pair('بحث','Search')} <kbd>/</kbd></button>
<button id="language">EN</button><button id="theme" aria-label="المظهر / Theme"><svg viewBox="0 0 24 24" aria-hidden="true"><g class="sun"><circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5"/></g><path class="moon" d="M20 15A9 9 0 0 1 9 4a9 9 0 1 0 11 11Z"/></svg></button></div><div id="progress"></div></header>
{content}
<footer><a href="index.html" dir="ltr"><img src="assets/ten.jpg" alt="">Built by Ten · ips0ten</a><a href="07.html">{pair('التشغيل والصيانة', 'Operations')}</a></footer>
<dialog><div><label for="query">{pair('بحث في الدليل والمهارات','Search docs and skills')}</label><button id="close" aria-label="إغلاق / Close">×</button></div>
<input id="query" type="search" dir="auto" autofocus><nav id="results" aria-live="polite"></nav></dialog></body></html>\n'''


def render(skills, stats, pages):
    english = re.split(r'^# ', (HERE / 'guide.en.md').read_text(encoding='utf8'), flags=re.M)[1:]
    chapters = {}
    for page in pages:
        num = page['slug'][:2]
        title, body = english[int(num) - 1].split('\n', 1)
        ar = re.sub(r'^0[1-7]\s*·\s*', '', page['title'])
        arabic = re.sub(r'<!-- catalog:start -->.*?<!-- catalog:end -->', '', page['body'], flags=re.S)
        chapters[num] = (ar, arabic, title, body)

    def links(active=''):
        result = []
        for num, (ar, _, en, _) in chapters.items():
            current = ' aria-current="page"' if active == num else ''
            result.append(f'<a href="{num}.html"{current}><small>{num}</small>{pair(ar, en)}</a>')
        return '\n'.join(result)

    def sidebar(active='', sections=''):
        current = ' aria-current="page"' if not active else ''
        return f'''<aside><nav><a href="index.html"{current}><small>00</small>{pair('الرئيسية', 'Overview')}</a>
        {links(active)}</nav><nav class="toc">{sections}</nav></aside>'''

    files = {'index.html': shell('دليل النظام / System guide', landing(stats, skills))}
    search = []
    for num, (ar, arabic, en, body) in chapters.items():
        name = num + '.html'
        start = len(search)
        article = f'<small dir="ltr">AGENT OS / {num}</small><h1>{pair(ar, en)}</h1>'
        if num == '03':
            article += catalog(skills, search)
        for lang, title, text in [('ar', ar, arabic), ('en', en, body)]:
            article += f'<div lang="{lang}">{markdown(text, title, lang, name, search)}</div>'
        if num == '02':
            article += diagram()
        sections = ''.join(f'<a lang="{lang}" href="#{path.split("#")[1]}">{esc(title.split(" / ",1)[1])}</a>'
                           for lang, path, title, _ in search[start:] if lang and '#' in path)
        files[name] = shell(ar + ' / ' + en, f'<main id="main" class="reader">{sidebar(num, sections)}<article>{article}</article></main>', name)
    for row in search:
        row[3] = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', row[3]).replace('`', '').replace('**', '')
    urls = ''.join(f'  <url><loc>{BASE}{page}</loc></url>\n' for page in ['', *(n+'.html' for n in chapters)])
    files['sitemap.xml'] = '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + '</urlset>\n'
    files['search.js'] = 'const records = ' + json.dumps(search, ensure_ascii=False) + ';\n'
    return files
