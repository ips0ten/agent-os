"""رسم مخططات الأدلة الأصلية من دون خطوط أو صور خارجية."""
from pathlib import Path
from html import escape

assets = Path(__file__).resolve().parents[1] / 'docs/assets'
labels = {
    'en': 'Request|Skill|Host tools|One event|Two deliveries|One change|Source|Excerpt|Review',
    'ar': 'الطلب|المهارة|أدوات المضيف|حدث واحد|محاولتا تسليم|تغيير واحد|المصدر|المقتطف|المراجعة',
    'fr': 'Demande|Compétence|Outils de l’hôte|Un événement|Deux envois|Un changement|Source|Extrait|Examen',
    'es': 'Solicitud|Habilidad|Herramientas|Un evento|Dos envíos|Un cambio|Fuente|Extracto|Revisión',
    'pt': 'Pedido|Habilidade|Ferramentas|Um evento|Dois envios|Uma alteração|Fonte|Trecho|Revisão',
    'zh': '请求|技能|宿主工具|一个事件|两次投递|一次变更|来源|摘录|审核',
}
icons = [
    'M-32 -21H32V18H-9L-23 30V18H-32Z M-19 -7H19M-19 4H5',
    'M-22 -28H22V22H-22Z M-13 -16H13M-13 -5H13M-13 6H0M-29 -20V29H14',
    'M-34 -24H34V24H-34Z M-34 -12H34M-22 -3L-13 5L-22 13M-5 13H13',
    'M-31 -22H31V22H-31Z M-31 -22L0 3L31 -22',
    'M-31 -14H29L18 -25M29 -14L18 -3M-31 14H29L18 3M29 14L18 25',
    'M0 -29A29 29 0 1 1 -0.1 -29Z M-14 0L-4 11L15 -10',
    'M0 -17Q-15 -28 -33 -23V21Q-14 16 0 27Q14 16 33 21V-23Q15 -28 0 -17V27',
    'M-29 -25H29M-29 -12H9M-29 13H29M-29 26H4 M-29 0H29',
    'M-7 -27A21 21 0 1 1 -7.1 -27Z M9 9L29 29 M-17 -6L-10 1L3 -12',
]
for lang, text in labels.items():
    words = text.split('|')
    rtl = lang == 'ar'
    for n, name in enumerate(('architecture', 'journey', 'sources')):
        titles = words[n*3:n*3+3]
        svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 168" role="img">',
               f'<title>{escape(" · ".join(titles))}</title>',
               '<rect width="720" height="168" fill="#eff4f2"/>']
        for i, title in enumerate(titles):
            x = 120 + (2-i if rtl else i)*240
            svg.append(f'<g transform="translate({x} 62)"><path d="{icons[3*n+i]}" fill="none" stroke="#006854" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>')
            svg.append(f'<text y="72" text-anchor="middle" font-family="system-ui,sans-serif" font-size="22" font-weight="600" fill="#172b30">{escape(title)}</text></g>')
            if i < 2:
                svg.append(f'<path transform="translate({x} 62) scale({-1 if rtl else 1} 1)" d="M72 0H168L158 -9M168 0L158 9" stroke="#59756f" stroke-width="2" fill="none"/>')
        suffix = '' if lang == 'en' else '-' + lang
        (assets / f'{name}{suffix}.svg').write_text('\n'.join(svg + ['</svg>','']))
