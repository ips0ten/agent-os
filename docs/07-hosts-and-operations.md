# 07 · التثبيت والمضيفون والتراجع

ثبّت الخادم على الجهاز الذي سيشغّل عملية MCP. في WSL والحاويات والعمل البعيد قد يختلف مجلد المستخدم ومسار Python عن الجهاز الذي يعرض المحادثة.

## معاينة دون تغيير إعدادات العملاء

على Linux استخدم Bash وPython 3.11+ وSQLite مع FTS5. يلزم Git للاستنساخ فقط إذا لم تكن لديك نسخة محلية. من جذر المستودع:

```bash
python3 -B -c 'import sqlite3; sqlite3.connect(":memory:").execute("CREATE VIRTUAL TABLE probe USING fts5(body)"); print("FTS5 OK")'
bash install.sh --preview
bash install.sh --stdio
```

يعرض `--preview` التغييرات المقترحة، ويطبع `--stdio` أمر الخادم ووسائطه للربط اليدوي. لا تلصق كائن JSON في الطرفية.

## اختر طريقة واحدة للربط

**تثبيت على مستوى المستخدم:** راجع وجهات المعاينة، بما فيها عملاء لم تفتحهم بعد. أغلق العملاء، ثم شغّل `bash install.sh` دون `sudo`. احتفظ بمسار `backup` ولا تشاركه؛ قد يحتوي بيانات إعداد حساسة. لا يثبّت المثبّت التطبيقات نفسها ولا يسجل دخولك إليها.

**ربط يدوي:** أضف خادم `stdio` باسم `agent-os-v2` في واجهة المضيف. انسخ `command` كملف تنفيذي وكل عنصر من `args` كوسيط مستقل. حافظ على المسافات في مسار `Agent OS V2`.

| المضيف | موضع الربط أو الفحص |
|---|---|
| Pi | `~/.pi/agent/mcp.json` ضمن `mcpServers`؛ راجع `pi mcp list` إن توفر. |
| OMP | `~/.omp/agent/mcp.json` ضمن `mcpServers`؛ تأكد أن الجلسة تستعمل ملف التعريف نفسه. |
| T3 Code | من Settings → MCP أضف بيانات `--stdio` وفعّل الخادم للمشروع المناسب. لا يكفي وجوده في إعدادات Pi. |
| Antigravity CLI | `~/.gemini/config/mcp_config.json` ضمن `mcpServers`؛ افحص `agy mcp list` إن توفر. لا تفترض أن تطبيق سطح المكتب يقرأ الملف نفسه. |

## اختبار فعلي من جلسة جديدة

1. وافق على الثقة المحلية بعد مراجعة الأمر. تأكد أن المضيف يسرد أدوات الخادم.
2. اطلب `agent_os_context(purpose="فحص اتصال المضيف")` وتحقق من `routes` و`revision`.
3. اطلب `agent_os_read(key="software-delivery", purpose="مطابقة غلاف المالك")` وافحص `sha256`. قارنها عند الحاجة بنتيجة `sha256sum 'Agent OS V2/skills/software-delivery/SKILL.md'` من جذر المستودع.
4. اطلب `agent_os_telemetry(view="receipt")` وسجّل ما ظهر فعلًا. نجاح أمر الخادم، وظهور أدواته، وعرض بطاقة أصلية داخل العميل ثلاثة اختبارات منفصلة.

## تشخيص وتراجع

- **الخادم غائب:** قارن أمر العميل بنتيجة `--stdio` على الجهاز نفسه، وافحص الصلاحيات ومسار Python واسم الخادم المكرر. أعد فتح الجلسة بعد التصحيح.
- **الواجهة قديمة:** افحص مسار النسخة التي يشغّلها العميل وأعد تحميل الاتصال. لا تستنتج من الإعداد وحده أن الأدوات الجديدة متاحة.
- **تثبيت جزئي أو نقل المجلد:** أغلق العملاء ثم شغّل `bash install.sh --rollback PATH` بعد استبدال `PATH` بمجلد النسخة الاحتياطية المطبوع. ابدأ بأحدث تثبيت. قارن الإعدادات التي تغيّرت لاحقًا يدويًا بدل الكتابة فوقها. للربط اليدوي عطّل الإدخال الذي أضفته في المضيف نفسه.

[الرئيسية](../README.md) · [عقد أدوات MCP](05-observability-and-mcp.md)

## التشغيل والقياس من جذر المستودع

```bash
python3 -B scripts/sync_docs.py
python3 -B 'Agent OS V2/scripts/check.py' --check-docs
python3 -B 'Agent OS V2/scripts/check.py' --check-hosts
python3 -B 'Agent OS V2/adapters/inline/install.py' preview
python3 -B 'Agent OS V2/adapters/inline/install.py' apply
xdg-open docs-site/index.html
```

يولّد الأمر الأول المرفقات والجداول والموقع. يفشل `--check-docs` عند التقادم دون الكتابة. للتحديث المستمر أثناء التحرير شغّل `python3 -B scripts/sync_docs.py --watch` وأوقفه بـ Ctrl+C. لا تفعّل GitHub Pages لمستودع خاص دون تدقيق حقوق المصادر.

يفحص `--check-hosts` العميلين Pi وOMP وتسجيل `agy` وأوامر stdio الثلاثة على الجهاز. في T3 Code راجع `agent-os-v2` من إعدادات MCP، أعد فتح الجلسة بعد تغيير المخطط، ثم قارن `routes` و`documents` و`local_tools` في `agent_os_context`. لا يكفي فحص العقد المحمول لإثبات عمل واجهة المضيف. للتراجع عن العرض شغّل `python3 -B 'Agent OS V2/adapters/inline/install.py' rollback`؛ تراجع MCP منفصل.
