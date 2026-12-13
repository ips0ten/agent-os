---
name: workflow-automation
description: تصميم معالج أحداث أو webhook أو تدفق n8n بعقد إدخال ومنع تكرار الآثار وإعادة محاولة وإيقاف قابلين للتحقق.
---

# أتمتة الأحداث بأثر مضبوط

المخرج `event-workflow`. مثل «امنع إنشاء الطلب مرتين عند تكرار webhook» و«Design a retry-safe event workflow for incoming orders».
إذا كان المطلوب دليل سلوك واجهة في المتصفح، فالمالك [browser-testing](../browser-testing/SKILL.md).

1. وثّق عقد الحدث والمصدر والنسخة والوجهات، وحدّد معنى التكرار ومدة الاحتفاظ. راجع صلاحية كل عقدة وإمكان اختبارها ببيانات اصطناعية.
2. افصل التحقق والتحويل عن مسار الأثر. احجز مفتاح منع التكرار ذريًا قبل تنفيذ الأثر ومرّر مفتاحًا ثابتًا للوجهة التي تدعمه. عامل تكرار المفتاح بحمولة مختلفة كتعارض.
3. قيّد المحاولات بالعدد والموعد ونوع الفشل. إذا احتمل تنفيذ الأثر، أعد الطلب فقط مع ضمان منع التكرار في الوجهة، أو بعد إثبات غياب الأثر وحسم المحاولة السابقة بحاجز `fencing` في الوجهة. أوقف الحالات غير المحسومة للمراجعة.
4. سلّم مخطط العقد أو ملف التعريف، وسجلًا منقحًا، وخطوة لتعطيل المشغّل وتسوية الأعمال المعلقة. تحقّق من التكرار والتزامن والمهلة وفشل العقدة عبر [عقد الحدث وعينات القبول](references/event-contract.md).

## Merged Sources & Blind-Spots Added

| تقرير وأثر مصدر | الوصفة المدمجة وموقعها | الفجوة والقرار | شاهد التحقق |
|---|---|---|---|
| [الدفعة 7](../../.ai/skill-audit/batch-7-automation.md) · [workflow_db.py](https://github.com/Zie619/n8n-workflows/blob/main/workflow_db.py) · [import_workflows.py](https://github.com/Danitilahun/n8n-workflow-templates/blob/main/import_workflows.py#L21-L52) | [جرد المصدر والعقد](references/event-contract.md#جرد-المصدر-والعقد) يقرن البصمة بالنسخة والوجهات والصلاحيات وحالة المراجعة. | التحقق الشكلي يمرر عقدًا ذات أثر. يسبق التحقق الساكن أي تجربة منفردة مصرح بها. | [عقدة غير مجازة](references/event-contract.md#عينات-القبول) تُحجب قبل التنفيذ. |
| [الدفعة 7](../../.ai/skill-audit/batch-7-automation.md) · [معالجة أخطاء n8n](https://docs.n8n.io/build/flow-logic/handle-errors-gracefully.md) | [الحجز والتسوية](references/event-contract.md#الحجز-والتسوية) يثبت هوية الأثر قبل الوصول للوجهة ويعيد استخدام مفتاحها. | معالجة الخطأ وحدها لا تميّز المهلة قبل الأثر وبعده ولا تحجز التكرار المتزامن. | [عينة unittest محلية](references/check_event_workflow.py) تفحص التزامن والتعارض ومهلة بعد الأثر. |
| [الدفعة 4](../../.ai/skill-audit/batch-4-workflows.md) · [audit_workflows.py](https://github.com/oxbshw/Open-Workflow-Library/blob/main/tools/audit_workflows.py#L1619) | [الأدلة والإيقاف](references/event-contract.md#الأدلة-والإيقاف) تحفظ نوع النتيجة وموضعها. | أحرف النص المجاور قد تكشف بيانات خاصة، لذا تُحذف من سجل التسليم. | [مدخل سري اصطناعي](references/event-contract.md#عينات-القبول) يترك نوع التحذير ومسار الحقل فقط. |
