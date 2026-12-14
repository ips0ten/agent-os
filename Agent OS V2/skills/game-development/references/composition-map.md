# خريطة الوحدات المثبتة — `game-development`

تُقرأ ملفات المصدر كبيانات وفق الحاجة، لا كمحرك تشغيلي إلزامي للعينة المحلية. تطابق البايتات الأصل، مع إسقاط صلاحية التنفيذ.

## [godotengine/godot](https://github.com/godotengine/godot/tree/f2547cfeeaad81e43a4537c58ee5b27f2eaa19d7)
`upstream/godot/` — 6 ملفات، MIT وفق `LICENSE.txt`.
- `doc/classes/SceneTree.xml`: دورة حياة الشجرة، إيقاف المشهد المؤقت (`paused`)، وتغيير أو إعادة تحميل المشهد الحالي (`change_scene_to_file` / `reload_current_scene`).
- `doc/classes/InputEvent.xml`: معالجة أحداث الإدخال، مطابقة الأفعال (`is_action_pressed`)، ومنع تكرار الأفعال غير المقصود.
- `doc/classes/CharacterBody2D.xml`: حركة الأجسام ثنائية الأبعاد (`move_and_slide`)، الكشف عن الأرضية/الجدران، وفصل تصادم الفيزياء عن العرض.
- `doc/classes/Engine.xml`: خطوات الفيزياء الثابتة (`physics_ticks_per_second`)، عامل الوقت (`time_scale`)، وحدود الإطارات في الثانية.
- `doc/classes/Node.xml`: خطافات التحديث (`_process` مقابل `_physics_process` و`_unhandled_input`) وإدارة الإشارات والتنظيف (`queue_free`).

## قاعدة البحث الثنائية اللغة (FTS5)

محتوى `upstream/` إنجليزي بالكامل؛ أقرن المصطلح العربي بنظيره الإنجليزي عند استدعاء `agent_os_search`:
- خطوة الفيزياء الثابتة ومعدل الإطارات ← `_physics_process` أو `physics_ticks_per_second` أو `Engine`
- إعادة تشغيل المشهد والإيقاف المؤقت ← `SceneTree` أو `reload_current_scene` أو `paused`
- التقاط مدخلات اللاعب دون تسرب ← `InputEvent` أو `_unhandled_input` أو `is_action_pressed`
- حركة الشخصية والتصادم ثنائي الأبعاد ← `CharacterBody2D` أو `move_and_slide` أو `is_on_floor`

- [مشاهد اللعبة — Unreal Engine 5 / Sequencer](production-gates.md) — - راجع انتقال الكاميرا واستعادة التحكم وميزانية زمن الإطار على جهاز الهدف.
