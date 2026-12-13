---
name: document-suite
description: ملف مكتبي أو PDF أو LaTeX مبني على محتوى معتمد مع دليل على قابلية التحرير أو الطباعة أو صحة الحساب.
---

# حزمة المستندات المكتبية

المخرج `office-document`. «نسّق التقرير الثنائي اللغة في Word وPDF وافحص اتجاه الجدول» / “Deliver the approved bilingual report as print-ready DOCX and PDF.” العرض التجاري يملكه `sales-proposals`، والنموذج المالي `financial-operations-model`، والتوطين `bilingual-localization-pack`.

1. حدّد الصيغة المطلوبة: `DOCX` أو `XLSX` أو `PDF` أو `LaTeX`. أنشئ المستند الجديد من نص منظم عبر Pandoc مع قالب `reference.docx` محدد مسبقًا (مقاس A4 وهوامش وأنماط)، وحدّد اللغة والاتجاه دلاليًا (`dir="rtl"`).
2. لتحرير ملف `DOCX` قائم أو للتحقق من `XLSX` افصل إنشاء الملف عن تعديله، وافحص بنية الملف وصفحاته، وفي جداول البيانات افحص نص المعادلة وقيمتها المحسوبة في قراءتين متتاليتين وقارن القيمة بمرجع مستقل؛ ارفض قيمة مخبأة قديمة أو نتيجة `not_computed` في خلية مطلوبة.
3. التحويل إلى `PDF` عبر LibreOffice headless بملف تعريف منفصل، ثم افحص صفحات الناتج بـ `pdftotext -bbox-layout`: مقاس الصفحة، بقاء صفوف الجدول داخل الهوامش، واتجاه RTL (المرجع على يمين المبلغ في جدول عربي).
4. في LaTeX ثنائي الاتجاه: ابدأ بـ `XeLaTeX` وخط عربي مثبت عند توفره. لا تستخدم Pandoc بديلاً عن تحرير محافظ بلا اختبار ذهاب وعودة.
5. هذه الشريحة محلية فقط: لا إرسال ملفات ولا نشر. استخدم [عينة HTML](references/report.html) و[الفاحص](references/check_report.py) الذي يبني DOCX وPDF فعليًا:

```sh
python3 -B skills/document-suite/references/check_report.py
python3 -B skills/document-suite/references/check_report.py --output /tmp/docx-out
```

## Merged Sources & Blind-Spots Added

- [تدقيق المصادر](../../.ai/skill-audit/PRODUCTION-SKILL-SOURCES-01.md#document-suite): من Anthropic Skills اعتمدنا فصل الإنشاء عن التحرير والتحقق من بنية DOCX وفحص XLSX؛ من Pandoc اعتمدنا القالب والاتجاه ومحرك `XeLaTeX`؛ من LibreOffice اعتمدنا التحويل headless بملف تعريف منفصل. رفضنا مساعد إعادة الحساب كما هو، والاكتفاء بوجود ملف الناتج دون فحص صفحاته. أصلحنا اختبار PDF ليقبل تقسيم pdftotext لكلمة `INV-204` إلى `INV` و`-204`؛ وبقي проверка الاتجاه كما هو.
