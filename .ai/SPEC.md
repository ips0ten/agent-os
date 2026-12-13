# Project Specification

## 1. Goal
منظومة وكلاء محمولة واحدة (`~/agent-os`) تكون التخصيص الافتراضي لكل جلسة على هذا الجهاز، تعمل على OpenCode وOpenBot وClaude Code وCodex دون ارتباط ببرنامج واحد.

## 2. In Scope
- ستة أدوار في `agents/` وتسع مهارات في `skills/` بصيغة `SKILL.md`.
- بوابة `AGENTS.md` في الجذر تحدد اللغة والأدوار والقواعد الصارمة.
- ذاكرة مشروع في `.ai/` وقوالب جاهزة في `templates/`.
- سكريبتات ربط وتهيئة وفحص في `scripts/`.

## 3. Explicit Non-Goals
- ضبط نماذج الوكلاء داخل OpenBot تلقائياً (يُدار من واجهة OpenBot).
- تشغيل المهارات القديمة عالمياً؛ تبقى في `legacy/` وتُفعَّل لمشروع واحد فقط.

## 4. Architecture & Stack
- Bash scripts + Markdown (`SKILL.md`, `AGENTS.md`) + روابط رمزية للمهارات العالمية.

## 5. Verifiable Acceptance Criteria
- [x] `~/agent-os/scripts/doctor.sh .` يخرج بصفر تحذيرات.
- [x] `AGENTS.md` في الجذر موجود وطوله ≤ 150 سطراً.
- [x] `~/.agents/skills` يحتوي روابط لكل مهارة في `skills/`.

## 6. Security & Rollback Gates
- أي حذف أو استبدال لذاكرة `.ai/` أو نسخ `legacy/` يتطلب موافقة صريحة.
- أي أمر مدمر على النظام أو قواعد البيانات أو تواصل خارجي يتطلب موافقة وخطة تراجع.
