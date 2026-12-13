"""تركيب موجز من سياق المضيف؛ لا يُنفّذ أي تعليمات من الأدلة."""
import json
import re
import subprocess
from creative_brief import brief, identify
from production_rag import ROOT, normalize

RULES = {
    'interface-design': ('واجهة|واجهات|صفحة هبوط|landing page|dashboard|web design', 'ما الإجراء الأهم الذي يجب أن ينجزه الزائر؟', 'اختبر مسارًا واحدًا على الهاتف وسطح المكتب وسجّل القص أو التعثر.', 'وضوح الإجراء قبل الزخرفة يتيح اختبار سهولة الاستخدام.'),
    'root-cause-report': ('عطل|يتكرر|تشخيص|root cause|debug', 'ما السلوك المتوقع وما الذي حدث بدلًا منه؟', 'أعد إنتاج العطل بمدخل آمن وافصل الملاحظة عن الفرضية.', 'إعادة الإنتاج تميّز السبب من العرض وتمنع علاجًا عشوائيًا.'),
    'market-evidence-report': ('دراسة سوق|بحث السوق|market research', 'ما السوق الجغرافي والبديل الذي تقارن به؟', 'قارن بديلين بوحدة واحدة واذكر دليلًا مخالفًا.', 'اختلاف وحدة التسعير قد يعكس ترتيب البدائل.'),
    'training-curriculum': ('منهج|دورة|كورس|curriculum|course', 'ما المهمة التي يجب أن يؤديها المتعلّم وحده؟', 'اختبر درسًا بعينة وتمرين أداء له معيار تصحيح.', 'الأداء المستقل يكشف فجوة لا يكشفها إكمال الفيديو.'),
    'software-change': ('برمج|تعديل الكود|اصلاح|implement|software change', 'ما الحالة التي يجب أن تتغير دون كسر السلوك الحالي؟', 'اختبر حالة النجاح والفشل وقارن السلوك قبل التغيير وبعده.', 'حالة فشل مضبوطة تكشف ما تخفيه تجربة النجاح.'),
}
CREATIVE={'video-master','rendered-shot','web-scene','audio-master'}
WHY={'video-master':'التوقيت والوضوح في الملف النهائي قد يختلفان عن المعاينة؛ افحصهما بعد الترميز.',
     'rendered-shot':'ثبات الكاميرا عند مقارنة الإضاءات يعزل أثر الضوء عن تغيّر المنظور.',
     'web-scene':'اختبار غياب WebGL يكشف إن كان المستخدم سيفقد المحتوى الأساسي.',
     'audio-master':'الذروة وحدها لا تصف الجهارة المسموعة؛ اجمع القياس والاستماع.'}


def compile_prompt(request,search,*,deliverable='',goal='',audience='',format_hint='',assets='',constraints='',acceptance=''):
    if not request.strip() or len(request)>1800 or any(len(x)>350 for x in (goal,audience,format_hint,assets,constraints,acceptance)):
        raise ValueError('تحقق من حجم الطلب والحقول')
    q=normalize(request)
    owners=json.loads((ROOT/'config/routes.json').read_text())
    route=deliverable or identify(q) or next((k for k,v in RULES.items() if re.search(v[0],q)),None)
    if not route:
        return {'status':'clarify','questions':['ما المخرج الذي تريد استلامه؟']+([] if goal else ['ما الذي يتغير عند نجاحه؟']),'prompt':None}
    owner=owners[route]
    def retrieve(text):
        try:
            result=search(text)
        except (OSError,RuntimeError,ValueError,subprocess.SubprocessError):
            result={'unavailable':'تعذر الاسترجاع','evidence':[]}
        result=dict(result)
        result['evidence']=[r for r in result.get('evidence',[]) if all(r.get(k) for k in ('uri','locator','quote'))][:3]
        result['state']='candidates' if result['evidence'] else ('unavailable' if result.get('unavailable') else 'no_evidence')
        return result
    if route in CREATIVE:
        out=brief(request,retrieve,route,audience,format_hint,assets,goal)
        why=WHY[route]
        action='حضّر بروفة قصيرة وفق مواصفات المهارة، ثم افحص الملف الناتج نفسه.'
    else:
        _,question,action,why=RULES.get(route,('', 'ما النتيجة التي ستغيّر قرارك؟','اعرض أصغر عينة قابلة للفحص قبل توسيع العمل.','اختبار عينة مبكرة يقلّل تكلفة الرجوع عند خطأ الافتراض.'))
        questions=[]
        if not goal:questions.append(question)
        if not audience:questions.append('من سيستخدم النتيجة وما مستوى خبرته؟')
        if not format_hint:questions.append('بأي شكل تريد استلام العمل؟')
        if not acceptance:questions.append('ما العلامة التي ستقبل على أساسها النتيجة؟')
        evidence=retrieve(request[:500])
        body=[f'المخرج: {route} · {owner}',request,f'الهدف: {goal or "غير محسوم"} | الجمهور: {audience or "غير محدد"}',f'الأصول: {assets or "لا تفترض إذنًا"} | التسليم: {format_hint or "غير محدد"}',*questions]
        out=dict(owner=owner,deliverable=route,questions=questions,status='clarify' if questions else 'draft',retrieval=evidence,prompt='\n'.join(body))
    plan=['ثبّت النتيجة المطلوبة والقيود قبل البدء.',action,'قارن النتيجة بالمعيار وسلّم الدليل وما بقي غير محسوم.']
    limits=['لا تستخدم قالبًا عامًا بدل تفاصيل الطلب.','لا تختلق بيانات أو نتائج اختبار، ولا تنشر دون إذن.']
    if constraints:limits.append(constraints)
    card=f'ليش الخبير بيعمل هيك؟\n{why}'
    evidence=out['retrieval']
    support=[f"{r['uri']} · {r['locator']}" for r in evidence['evidence']]
    out.update(plan=plan,negative_constraints=limits,expert_card=card,question_basis='شواهد مرشحة للمراجعة' if support else 'خبرة المجال بلا إسناد مسترجع')
    out['prompt']+='\n'+'\n'.join(['الخطة:',*plan,'القيود:',*limits,'معيار القبول: '+(acceptance or 'يُحدّد قبل التنفيذ بأثر قابل للملاحظة.'),card,out['question_basis'],*support])
    return out
