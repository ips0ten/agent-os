---
name: meta-skill-builder
description: Use when Optimizer creates or updates a skill (SKILL.md), agent prompt, scoped rule, or workflow in ~/agent-os/ to enforce Anthropic engineering standards.
---

# Meta Skill & Agent Builder (Anthropic Standards)

## 1. Choose the Right Primitive First
- **Recurring procedure / domain standard** → `skills/<kebab-name>/SKILL.md`
- **Rule for one directory/file type only** → `.ai/rules/<name>.md` with `paths:` frontmatter
- **Zero-exception rule (never/always)** → Deterministic hook or deny rule (not prose)
- **New agent (`agents/<name>.md`)** → ONLY if distinct permissions, isolated context, or a different model tier is required

## 2. Authoring Standards (Right Altitude & Zero Bloat)
- **Valid YAML frontmatter:** `name` (kebab-case) and sharp `description` specifying exact trigger conditions.
- **Conflict check:** Read existing `skills/*/SKILL.md` descriptions first; ensure zero triggering overlap.
- **Strict brevity:** Keep `SKILL.md` under **40 lines** and `agents/*.md` under **30 lines**. Move bulky examples or checklists into `skills/<name>/references/`.
- **Write only what the model cannot infer:** Concrete rules, edge cases, exact commands, and output contracts — zero generic filler.

## 3. Mandatory Verification
After user approval and saving changes, run `~/agent-os/scripts/doctor.sh` and `~/agent-os/scripts/link-global-skills.sh` and verify exit code `0`.
