---
name: web-3d
description: تسليم مشهد ثلاثي الأبعاد تفاعلي للمتصفح مع ميزانية رسم، وإدارة موارد GPU، وبديل عند غياب WebGL.
composition: upstream-first
---

# مشهد ثلاثي الأبعاد للويب

للعالم القابل للتجول ابدأ من [مقياس المكان والضوء ومسار الزائر](references/place-and-camera.md). لا يلزم مسار جولة لعارض أصل منفرد.

المخرج `web-scene`. مثل «اعرض نموذج المنتج تفاعليًا على الويب» و«Deliver an interactive 3D web scene with a static fallback». إذا كان المطلوب صورة نهائية من كاميرا ثابتة فالمالك [blender-production](../blender-production/SKILL.md).

1. حدّد الجهاز والمتصفح ومقاس العرض وDPR وسلوك التفاعل. اتفق على ميزانية نقل الأصل وحجم الخامات ونداءات الرسم وزمن الإطار تحت الحركة. حدّد المصير عند فشل WebGL أو انقطاع التحميل.
2. افحص عدد المثلثات والخامات والترميزات وحقوق الأصل. جرّب الاستيراد في العارض نفسه، وراجع الاتجاه والمقياس واللون. افصل ميزانية التنزيل المضغوط عن ذاكرة GPU بعد فك الخامة. تحقق من دعم أي decoder قبل طلب أصل مضغوط.
3. أعد استخدام الـgeometry والمادة عند تكرار الأصل. ارسم عند تغير المدخل أو الكاميرا، وخلال الحركة فقط. افصل المستمعات وحرّر buffers وtextures والمواد التي تملكها عند تبديل المشهد. لا تحرّر موردًا ما زال مشهد آخر يستخدمه.
4. نفّذ [وصفة القياس](references/budget.md) على الجهاز المستهدف قبل التغيير وبعده مع التفاعل نفسه. سلّم المشهد وعينة قابلة للفتح محليًا وصورة بديلة ومصدر الأرقام وحدودها. لا تُعلن FPS من عدد المثلثات.

## اختيار مسار العرض

- حدّد المهمة: دوران منتج، فحص جزء، تشغيل مقطع، أم جولة تفاعلية.
- إن لم تتغير المعلومة بالتفاعل فقارن كلفة العرض الحي بصورة أو فيديو.
- اجعل البديل الساكن متاحًا من البداية حتى ينجح إنشاء السياق وأول رسم مفيد.
- اختبر توافق المتصفح والجهاز مع إصدار [WebGLRenderer](references/upstream/three/docs/pages/WebGLRenderer.html.md) المستعمل.
- لا تفترض أن توثيق فرع أحدث يطابق توقيع الدوال في lockfile المشروع.
- عرّف حدًا لحجم النقل وزمن أول حركة وذاكرة الخامات قبل اختيار الضغط.

## تدقيق الأصل

- استخدم `references/upstream/gltf/specification/2.0/Specification.adoc` مرجعًا لعقد glTF 2.0.
- راجع [نموذج كائن أصل glTF](references/upstream/gltf/specification/2.0/ObjectModel.adoc) عند التحقق من بنية الكائنات والعلاقات ومؤشرات الخصائص في JSON.
- ابدأ من [مخطط الجذر](references/upstream/gltf/specification/2.0/schema/glTF.schema.json) ثم اتبع الفهارس إلى المشهد الفعلي.
- افحص الامتدادات المطلوبة قبل التحميل؛ لا تعرض مادة مختلفة بصمت عند غياب دعم إلزامي.
- اربط [GLTFLoader](references/upstream/three/docs/pages/GLTFLoader.html.md) بمدير تحميل يقيّد الموارد التابعة كما يقيّد الملف الرئيسي.
- استخدم [DRACOLoader](references/upstream/three/docs/pages/DRACOLoader.html.md) فقط إذا تطلب الأصل فك ضغط الهندسة.
- راجع [KTX2Loader](references/upstream/three/docs/pages/KTX2Loader.html.md) لمواءمة صيغ الخامات مع العتاد الفعلي.
- اختبر ملفًا ناقص المورد وآخر بامتداد غير مدعوم وخطأ فك ضغط مستقلًا.
- عاين أصلًا بطول متر واتجاه معروف قبل تغيير تطبيع الكاميرا.

## المادة والحركة

- راجع [عقد المعدن والخشونة](references/upstream/gltf/specification/2.0/schema/material.pbrMetallicRoughness.schema.json) عند اختلاف القنوات.
- اجعل [MeshStandardMaterial](references/upstream/three/docs/pages/MeshStandardMaterial.html.md) أساس مقارنة المادة العادية.
- لا تستخدم [MeshPhysicalMaterial](references/upstream/three/docs/pages/MeshPhysicalMaterial.html.md) إلا لخاصية مطلوبة مثل طبقة الطلاء أو النفاذية.
- افحص [Texture](references/upstream/three/docs/pages/Texture.html.md) عند اختلاف اتجاه UV أو مرشح التصغير.
- استعمل [PMREMGenerator](references/upstream/three/docs/pages/PMREMGenerator.html.md) لتهيئة الانعكاس الخشن دون تكرار معالجة البيئة.
- راجع [الجلد](references/upstream/gltf/specification/2.0/schema/skin.schema.json) قبل إلقاء اللوم على أوزان الشخصية.
- طابق [قنوات الحركة](references/upstream/gltf/specification/2.0/schema/animation.schema.json) مع العقد المستهدفة.
- شغّل [AnimationMixer](references/upstream/three/docs/pages/AnimationMixer.html.md) بزمن ثوانٍ واضح وافحص العودة من تبويب خامل.

## فحص دورة الحياة

- قارن التحميل البارد والدافئ وافصل زمن النقل عن فك الضغط وتحضير shader.
- قِس زمن الإطار أثناء السحب عند درجتي DPR لا في وضع السكون فقط.
- اختبر تغيير المقاس والاتجاه مع ثبات موضع الهدف المختار.
- عند استبدال الأصل تجاهل أي تحميل قديم يكتمل متأخرًا وحرر موارده غير المشتركة.
- أوقف التحديثات حين يخرج العارض من الشاشة ما لم تتطلب المهمة مزامنة زمنية.
- اختبر فقد السياق واستعادته أو الانتقال إلى بديل قابل للاستخدام باللوحة.
- كرر الدخول والخروج وسجّل اتجاه عدادات الموارد بعد استقرار التحميل.
- سلّم نسخة الجهاز والنظام والعارض ولقطة مرجعية ونتائج البديل كلًا على حدة.

## حدود الاستيراد والتسليم

- ابدأ من [خريطة المصادر](references/composition-map.md) وحدّد الوثيقة التي تغيّر القرار الحالي فقط.
- اقرأ بقية صفحات الوثيقة عبر `next_offset` عند الحاجة، ولا تستنتج شروطًا من أول صفحة وحدها.
- عند تعارض الأدوات أو الأذونات طبّق [قرار التعارض](references/conflict-resolution.md) قبل أي إجراء.
- استعمل [وصفة التطبيق المحلية](references/local-additions.md) لاختبار الفجوات التي لا تغطيها الأمثلة الأصلية.
- اربط القرار بمسار الملف وإصداره من [قفل المصادر](references/sources.lock.json)، لا باسم المستودع وحده.
- ميّز بين القياس المأخوذ من المخرج وهدف الاختبار الذي لم يُنفذ بعد.

## رندر الويب — Three.js WebGPU + TSL + HDRI
- افحص WebGPU فعلًا وثبّت الزمن واللون قبل دمج المشهد في Remotion.
- طبّق [ رندر الويب — Three.js WebGPU + TSL + HDRI ](references/production-gates.md) وسجّل الدليل والقيود قبل القبول.

## Merged Sources & Blind-Spots Added

| تقرير وأثر مصدر | الوصفة المدمجة وموقعها | الفجوة والقرار | شاهد التحقق |
|---|---|---|---|
| [الدفعة 5](../../.ai/skill-audit/batch-5-production.md) · [three-best-practices](https://github.com/emalorenzo/three-agent-skills/blob/main/skills/three-best-practices/SKILL.md) | يطبّق [العارض](references/viewer.js) الرسم عند الطلب، ويرفع مواضع الرؤوس وفهارسها فقط، ويحذف الموارد عند الإغلاق. | لا نستخدم مثبّت npx أو نسبة تحسّن عامة. اختبر بطاقة ضعيفة وفقد السياق مع بديل مفهوم. | [صفحة WebGL محلية](references/scene.html) تقرأ [أصل الشخصية](../character-pipeline/references/hinge.gltf) وتعرض عدد الرسمات. عند التعذر تبقى [صورة مرجعية](../blender-production/references/bend-preview.svg). |
