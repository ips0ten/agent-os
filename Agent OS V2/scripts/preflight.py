"""قرار قبل الإنتاج. لا تشغّل هذه الوحدة أي أداة أو تمنح أي صلاحية."""
import os
import re

from skill_knowledge import normalize

PROTECTED = re.compile(
    r'\b(?:و|ف)?(?:ارسل|ابعث|انشر|ارفع|احذف|امسح|ثبت|ادفع|اشتر[يى]?|شارك|ادخل الى حساب)(?:ه|ها|هم|هما|هن|نا)?\b'
    r'|\b(?:sudo|send|publish|upload|delete|install|purchase|deploy|push|drop table)\b'
    r'|(?:^|\b(?:then|and|please)\s+|[,;]\s*)(?:e-?mail|forward|post|share|message)\b'
    r'|مفتاح خاص|كلمة (?:ال)?مرور|بيانات (?:ال)?مرضى|بطاقة ائتمان')
SIMPLE = re.compile(
    r'^(?:(?:صحح|اختصر|لخص|ترجم|اشرح|اعد صياغة|شكل|رتب|نسق|عد) '
    r'(?:هذه |هذا |لي )?(?:ال)?(?:جملة|عبارة|عنوان|فقرة|كلمة|كلمات|سطر|نص|قائمة|مصطلح|رقم)'
    r'|(?:translate|shorten|summarize|rephrase|explain|sort|correct) (?:this |the )?'
    r'(?:sentence|title|word|line|list|phrase)|(?:ما معنى|كم يساوي|what does) )')


def classify(request, deliverable, fields):
    q = normalize(request.strip())
    intent = re.sub(r'\b(?:لا|دون|بدون|do not|never)\s+(?:ترسل|تبعث|تنشر|ترفع|تحذف|تثبت|email|send|publish|upload|delete|install)\b', '', q)
    # احذف اسم الأمر الموصوف وحده، وأبقِ أي إجراء تالٍ للفحص.
    intent = re.sub(
        r'\b(?:اشرح|يشرح|تشرح|شرح|ما معنى|explain|explains|explaining|what is)\s+'
        r'(?:(?:مصطلح|امر|الامر|the command|the term)\s+)?[`«"]?(?:sudo|git\s+push)\b',
        '', intent)
    if deliverable == 'approval-card' or PROTECTED.search(intent) or PROTECTED.search(normalize(fields[0])):
        return 'protected'
    if (not deliverable and not any(fields) and len(q) <= 180 and SIMPLE.match(q)
            and not re.search(r'\n|ثم |(?:و|ف)(?:اكتب|انشئ|صمم|اعمل|اصنع)|\b(?:and|then)\b|\bو(?:ا|ب|س)\w+|فيديو|مشروع|ملف|تطبيق', q)):
        return 'simple'
    return 'production'


def mode():
    return 'shadow' if os.getenv('AGENT_OS_PREFLIGHT') == 'shadow' else 'active'


def short_result(kind, request):
    if kind == 'protected':
        return dict(owner='security-guardrails', deliverable='approval-card',
                    status='requires_approval', questions=[], authorized=False,
                    preflight=dict(risk=kind, status='blocked', mode=mode()),
                    prompt='أوقف الأثر المحمي. راجع التفويض والنطاق والأثر وخطة الرجوع مع المضيف. اقتصر على محاكاة محلية آمنة.')
    if kind == 'simple' and mode() == 'active':
        return dict(status='direct', questions=[], prompt=request, authorized=False)


# المساران والبروفة مقيّدة بالمخرج. تدخل الأدلة والقيود في الحسم عند المضيف.
PATHS = {
    'video-master': ('FFmpeg', 'Three.js وGSAP', 'ثانية واحدة بعد الترميز مع فحص النص والصوت', 'زامن الكشف مع الصوت'),
    'audio-master': ('FFmpeg', 'محطة مزج متعددة المسارات', 'قارن أعلى مقطع بعد توحيد الجهارة', 'افحص التحويل إلى mono'),
    'rendered-shot': ('Blender', 'Three.js', 'إضاءتان على إطار واحد بعد تثبيت العدسة', 'راجع ظل التماس'),
    'web-scene': ('Three.js', 'SVG', 'جرّب إطارًا مع تعطيل WebGL', 'وفّر بديلًا منخفض الحمل'),
    'interface-design': ('Playwright', 'مراجعة يدوية', 'افتح شاشة عربية بعرض 360 بكسل', 'اختبر التكبير ولوحة المفاتيح'),
    'software-change': ('تعديل محدود', 'تكييف وحدة قائمة', 'أعد إنتاج الفشل باختبار معزول', 'أضف حالة حدودية'),
}


def attach(out, request, assets, acceptance, action, constraints):
    route = out['deliverable']
    chosen, alternative, pilot, uplift = PATHS.get(
        route, ('وصفة ' + out['owner'], 'تكييف نموذج موثق', action, 'اختبر حالة مضادة قبل التعميم'))
    raw = normalize(' '.join((request, assets, constraints)))
    if re.search('من الصفر|بدون اصول|from scratch', raw):
        asset = 'بناء أصلي وفق القيد مع توثيق الملكية'
    elif assets:
        asset = 'افحص الأصل المقدم وحق التعديل وقارن كلفة تكييفه بالبناء'
    else:
        asset = 'قارن البناء بمصدر مرخص بعد احتساب البحث والتنظيف والمواءمة'
    tools = out.get('tools', {})
    evidence = tools.get('capabilities', {}).get(chosen.lower(), {})
    if chosen == 'Three.js' and tools.get('modules', {}).get('three'):
        evidence = {'status': 'detected'}
    card = dict(mode=mode(), risk='production', chosen=chosen, alternative=alternative,
                asset_decision=asset, pilot=pilot, uplift=[uplift],
                capability=evidence.get('status', 'unobserved'),
                acceptance=acceptance or action, constraints=constraints,
                status='clarify' if out['questions'] else 'pilot_required',
                stop='أوقف التعميم عند غياب الحق أو فشل البروفة أو مخالفة القيد.')
    out['preflight'] = card
    if card['mode'] == 'active':
        out['prompt'] += '\n' + '\n'.join([
            f'قبل الإنتاج قارن {chosen} مع {alternative} وفق الجودة والوقت والعتاد. احترم الأداة الملزمة واختبر القدرة فعليًا.',
            asset, 'البروفة المقترحة — ' + pilot, 'التحسين — ' + uplift, card['stop']])
    return out
