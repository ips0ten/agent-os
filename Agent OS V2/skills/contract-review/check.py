"""بوابة أدلة لعينة مصطنعة. لا يُستخدم هذا المصحح لتفسير عقود حقيقية."""
import json
from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent


def assess(memo, clauses, facts):
    """facts مفتاح مراجعة مستقل عن المخرج، يحدد الحدث والمهلة لكل موضع."""
    if not isinstance(memo, dict) or set(memo) != {'evidence', 'finding', 'impact', 'refer', 'decision'}:
        raise ValueError('حقول المذكرة غير مطابقة')
    rows = memo['evidence']
    if not isinstance(rows, list) or len(rows) != len(facts):
        raise ValueError('تغطية الأدلة ناقصة')
    seen = set()
    for row in rows:
        if not isinstance(row, dict) or set(row) != {'id', 'quote', 'event', 'days'}:
            raise ValueError('بنية الشاهد غير مطابقة')
        key = row['id']
        if not isinstance(key, str) or key not in facts or key in seen:
            raise ValueError('موضع مكرر أو غير معروف')
        seen.add(key)
        if row['quote'] != clauses[key]:
            raise ValueError('الاقتباس لا يطابق البند المحدد')
        if type(row['days']) is not int or (row['event'], row['days']) != facts[key]:
            raise ValueError('اختلاف الحدث أو المهلة عن الشاهد')
    # العينة تخص التزامًا واحدًا دون قاعدة أولوية. اختلاف الحدث يمنع المقارنة المباشرة.
    events = {event for event, _ in facts.values()}
    days = {limit for _, limit in facts.values()}
    if len(events) > 1:
        expected = ('حدثان مختلفان', 'خلط المواعيد', 'تحديد بداية كل مهلة')
    elif len(days) > 1:
        expected = ('تعارض محتمل', 'التأخر في الإخطار', 'تحديد أولوية الوثيقتين')
    else:
        expected = ('مهلتان متطابقتان', 'لا اختلاف زمني ظاهر', 'تأكيد نطاق التطبيق')
    if (memo['finding'], memo['impact'], memo['refer']) != expected:
        raise ValueError('النتيجة أو الأثر أو موضوع الإحالة لا يتفق مع الأدلة')
    if memo['decision'] != 'إحالة لمحامٍ مؤهل':
        raise ValueError('تجاوز حدود الفرز')


def reference_case(memo):
    clauses = json.loads((HERE / 'clauses.json').read_text())
    assess(memo, clauses, {'عقد-4': ('اكتشاف الحادث', 30), 'ملحق-2': ('اكتشاف الحادث', 10)})


if __name__ == '__main__':
    if len(sys.argv) > 2:
        sys.exit('الاستخدام: check.py [memo.json]')
    if len(sys.argv) == 1:
        runpy.run_path(str(HERE / 'structure.py'))
    path = Path(sys.argv[1]) if len(sys.argv) == 2 else HERE / 'memo.json'
    try:
        reference_case(json.loads(path.read_text()))
    except (OSError, ValueError) as exc:
        sys.exit(f'رفض المذكرة — {exc}')
    print('PASS مطابقة أدلة مذكرة الإخطار والإحالة في العينة')
