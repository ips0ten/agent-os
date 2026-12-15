"""مصالحة عدادات الفروع قبل حساب النسبة الموزونة."""
import json
from pathlib import Path


def reconcile(data):
    rows = data['branches']
    control = data['control']
    ids = [r['id'] for r in rows]
    if not rows or not all(ids) or len(set(ids)) != len(ids):
        raise ValueError('فرع مكرر أو مفقود')
    for row in [*rows,control]:
        if not all(type(row[k]) is int for k in ('wins','visits')) or not 0 <= row['wins'] <= row['visits']:
            raise ValueError('عداد غير صالح')
    for k in ('wins','visits'):
        if sum(r[k] for r in rows) != control[k]:
            raise ValueError('فرق في المصالحة')
    return control['wins']/control['visits'] if control['visits'] else None


if __name__ == '__main__':
    data=json.loads(Path(__file__).with_name('sample.json').read_text())
    assert reconcile(data)==0.1
    data['branches'].append(data['branches'][0])
    try: reconcile(data)
    except ValueError: print('نجحت المصالحة ورُفض الفرع المكرر')
    else: raise AssertionError('لم يُرفض التكرار')
