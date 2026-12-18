"""تخصصات فرعية تحت مالك واحد. توليد موجز نصي فقط."""
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
CATALOG = json.loads((ROOT / 'config/cinema.json').read_text(encoding='utf-8'))


def specialties(q):
    """حافظ على ترتيب ظهور الطلبات وحروف العطف العربية."""
    hits = []
    for item in CATALOG:
        match = re.search(r'(?<!\w)(?:و|ب|ل|لل|ال|وال)?(?:' + item['pattern'] + r')(?!\w)', q)
        if match:
            hits.append((match.start(), item))
    return [item for _, item in sorted(hits, key=lambda hit: hit[0])]


def reference(item):
    return f"skills/{item['owner']}/references/cinema-{item['id']}.md"


def work_products(items):
    """أخرج معايير التخصص من نفس المرجع الذي يراه المراجع."""
    products = []
    for item in items:
        key = reference(item)
        path = ROOT / key
        if path.resolve() != path:
            raise ValueError('مسار مرجع سينمائي غير صالح')
        doc = path.read_text(encoding='utf-8')
        acceptance = doc.partition('## دليل القبول والتسليم\n')[2].split('\n', 1)[0]
        if not acceptance:
            raise ValueError('معيار قبول التخصص مفقود')
        products.append(dict(specialty=item['id'], output=item['product'],
                             reference=key, acceptance=acceptance, status='not_run'))
    return products


def specialist_brief(items, route, owner, request, retrieve, goal, audience, fmt, assets):
    primary = items[0]
    refs = [reference(item) for item in items]
    questions = [] if goal else [primary['question']]
    evidence = retrieve(request[:500])
    body = [f"المطلوب — {primary['product']}", request,
            f"الهدف — {goal or 'غير محدد'}، الجمهور — {audience or 'غير محدد'}",
            f"التنسيق — {fmt or 'غير محدد'}، الأصول — {assets or 'غير محددة'}",
            *questions, 'راجع التخصصات المطلوبة بالترتيب وسلّم نتيجة كل تخصص للذي يليه.']
    for item, ref in zip(items, refs):
        body.append(f"{item['product']} ← {ref}")
    return dict(owner=owner, deliverable=route, questions=questions, references=refs,
                status='clarify' if questions else 'draft', retrieval=evidence,
                prompt='\n'.join(body))
