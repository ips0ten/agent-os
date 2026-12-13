"""بناء موقع GitHub Pages من أدلة Markdown. يتطلب Pandoc 3."""
from html import escape, unescape
from pathlib import Path
from subprocess import check_output
from urllib.parse import urljoin, unquote
import re

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / 'docs'
BASE = 'https://ips0ten.github.io/agent-os/'
REPO = 'https://github.com/ips0ten/agent-os'
LANGS = {
    'en': ('English', 'Contents', 'Language', 'Copy', 'Copied', 'Select code', 'Overview'),
    'ar': ('العربية', 'الفهرس', 'اللغة', 'نسخ', 'تم النسخ', 'حدّد النص', 'نظرة عامة'),
    'es': ('Español', 'Índice', 'Idioma', 'Copiar', 'Copiado', 'Seleccionar código', 'Introducción'),
    'fr': ('Français', 'Sommaire', 'Langue', 'Copier', 'Copié', 'Sélectionner le code', 'Présentation'),
    'zh': ('简体中文', '目录', '语言', '复制', '已复制', '选择代码', '概览'),
    'pt': ('Português', 'Índice', 'Idioma', 'Copiar', 'Copiado', 'Selecionar código', 'Visão geral'),
}
KEYS = 'overview components example workflows research sources install clients verify help update'.split()


def page(lang):
    return 'index.html' if lang == 'en' else lang + '.html'


def plain(markup):
    return unescape(re.sub('<[^>]+>', '', markup)).strip()


def build(lang):
    name, contents, language, copy, copied, fallback, overview = LANGS[lang]
    source = ROOT / 'README.md' if lang == 'en' else DOCS / (lang + '.md')
    md = '\n'.join(line for line in source.read_text().splitlines() if not ('[العربية]' in line and '[English]' in line) and not line.startswith('<img alt="Ten"'))
    body = check_output(['pandoc', '-f', 'gfm', '-t', 'html5', '--wrap=none', '--no-highlight'], input=md, text=True)
    headings = re.findall(r'<h[12] id="([^"]+)">(.*?)</h[12]>', body)
    ids = dict(zip((h[0] for h in headings), KEYS, strict=True))
    title = escape(plain(headings[0][1]))
    intro = plain(re.search(r'<p>(.*?)</p>', body, re.S)[1])
    if 'Anthropic' not in intro:
        raise ValueError(f'{source}: Anthropic')

    def link(match):
        url = match[1]
        if url.startswith('#'):
            return 'href="#' + ids.get(unquote(url[1:]), url[1:]) + '"'
        if url.startswith(BASE) and '#' in url:
            return 'href="#' + url.split('#')[1] + '"'
        if ':' in url.split('/')[0]:
            return match[0]
        target = urljoin('/' + str(source.relative_to(ROOT)), url)[1:]
        path = target.split('#')[0]
        if not (ROOT / unquote(path)).exists():
            raise ValueError(target)
        local = {'docs/clients.md': 'clients', 'docs/system.md': 'components', 'README.md': 'overview'}
        if path in local:
            sections = {'market-research': 'research', 'worked-example': 'example', 'evidence': 'sources', 'troubleshooting': 'help'}
            return f'href="#{sections.get(target.partition("#")[2], local[path])}"'
        kind = 'tree' if (ROOT / unquote(path)).is_dir() else 'blob'
        return f'href="{REPO}/{kind}/main/{target}"'

    body = re.sub(r'<a href="' + re.escape(BASE + (page(lang) if lang != 'en' else '')) + r'">[^<]+</a> · ', '', body)
    body = re.sub(r'href="([^"]+)"', link, body).replace('src="docs/assets/', 'src="assets/')
    body = body.replace('<table>', '<div class="table" tabindex="0"><table>').replace('</table>', '</table></div>')
    nav = []
    for i, (old, heading) in enumerate(headings):
        key = KEYS[i]
        body = body.replace(f'id="{old}"', f'id="{key}"', 1)
        label = escape(plain(heading)) if i else overview
        nav.append(f'<a href="#{key}"><span>{i:02}</span>{label}</a>')
    anchors = set(re.findall(' id="([^"]+)"', body))
    missing = set(re.findall('href="#([^"]+)"', body)) - anchors
    if missing:
        raise ValueError((source, missing))
    for image in re.findall('src="([^"]+)"', body):
        if not (DOCS / image).is_file():
            raise ValueError(image)
    choices = ''.join(f'<a lang="{k}" hreflang="{k}" href="{page(k)}">{v[0]}</a>' for k, v in LANGS.items())
    canonical = BASE if lang == 'en' else BASE + page(lang)
    alternates = ''.join(f'<link rel="alternate" hreflang="{k}" href="{BASE}{page(k) if k != "en" else ""}">' for k in LANGS)
    direction = 'rtl' if lang == 'ar' else 'ltr'
    html = f'''<!doctype html>
<html lang="{lang}" dir="{direction}"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><meta name="description" content="{escape(intro)}">
<link rel="canonical" href="{canonical}">{alternates}
<meta property="og:title" content="{title}"><meta property="og:description" content="{escape(intro)}">
<meta property="og:type" content="website"><meta property="og:url" content="{canonical}">
<meta property="og:image" content="{BASE}assets/share.png"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/jpeg" href="assets/ten.jpg"><link rel="stylesheet" href="guide.css"><script defer src="guide.js"></script></head>
<body id="docs" data-copy="{copy}" data-copied="{copied}" data-fallback="{fallback}">
<header><div><a class="brand" dir="ltr" href="#overview"><img src="assets/ten.jpg" alt="Ten" width="36" height="36">Agent OS</a>
<details><summary aria-label="{language}: {name}">{name}</summary><div>{choices}</div></details>
<a href="{REPO}" dir="ltr">GitHub ↗</a></div></header>
<div class="layout"><aside><details open><summary>{contents}</summary><nav>{''.join(nav)}</nav></details></aside>
<main>{body}</main></div></body></html>
'''
    (DOCS / page(lang)).write_text(html)
    print(f'{lang}: {len(headings)-1} sections, {len(body)} HTML characters')


for locale in LANGS:
    build(locale)
urls = [BASE + (page(k) if k != 'en' else '') for k in LANGS]
(DOCS / 'sitemap.xml').write_text('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>{url}</loc></url>\n' for url in urls) + '</urlset>\n')
