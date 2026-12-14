# Project State

- **Current Phase:** مزامنة المصدر المركزي مع GitHub
- **Last Updated:** 2026-12-12
- **Active Blocker:** None

## Completed
- [x] Initialized `.ai/` memory
- [x] Added root `AGENTS.md` gateway (Arabic output, roles, hard rules)
- [x] Linked global skills in `~/.agents/skills`, `~/.claude/skills`, `~/.codex/skills`
- [x] Archived legacy skills under `legacy/` with per-project activation script
- [x] `scripts/doctor.sh .` passes with 0 warnings
- [x] إصلاح `~/agent-os` لفتح المستودع الرسمي من مساحة العمل.
- [x] ربط `~/.codex/AGENTS.md` ببوابة المستودع والتحقق من روابط المهارات التسع.
- [x] تسجيل الأدوار الستة في `~/.codex/agents` بواسطة `scripts/sync-codex.sh`.

- [x] رفع المصدر إلى المستودع الخاص `ips0ten/agent-os` والتحقق من تطابق أول commit على `main`.
- [x] اختبار إنشاء commit محلي في مستودع مؤقت مع رفض مفتاح خاص واحترام الملفات المرحّلة يدويًا.

- [x] تثبيت MCP عبر `bash install.sh` على Linux دون بيئة المالك. اختبر `bash scripts/test-portable-install.sh` نسخة Git نظيفة وثمانية أوامر عميل وأربعة روابط والتكرار والتراجع، وليس تشغيل كل تطبيق فعليًا.

- [x] اختبار التثبيت من نسخة Git نظيفة بعد إضافة Cursor وWindsurf وVS Code؛ 11 إعدادًا و4 روابط وتراجع ناجح. توثيق بست لغات وفحص 66 رابطًا محليًا وSVG وZIP. اختُبر استثناء الذاكرة والملفات الجديدة من الإضافة التلقائية.

- [x] تقديم قيمة النظام قبل الربط في الأدلة الستة، مع ثلاثة مخططات ودليل عملي للتسليم ودراسة السوق. طابقت بصمات المقتطفات الـ2045 النصوص المخزنة، ولا يثبت ذلك صحة الاستنتاجات.

- [x] توضيح دور الخبرة العملية وتحليل منهجيات الشركات وممارسات المهندسين ومراجعة أبحاث الذكاء الاصطناعي ووكلائه في اختيار المهارات وبنائها بالأدلة الستة.

- [x] أضيف مختبر إنتاج إبداعي تجريبي في `Agent OS V2/benchmarks/creative/` ومراجع للإخراج وما بعد الإنتاج والأدوات. لا اعتماد فني قبل المراجعة البشرية. تفاصيل المرحلة في `Agent OS V2/.ai/STATE.md`.

- بحث فقط: `Agent OS V2/.ai/skill-audit/CREATIVE-QUALITY-PLAN.md` يحلّ محل طلب تنزيل Blender كخطوة تالية. المطلوب خطة جودة، لا إنتاج فيديو أو تفعيل أدوات.

- نُفذت ترقيات الجودة على فروع مراجعة منفصلة: الإدراك الأصلي، والإخراج البصري، والأداء العربي، ومقارنة الجودة دون خلطها بالتكلفة. لا تفعيل لمولّد أو اعتماد جمالي من الاختبارات البرمجية.

- Wave 5B: توحيد توليد الموقع في `docs/` عبر `scripts/sync_docs.py`، وتحديد ESM داخل `adapters/inline/`. اختُبر التنقل والبحث والتصفية في Chrome من الملفات وعلى `/agent-os/`، مع فصل محاكاة الإيصال عن القياسات الحقيقية. التراجع بعكس التزام الدمج.

- Wave 5C: هوية تين ومشهد Canvas ومحاكاة أربعة مسارات وكتالوج بإحصاءات من الملفات المفهرسة. تُقرأ القيم المرجعية الموردة من `docs/telemetry.json` لا من قياس الجهاز. اختُبرت اللغتان والمظهران والمقاسان في Chrome. اختبارات العرض `scripts/test-docs-site.mjs` والحركة `scripts/test-docs-motion.mjs`؛ حدّ المتصفح الافتراضي 30 إطارًا/ث حتى في صفحة فارغة. بقي فشل بصمة المقارنة التاريخية الموثّق في `Agent OS V2/tests/legacy-rag/README.md` خارج مسار القبول. التراجع بعكس التزام الدمج.

## Next Concrete Step
1. Keep `AGENTS.md` under 150 lines and re-run `scripts/doctor.sh .` after any edit to agents or skills.
