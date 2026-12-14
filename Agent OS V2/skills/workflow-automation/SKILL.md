---
name: workflow-automation
description: تصميم معالج أحداث أو webhook أو تدفق n8n بعقد إدخال ومنع تكرار الآثار وإعادة محاولة وإيقاف قابلين للتحقق.
composition: upstream-first
---

# أتمتة الأحداث بأثر مضبوط

المخرج `event-workflow`. مثل «امنع إنشاء الطلب مرتين عند تكرار webhook» و«Design a retry-safe event workflow for incoming orders». إذا كان المطلوب دليل سلوك واجهة في المتصفح، فالمالك [browser-testing](../browser-testing/SKILL.md)، ولحماية إجراءات التفعيل الحي راجع [بوابة الحماية](../security-guardrails/SKILL.md).

## 1. عقد الحدث والتحقق من الأصالة

1. وثّق عقد الحدث والمصدر والنسخة والوجهات وفق سمات السياق في [مواصفة CloudEvents](references/upstream/cloudevents/cloudevents/spec.md)، وحدّد معنى التكرار ومدة الاحتفاظ بالمفاتيح.
2. تحقّق من ترويسات `webhook-id` و`webhook-timestamp` و`webhook-signature` قبل القبول وفق [مواصفة Standard Webhooks](references/upstream/standard-webhooks/spec/standard-webhooks.md)، وارفض الطوابع خارج نافذة الزمن المسموحة.
3. لالتزامات التحقق من الاشتراكات وتفادي تضخيم الطلبات راجع [نقل HTTP Webhook](references/upstream/cloudevents/cloudevents/http-webhook.md) (`WebHook-Request-Origin` و`WebHook-Allowed-Rate`).
4. راجع صلاحية كل عقدة JSON محلياً وافحص إمكان اختبارها ببيانات اصطناعية قبل أي تجربة منفردة مصرح بها.
5. لا تقبل مدخلاً غير مطابق للمخطط، واختبر رفض الحمولة المعطوبة قبل لمس مخزن الحجز أو الوجهة.

## 2. فصل الأثر والحجز الذري (`Idempotency` & `Outbox`)

1. افصل التحقق والتحويل عن مسار الأثر. احجز مفتاح منع التكرار ذريًا قبل تنفيذ الأثر ومرّر مفتاحًا ثابتًا للوجهة التي تدعمه.
2. كوّن مفتاح الحجز من نطاق العزل ومصدر الحدث ومعرّفه ونوع الأثر، مع حفظ بصمة المدخل (`sha256`).
3. عامل تكرار المفتاح بحمولة مختلفة كتعارض صريح يوقف التنفيذ ويحيله للمراجعة مع بقاء عدد الآثار واحداً.
4. عند الحاجة لكتابة محلية وإرسال خارجي، استعمل نمط `outbox` داخل نفس المعاملة أو اربط المستهلك بتحقق تكرار مستقل.

## 3. المهل والتسوية وحاجز `Fencing`

1. قيّد المحاولات بالعدد والموعد ونوع الفشل؛ استخدم backoff مع jitter للأخطاء العابرة المؤكدة قبل الأثر.
2. مرّر الأخطاء الدائمة أو الحمولات غير المفهومة مباشرة إلى `dead-letter queue` المصرح بها دون استنزاف الموارد.
3. إذا احتمل تنفيذ الأثر عند انقطاع الاتصال، صنّف الحالة إلى `unknown` ولا تعد الإرسال إلا مع ضمان منع التكرار في الوجهة، أو بعد إثبات غياب الأثر وحسم المحاولة السابقة بحاجز `fencing`.
4. أوقف الحالات غير المحسومة للمراجعة دون إعادة إرسال عشوائية قد تضاعف الأثر.

## 4. التسليم والتعطيل وفحص القبول المحلي

1. سلّم مخطط العقد أو ملف التعريف، وسجلًا منقحًا يخلو من الأسرار والحمولة الخام، وخطوة لتعطيل المشغّل وتسوية الأعمال المعلقة.
2. تحقّق من التكرار المتزامن والتعارض والمهلة الملتبسة وفشل العقدة عبر [عقد الحدث وعينات القبول](references/event-contract.md) وشغّل [فاحص التدفق](references/check_event_workflow.py):

```sh
python3 -B skills/workflow-automation/references/check_event_workflow.py
```

## 5. حدود الاستيراد والتسليم

- ابدأ من [خريطة المصادر](references/composition-map.md) ثم استخرج المقطع المطلوب عبر `agent_os_search`.
- عند تعارض الأذونات أو الحاجة لتفعيل حي طبّق [قرار التعارض](references/conflict-resolution.md).
- راجع [الإضافات المحلية](references/local-additions.md) لسد فجوات الحجز والتنقية والتدقيق الساكن.
- اربط كل قاعدة بمرجعها والتزام Git في [قفل المصادر](references/sources.lock.json).

## 6. أمثلة عربية / English

- **AR:** «صمّم معالج webhook للطلبات يمنع التكرار المتزامن ويعالج مهلة ما بعد الأثر مع فحص `check_event_workflow.py`».
- **AR (توقيع وإعادة):** «أضف التحقق من `webhook-signature` ونافذة الزمن مع عزل `tenant_id` في مفتاح الحجز».
- **EN:** “Design a retry-safe CloudEvents/Standard Webhooks workflow with atomic idempotency reservation and DLQ fallback.”
- **EN (Reconciliation):** “Handle post-side-effect unknown timeouts via deterministic target lookup and fencing barriers.”

## Merged Sources & Blind-Spots Added

| تقرير وأثر مصدر | الوصفة المدمجة وموقعها | الفجوة والقرار | شاهد التحقق |
|---|---|---|---|
| [الدفعة 7](../../.ai/skill-audit/batch-7-automation.md) · [workflow_db.py](https://github.com/Zie619/n8n-workflows/blob/main/workflow_db.py) · [import_workflows.py](https://github.com/Danitilahun/n8n-workflow-templates/blob/main/import_workflows.py#L21-L52) | [جرد المصدر والعقد](references/event-contract.md#جرد-المصدر-والعقد) يقرن البصمة بالنسخة والوجهات والصلاحيات وحالة المراجعة. | التحقق الشكلي يمرر عقدًا ذات أثر. يسبق التحقق الساكن أي تجربة منفردة مصرح بها. | [عقدة غير مجازة](references/event-contract.md#عينات-القبول) تُحجب قبل التنفيذ. |
| [الدفعة 7](../../.ai/skill-audit/batch-7-automation.md) · [معالجة أخطاء n8n](https://docs.n8n.io/build/flow-logic/handle-errors-gracefully.md) | [الحجز والتسوية](references/event-contract.md#الحجز-والتسوية) يثبت هوية الأثر قبل الوصول للوجهة ويعيد استخدام مفتاحها. | معالجة الخطأ وحدها لا تميّز المهلة قبل الأثر وبعده ولا تحجز التكرار المتزامن. | [عينة unittest محلية](references/check_event_workflow.py) تفحص التزامن والتعارض ومهلة بعد الأثر. |
| [الدفعة 4](../../.ai/skill-audit/batch-4-workflows.md) · [audit_workflows.py](https://github.com/oxbshw/Open-Workflow-Library/blob/main/tools/audit_workflows.py#L1619) | [الأدلة والإيقاف](references/event-contract.md#الأدلة-والإيقاف) تحفظ نوع النتيجة وموضعها. | أحرف النص المجاور قد تكشف بيانات خاصة، لذا تُحذف من سجل التسليم. | [مدخل سري اصطناعي](references/event-contract.md#عينات-القبول) يترك نوع التحذير ومسار الحقل فقط. |
