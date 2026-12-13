---
name: find-project-skills
description: Use automatically after .ai/SPEC.md approval on any new project, or when the user asks to discover project-local skills for real technical/domain gaps.
---

# Find Project Skills (Gated & SkillSpector-Verified)

## 1. Eligibility Gate (Before Any Search)
- Skip what the model already knows or what fits in `< 10` lines inside `.ai/rules/`.
- Search only for genuine technical or domain gaps required by `.ai/SPEC.md` (e.g., via `npx skills find <query>` or `skills.sh`).
- No artificial cap (`0`, `3`, or `10+` by project size), **1 skill per specialty**, and **zero conflict** with `~/agent-os/skills/`.
- Classify every candidate as `أساسي` (Core) or `اختياري` (Optional).

## 2. Mandatory NVIDIA SkillSpector Scan (Before Reading or Installing)
- If `skillspector` is missing, stop and suggest:
  `uv tool install --python 3.13 git+https://github.com/NVIDIA/skillspector.git`
- Scan every candidate before reading its body or installing:
  `skillspector scan <git-url-or-path> --no-llm --format json`
- Risk score gate: **> 50 → auto-reject**; **26–50 → warn explicitly**; **≤ 25 → pass**.

## 3. Approval Gate
Present a compact table and wait for the user's selection and approval:
`| المهارة | الأولوية | الرابط | الفجوة | درجة SkillSpector | أمر التثبيت المحلي |`

## 4. Local-Only Install & Post-Check
- Install ONLY inside the project (`-y` without `-g`):
  `npx skills add <owner/repo@skill> -y`
- Keep `skills-lock.json`, run `~/agent-os/scripts/doctor.sh .`, and log additions in `.ai/DECISIONS.md`.
