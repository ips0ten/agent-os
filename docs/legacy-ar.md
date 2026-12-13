# Agent OS — دليل الإصدار السابق

يشرح [الدليل الحالي](ar.md) كيف ترجمنا تحليل منهجيات الشركات الكبرى وممارسات المهندسين، و[إرشادات Anthropic المنشورة](https://www.anthropic.com/engineering/building-effective-agents)، وأبحاث الذكاء الاصطناعي ووكلائه إلى مهارات ومسارات عمل محمولة. نحتفظ بالنص التالي للرجوع إلى إعدادات الإصدار السابق.

منظومة خفيفة ومحمولة لإدارة وكلاء الذكاء الاصطناعي وفق منهجية مهندسي أنثروبيك، مبنية على معيار **Agent Skills (`SKILL.md`)** وملف **`AGENTS.md`** القياسي لتعمل على **OpenCode** و**OpenBot** و**Claude Code** و**Codex** و**Cursor** و**Gemini CLI** بدون ارتباط ببرنامج واحد.

## تثبيت MCP والتخصيص المشترك على Linux

بعد استنساخ المستودع أو فك ZIP في مجلد دائم، افتح الطرفية داخله وشغّل:

```bash
bash install.sh
```

يلزم Bash وPython 3.11 أو أحدث فقط. أعد تشغيل العملاء ووافق على الخادم المحلي عند طلب الثقة. جرّب: «استدعِ `agent_os_context` وأخبرني بعدد المهارات». لا يُثبّت السكربت التطبيقات نفسها. يضيف `agent-os-v2` إلى إعدادات Pi وOMP وCodex وClaude Code وClaude Desktop وOpenCode v2 وAntigravity CLI وGemini CLI حتى قبل تشغيلها، ويربط بوابة المهارات في `.agents` و`.claude` و`.codex` وOpenCode. يتوقف عند تعارض اسم الخادم، ويتخطى ملفات إعدادات العملاء الرمزية. يحتاج T3 Code إلى تسجيل مستقل من إعدادات MCP: استخدم نفس `command` و`args` من `~/.pi/agent/mcp.json`.

للمعاينة استخدم `bash install.sh --preview`. للتراجع استخدم `bash install.sh --rollback PATH` مع مسار `backup` المطبوع أثناء التثبيت. لا يُستبدل ملف تغيّر بعد التثبيت. احتفظ بالمجلد في مكانه. تعديلات المصدر تظهر للعملاء عند الطلب التالي، لكن استدعاء الأدوات يخضع للمضيف. لتحديث نسخة Git راجع التغييرات ثم استخدم `git pull --ff-only` من داخلها. لا يُفعَّل رفع تلقائي لحساب المالك ولا تُنقل حساباته. البحث النصي مضمّن؛ البحث الدلالي يحتاج إعداد Ollama وفهرس LightRAG محليين بصورة مستقلة.

## الهيكل

```text
agent-os/
├── agents/          # البوتات الـ 6 (Orchestrator, Scout, Builder, Verifier, Growth, Optimizer)
├── skills/          # 7 مهارات منهجية مركّزة بصيغة SKILL.md
├── templates/       # قوالب AGENTS.md، ذاكرة المشروع .ai/، القواعد محددة النطاق، وقالب الـ Hooks
└── scripts/         # init-project.sh, link-global-skills.sh, meta-audit-hook.sh, doctor.sh
```

## التشغيل في 3 خطوات

1. فك الضغط وانقل المجلد إلى مسار ثابت:
   ```bash
   mv agent-os ~/agent-os
   chmod +x ~/agent-os/scripts/*.sh
   ```
2. اربط المهارات عالمياً مع برامج الوكلاء لديك وافحص صحة المنظومة:
   ```bash
   ~/agent-os/scripts/link-global-skills.sh
   ~/agent-os/scripts/doctor.sh
   ```
3. عند بدء أي مشروع جديد، نفّذ داخل مجلد المشروع:
   ```bash
   ~/agent-os/scripts/init-project.sh .
   ```
   سيُنشئ السكريبت تلقائياً `.ai/` (بما فيه `rules/`)، وملف `AGENTS.md`، ورابط `CLAUDE.md`.

## التفعيل في Codex

يشير `~/.codex/AGENTS.md` في هذا الإعداد إلى بوابة المستودع عبر `~/agent-os/AGENTS.md`. تسجّل المزامنة الأدوار من `agents/*.md` في مجلد `agents/` داخل إعدادات Codex العامة. نفّذها عند تعديل تعريفات الأدوار.

```bash
bash ~/agent-os/scripts/sync-codex.sh
```

مثال لطلب دور في Codex «كلّف `scout` بفحص بنية المشروع، ثم كلّف `verifier` بمراجعة النتائج».

## التفعيل في OpenCode

```bash
~/agent-os/scripts/sync-opencode.sh
```

يولّد هذا الأمر وكلاء OpenCode الستة في `~/.config/opencode/agents/` (Orchestrator رئيسياً، والباقي مساعدين)، ويقرأ OpenCode المهارات مباشرة من `~/agent-os/skills` عبر `skills` في `opencode.json`. المهارات القديمة محفوظة في `legacy/` ويمكن تفعيلها لمشروع متخصص فقط:

```bash
~/agent-os/scripts/use-legacy-skill.sh --list
~/agent-os/scripts/use-legacy-skill.sh 3d-animator /path/to/project
```

## الاستخدام داخل OpenBot وClaude Code

- **في OpenBot:** ملفات `agents/*.md` تحدد الأدوار والقواعد، لكن إعدادات النماذج الفعلية تُدار لكل وكيل من OpenBot ولا تُضبط تلقائياً بهذا المستودع. استخدم النموذج القوي المهيأ لـ `Orchestrator` للتخطيط، ثم بعد موافقة المستخدم فوّض التنفيذ إلى `Builder` مضبوط على نموذج اقتصادي مناسب للكود؛ استخدم نماذج مجانية مناسبة للبحث والمهام الروتينية لـ `Scout` و`Growth`، واحصر `Verifier` والنماذج القوية في المراجعات الحرجة. توجيه `Abacus RouteLLM` يختار نموذجاً لكل طلب عند تعيينه، لكنه لا يبدّل تلقائياً بين مراحل التخطيط والتنفيذ داخل الوكيل؛ والـ backup يعمل عند الفشل أو حدود الاستخدام فقط. ابدأ بالأقل كلفة الملائم، وصعّد عند التعقيد أو بعد فشلين موثقين، وتحقق من الأسعار والاستهلاك في الحساب قبل افتراض أن نموذجاً بعينه أرخص.
- **الـ Hooks الحتمية:** انسخ `templates/hooks/claude-settings.json` إلى `.claude/settings.json` في مشروعك لتفعيل حماية الأسرار وبوابة التحقق وراصد التطوير الذاتي (`meta-audit-hook.sh`) تلقائياً.
- **التطوير الذاتي:** كلما رصد `meta-audit-hook.sh` تكراراً في `.ai/DECISIONS.md`، يرسل لك `Optimizer` اقتراحاً مختصراً (المشكلة + الحل + الفائدة) ولا ينفذ شيئاً إلا بعد موافقتك.
