# خريطة التركيب وحقوق النقل

الملف الكامل هو وحدة القراءة. اختر المسار من الغلاف؛ لا تُحمّل بقية الملفات إلا عند الحاجة. الروابط النسبية في الوثائق الأصلية تتبع شجرة الناشر أو مولّد موقعه وليست إحالات محلية مضمونة.

## [mrdoob/three.js](https://github.com/mrdoob/three.js/tree/61de141e9c36721b1a339eb497f3b9f6a9d68bdb)
المجلد `upstream/three/` · MIT · 10 ملفًا بحالة المصدر دون تعديل.
تُحفظ البصمات في `sources.lock.json`. الأمثلة أو أوامر التثبيت الواردة في النص للقراءة فقط.

## [KhronosGroup/glTF](https://github.com/KhronosGroup/glTF/tree/5fee79829eb718a9a62c5913de82ef0b02f81f05)
المجلد `upstream/gltf/` · CC-BY-4.0 · 47 ملفًا بحالة المصدر دون تعديل.
تُحفظ البصمات في `sources.lock.json`. الأمثلة أو أوامر التثبيت الواردة في النص للقراءة فقط.

حقوق glTF 2.0 لـ The Khronos Group Inc.؛ النص والمخططات والأشكال الأصلية بلا تعديل. ملفا PropertiesReference وJsonSchemaReference مخرجان مولّدان لا ينشرهما هذا الالتزام؛ راجع ملفات schema الأصلية أو النسخة المنشورة على https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html .

## قاعدة البحث الثنائي اللغة (FTS5)

محتوى `upstream/` إنجليزي بالكامل؛ عند البحث عبر FTS5 أو فحص المراجع أقرن المصطلح العربي بنظيره الإنجليزي الدقيق أو اسم الصنف/المخطط لتجنب نتائج فارغة، ثم طابق النص الأصلي:
- عارض المشهد وتحميل glTF وفك الضغط ← `WebGLRenderer` أو `GLTFLoader` أو `DRACOLoader` أو `KTX2Loader`
- خامات PBR والمعادن والخشونة والبيئة ← `MeshStandardMaterial` أو `MeshPhysicalMaterial` أو `pbrMetallicRoughness` أو `PMREMGenerator`
- نموذج كائن glTF ومخططات الكائنات ← `ObjectModel` أو `glTF.schema.json`
- قنوات الحركة والجلد والرسوميات المتحركة ← `AnimationMixer` أو `animation.schema.json` أو `skin.schema.json`

- [رندر الويب — Three.js WebGPU + TSL + HDRI](production-gates.md) — - افحص WebGPU فعلًا وثبّت الزمن واللون قبل دمج المشهد في Remotion.
