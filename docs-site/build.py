"""توليد دليل ثابت من مدخلات sync_docs دون الكتابة في المستودع."""
import json
import re
from html import escape as esc
from pathlib import Path

HERE = Path(__file__).resolve().parent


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
        if not url.startswith('../'):
            url = '../docs/' + url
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
    layers = [('01', 'HOST', 'Pi · OMP · T3 · Antigravity', '07'),
              ('02', 'ROUTE', 'INDEX → SKILL.md', '03'),
              ('03', 'LOOKUP', 'SQLite FTS5 / BM25', '02'),
              ('04', 'TRACE', 'MCP → Receipt', '05')]
    rows = ''.join(f'''<a href="{page}.html"><b>{num}</b><strong>{label}</strong><span>{detail}</span></a>'''
                   for num, label, detail, page in layers)
    return f'''<figure><figcaption>{pair('مسار الطلب', 'Request path')}<small dir="ltr">FIG. 01</small></figcaption>
    <div class="layers" dir="ltr">{rows}</div></figure>'''


def landing(stats, links):
    metrics = [('skills', 'مهارة مالكة', 'Owner skills', ''), ('upstream', 'ملف مصدر أصلي', 'Upstream files', ''),
               ('files', 'ملف مفهرس', 'Indexed files', ''), ('sections', 'مقطع معرفي', 'Sections', ''),
               ('p95', 'زمن البحث P95', 'Lookup P95', 'ms'), ('ram', 'ذروة الذاكرة', 'Peak memory', 'MB')]
    data = ''.join(f'<div><dt>{pair(ar, en)}</dt><dd dir="ltr">{stats[key]:,}<small>{unit}</small></dd></div>'
                   for key, ar, en, unit in metrics)
    return f'''<main id="main"><section class="hero"><div><small dir="ltr">SKILLS-AS-KNOWLEDGE / ZERO_OLLAMA</small>
    <h1>{pair('كيف اختار الوكيل مهارته؟', 'How did your agent choose a skill?')}</h1>
    <p>{pair('يربط Agent OS V2 كل مخرج بمهارة مسؤولة عنه، ويبحث محليًا في مصادرها، ويعرض في المحادثة ما قرأه الوكيل وما اختبره.', 'Agent OS V2 maps each deliverable to one skill, searches its sources locally and shows what the agent read and tested in your chat.')}</p>
    <div class="actions"><a class="primary" href="01.html">{pair('ابدأ بالدليل', 'Read the guide')}</a><a href="03.html">{pair('استكشف المهارات', 'Explore skills')}</a></div>
    </div>{diagram()}</section><dl>{data}</dl>
    <p class="note">{pair('الأداء مرجع من اختبار البحث الدافئ في Wave 4D، وليس قياسًا لجهازك.', 'Performance figures are from the Wave 4D warm lookup benchmark, not your device.')}</p>
    <section class="directory"><h2>{pair('دليل النظام', 'System guide')}</h2><nav>{links}</nav></section></main>'''


def catalog(skills, search):
    descriptions = json.loads((HERE / 'skills.en.json').read_text(encoding='utf8'))
    options = ''.join(f'<option value="{esc(d)}">{esc(d)}</option>' for d in sorted({s['domain'] for s in skills}))
    rows = []
    for s in skills:
        name, output, domain, desc = (s[key] for key in ('name', 'output', 'domain', 'description'))
        anchor = 'skill-' + name
        english = descriptions.get(name, 'Deliverable: ' + output.replace('-', ' '))
        search.append(['', '03.html#' + anchor, name, ' '.join((output, domain, desc, english))])
        rows.append(f'''<section id="{esc(anchor)}" data-domain="{esc(domain)}">
        <h2 dir="ltr"><a href="{href(s['url'])}">{esc(name)}</a></h2><code>{esc(output)}</code>
        <p>{pair(desc, english)}</p>
        <a href="{href(s['lock'])}">{pair('قفل المصادر', 'Source lock')}</a></section>''')
    return f'''<div class="filters"><label>{pair('بحث في المهارات', 'Find a skill')}<input type="search" id="filter" dir="auto"></label>
    <label>{pair('المجال', 'Domain')}<select id="domain"><option value="">الكل / All</option>{options}</select></label>
    <button id="clear">{pair('مسح', 'Reset')}</button></div><output id="count">{len(skills)} / {len(skills)}</output>
    <div class="catalog">{''.join(rows)}</div>'''


def shell(title, content):
    return f'''<!doctype html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)} · Agent OS V2</title><link rel="stylesheet" href="site.css"><script defer src="site.js"></script></head>
<body><a class="skip" href="#main">{pair('انتقل للمحتوى', 'Skip to content')}</a>
<header><div><a class="brand" href="index.html" dir="ltr"><i></i>Agent OS <small>V2</small></a>
<button id="find" aria-label="بحث / Search"><svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="10" cy="10" r="7"/><path d="M15 15L22 22"/></svg>{pair('بحث','Search')} <kbd>/</kbd></button>
<button id="language">EN</button><button id="theme" aria-label="المظهر / Theme">◐</button></div></header>
{content}
<footer><a href="index.html" dir="ltr">Agent OS V2</a><a href="07.html">{pair('التشغيل والصيانة', 'Operations')}</a></footer>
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

    files = {'index.html': shell('دليل النظام / System guide', landing(stats, links()))}
    search = []
    for num, (ar, arabic, en, body) in chapters.items():
        name = num + '.html'
        sidebar = f'<aside><strong>{pair("الفصول", "Chapters")}</strong><nav>{links(num)}</nav></aside>'
        article = f'<small dir="ltr">AGENT OS / {num}</small><h1>{pair(ar, en)}</h1>'
        if num == '03':
            article += catalog(skills, search)
        for lang, title, text in [('ar', ar, arabic), ('en', en, body)]:
            article += f'<div lang="{lang}">{markdown(text, title, lang, name, search)}</div>'
        if num == '02':
            article += diagram()
        files[name] = shell(ar + ' / ' + en, f'<main id="main" class="reader">{sidebar}<article>{article}</article></main>')
    for row in search:
        row[3] = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', row[3]).replace('`', '').replace('**', '')
    files['site.js'] = 'const records = ' + json.dumps(search, ensure_ascii=False) + ';\n' + (HERE / 'app.js').read_text(encoding='utf8')
    files['site.css'] = (HERE / 'theme.css').read_text(encoding='utf8')
    return files
