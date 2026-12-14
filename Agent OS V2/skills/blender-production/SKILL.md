---
name: blender-production
description: إعداد لقطة Blender وتسليم رندر محدد الكاميرا والإضاءة واللون مع أصل قابل لإعادة الاستخدام.
---

# لقطة Blender

لمطابقة صورة أو ضوء مرجعي اعزل [المنظور والخامة والتركيز](references/look-match.md). للتصوير الدرامي راجع [دافع الضوء ومكان الكاميرا](../../playbooks/creative-direction.md)، ولتبادل الأصول [فحص اللون والخامات](../../playbooks/creative-tools.md).

المخرج `rendered-shot`. مثل «أخرج لقطة منتج بإضاءة جانبية» و«Render a calibrated product shot in Blender». إذا كان التسليم مشهدًا تفاعليًا داخل المتصفح فالمالك [web-3d](../web-3d/SKILL.md).

1. اختر مرجعًا بصريًا، وثبّت رقم اللقطة والمنصة ونسبة الأبعاد وحجم الصورة وFPS ومجال الإطارات وإصدار Blender. سجّل مصدر كل أصل وحق استخدامه، واحتفظ بالمدخل الأصلي.
2. طابق الكادر في blockout ثم راجع المقياس والمحاور والهندسة المفتوحة المقصودة وnormals وUV قبل الخامات. افحص المرآة والحواف والصور المفقودة وحدود المضلعات وحجم الصور حسب الوجهة.
3. ثبّت الكاميرا والإضاءة، واختر view transform للّقطة. احفظ الماستر scene-linear في OpenEXR. طبّق تحويل العرض مرة واحدة على نسخة المراجعة. افحص عينات الظلال والإضاءة مقارنة بالمرجع، ثم راجع اللقطة من الكاميرا وزاوية ثانية تكشف عيوب الأصل.
4. سلّم الرندر وإعداداته ونسخة العمل وبيان الأصول. أعد استيراد التصدير في الوجهة وقارن المقياس والخامات والكادر. ميّز دليل Blender الفعلي من [مرجع الإسقاط المحلي](references/shot.md).

## قيد تنفيذ Blender

اتبع قيد Blender في [الخطة الرئيسية، السطر 111](../../.ai/skill-audit/MASTER-PLAN.md). عند الحاجة إلى كود، راجع محتوى `reviewed_script.py` المحلي ثم احصل على موافقة صريحة على تلك النسخة ومجلد العمل والمدخلات والمخرجات المحددة. من المجلد المتفق عليه فقط استخدم `blender --background --python reviewed_script.py`. اكتب إلى نسخة عمل أو ملفات إخراج معروفة. إذا تغير النطاق أو السكربت فتوقف واطلب موافقة جديدة. يُستبعد `mcp-for-blender` المفتوح وتشغيل Python عن بعد أو عبر socket. لا تتطلب العينة Blender.

## Merged Sources & Blind-Spots Added

| تقرير وأثر مصدر | الوصفة المدمجة وموقعها | الفجوة والقرار | شاهد التحقق |
|---|---|---|---|
| [الدفعة 5](../../.ai/skill-audit/batch-5-production.md) · [blender-asset-qa](https://github.com/el4cteo/blender-skills/blob/main/skills/blender-asset-qa/SKILL.md) · [دليل المراحل](https://github.com/arjun988/blender-skills/blob/main/SKILLS_GUIDE.md) | الكادر قبل تفاصيل الشبكة، ثم الخامات والرندر وفحص التصدير في الخطوات 2–4. | نجاح التصدير لا يكشف تغيّر المقياس أو اتجاه الكاميرا. استُبعد المثبّت وافتراض MCP. | [فاحص إطار الثني](references/inspect_shot.py) يقارن رؤوس الأصل المسقطة بحدود مثلثات [مرجع العرض](references/bend-preview.svg). |
| [الدفعة 8](../../.ai/skill-audit/batch-8-universal-discovery.md) · [Blender 4.5 LTS: Color Management](https://docs.blender.org/manual/en/4.5/render/color_management.html) | فصل الماستر scene-linear عن نسخة العرض في الخطوة 3 و[وصفة اللون](references/shot.md). | أرقام اللون الخطي ليست قيم شاشة sRGB. تحقق من التحويل بدل مقارنة قيم من فضاءين. | يحوّل الفاحص لون مادة الأصل الخطي إلى لون العرض الفعلي في SVG؛ لا يختبر AgX. |
| [الدفعة 5](../../.ai/skill-audit/batch-5-production.md) · [نقطة تنفيذ Python في addon.py](https://github.com/ahujasid/mcp-for-blender/blob/main/addon.py) | قيد التنفيذ أعلاه يربط الموافقة بملف ومدخلات ومخرجات محددة. | المشغل المفتوح خارج النطاق. اقتُبس عقد العمل المحدود فقط. | يقرأ فاحص اللقطة ملفين محليين دون اتصال بـBlender. |
