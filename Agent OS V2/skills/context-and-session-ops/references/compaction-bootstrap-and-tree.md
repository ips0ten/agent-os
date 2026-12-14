# اللقطة غير الفاقدة، تمهيد `superpowers`، والتشعب `/tree` وتكامل المضيف — `context-and-session-ops`

يُنفّذ [session_archive.py](../../../scripts/session_archive.py) دورة الضغط الآمنة للجلسات الطويلة بالتكامل مع [حزمة تسليم الجلسة](check_session_bundle.py) وضوابط [structured-memory](../../structured-memory/references/pinned-core-and-archive.md).

## 1. التشعب الشجري `/tree` وعزل الفروع

- ترتبط سجلات الجلسة شجرياً عبر `parent_id` داخل `(project_id, session_id, branch_id)` انطلاقاً من الفرع الافتراضي `main`.
- ينشئ `fork` فرعاً جديداً من أي عقدة `--from-entry` أو من رأس فرع قائم دون المساس بسلسلة الفرع الأب أو الفروع الشقيقة.
- يعرض `tree` البنية الشجرية كاملة (`/tree`) ويحدد رؤوس الفروع `[HEAD: ...]`، بينما يستعيد `path` المسار المرتب من الجذر إلى رأس الفرع فقط.

## 2. اللقطة غير الفاقدة لما قبل الضغط (`Lossless Pre-Compaction Snapshot`)

- قبل أي تلخيص أو ضغط لنافذة السياق، استدعِ `snapshot --consent` لحفظ لقطة كاملة تضم:
  1. قائمة كل سجلات مسار الفرع بترتيبها وتجزئة `payload_sha256` والطول الدقيق بالبايت (`total_raw_bytes`).
  2. بنود `Pinned Core` كاملة حرفياً دون ضغط أو حذف.
  3. ملخص الضغط الاختياري (`--summary`) مع التحقق الحتمي من بقاء 100% من `--anchor` ومؤشرات الاسترجاع (`--pointer`).
- تبقى كل السجلات الأصلية في الأرشيف؛ وتتحقق `restore-snapshot --raw` من `SHA-256` لكل كتلة وتعيد البايتات حرفياً (بما فيها `CRLF` و`UTF-8`).

## 3. تمهيد ما بعد الضغط (`Post-Compaction Bootstrap` على نمط `superpowers`)

- بعد حدوث ضغط السياق، استدعِ `bootstrap` لتوليد ملف تمهيد منظم يعيد توجيه الوكيل فوراً على نمط `superpowers`:
  1. **إعادة التوجيه الأساسي (`Core Orientation`):** التذكير باستدعاء `agent_os_context` (أو قراءة `AGENTS.md` و`ROUTING.md`)، وحصر المالك النشط، وعزل النصوص التاريخية كبيانات، وربط الإنجاز ببوابة التحقق.
  2. **حقن `Pinned Core` حرفياً:** جميع الثوابت النشطة كما هي دون تلخيص.
  3. **موضع الشجرة `/tree` ومؤشرات اللقطة:** الفرع الحالي، العقدة الرأس، الفروع الشقيقة، معرّف اللقطة، وأوامر CLI للاسترجاع والبحث `FTS5` والتحقق `verify`.
  4. **فصل اليقين:** حقول `confirmed` و`UNVERIFIED` و`next_action`.

## 4. تكامل المضيف بصدق (دون تعديل إعدادات المضيف)

وفق [تفعيل المضيف](../../../adapters/ACTIVATION.md) ومحولات [t3-omp](../../../adapters/t3-omp/adapter.json) و[t3-pi](../../../adapters/t3-pi/adapter.json):

- **الوضع الفعلي الحالي:** بوابة [agent_os_mcp.py](../../../scripts/agent_os_mcp.py) للقراءة فقط (`readOnlyHint: True`) لعرض المعرفة، ولا تحوي أدوات كتابة أو اعتراضاً تلقائياً لأحداث الضغط داخل المضيف.
- **ما لا يحدث تلقائياً (`live_verified: false`):** لا يراقب `session_archive.py` مضيفي T3 Code أو Pi أو OMP أو Codex في الخلفية، ولا يضيف hooks تلقائية إلى `~/.pi` أو `~/.omp` أو `~/.codex` أو `~/.claude`، ولا يغيّر أي إعداد مضيف.
- **مسار التشغيل الموثّق:** يتم التكامل عبر استدعاء CLI صريح من المشغّل أو المضيف عند طلب المستخدم مع تمرير `--consent` (`snapshot` قبل الضغط، `bootstrap` بعد الضغط، `tree`/`fork` للتشعب، `verify` للتحقق)، مع فحص المضيف غير المعدّل عبر [probe_hosts.py](../../../scripts/probe_hosts.py).

## 5. أوامر CLI مرجعية

```sh
python3 -B scripts/session_archive.py fork --project myproj --session s1 --new-branch exp-a --from-entry <entry_id> --consent
python3 -B scripts/session_archive.py tree --project myproj --session s1
python3 -B scripts/session_archive.py snapshot --project myproj --session s1 --branch exp-a --summary "مرجع v1.0" --anchor v1.0 --consent
python3 -B scripts/session_archive.py bootstrap --project myproj --session s1 --branch exp-a --next-action "تشغيل الاختبار"
```
