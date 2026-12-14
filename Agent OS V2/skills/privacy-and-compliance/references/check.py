"""يتحقق من اكتمال أدلة المحاكاة، ولا يعلن حذفًا فعليًا أو امتثالًا قانونيًا."""
from datetime import date
import json
from pathlib import Path


def review(data, today):
    stores = [r['store'] for r in data['evidence']]
    if not data['purpose'].strip() or not data['owner'].strip() or not stores:
        raise ValueError('الغرض أو المالك أو الدليل مفقود')
    if sorted(stores)!=sorted(data['required']) or len(set(stores))!=len(stores):
        raise ValueError('تغطية المخازن غير مطابقة')
    pending=[]
    for record in data['evidence']:
        if record['status']=='confirmed':
            continue
        if (record['status']!='restricted' or record.get('reapply_before_restore') is not True
                or date.fromisoformat(record.get('review','')) <= today):
            raise ValueError('حالة تحتاج تصعيدًا')
        pending.append(record['store'])
    return pending


if __name__ == '__main__':
    data=json.loads(Path(__file__).with_name('sample.json').read_text())
    assert review(data,date(2027,1,1))==['backup']
    try: review(data,date(2027,5,30))
    except ValueError: print('نجحت محاكاة التقييد ورُفض اعتماد المراجعة المنتهية')
    else: raise AssertionError('لم يُكتشف انتهاء المراجعة')
