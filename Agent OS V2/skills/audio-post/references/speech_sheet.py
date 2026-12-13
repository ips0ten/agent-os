"""إعداد نسخة نطق من قرارات بشرية، مع إبقاء نص الشاشة كما هو."""
import json
import sys


def text(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError('يلزم نص غير فارغ')
    return value


def render(rows):
    if not isinstance(rows, list) or not rows:
        raise ValueError('يلزم جدول غير فارغ')
    result = []
    seen = set()
    for row in rows:
        if not isinstance(row, dict) or set(row) - {'id', 'display', 'intent', 'edits'}:
            raise ValueError('حقول سطر غير صالحة')
        key, display = text(row.get('id')), text(row.get('display'))
        edits = row.get('edits', [])
        if key in seen or not isinstance(edits, list):
            raise ValueError(f'{key}: معرّف مكرر أو قائمة استبدال غير صالحة')
        seen.add(key)
        spans = []
        for edit in edits:
            if not isinstance(edit, dict) or set(edit) != {'source', 'say'}:
                raise ValueError(f'{key}: يلزم source وsay')
            source, say = text(edit['source']), text(edit['say'])
            start = display.find(source)
            if start < 0 or start != display.rfind(source):
                raise ValueError(f'{key}: حدّد عبارة موجودة مرة واحدة')
            spans.append((start, start + len(source), say))
        parts = []
        cursor = 0
        for start, end, say in sorted(spans):
            if start < cursor:
                raise ValueError(f'{key}: عبارتان متداخلتان')
            parts.extend((display[cursor:start], say))
            cursor = end
        parts.append(display[cursor:])
        result.append({'id': key, 'display': display, 'spoken': ''.join(parts),
                       'intent': text(row['intent']) if 'intent' in row else None})
    return result


if __name__ == '__main__':
    try:
        print(json.dumps(render(json.load(sys.stdin)), ensure_ascii=False, indent=2))
    except ValueError as exc:
        sys.exit(f'تعذّر تجهيز ورقة النطق: {exc}')
