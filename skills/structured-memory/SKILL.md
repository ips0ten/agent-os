---
name: structured-memory
description: Use to maintain portable project memory in .ai/ across sessions, perform clean session handoffs, and capture reusable lessons (Compound Loop).
---

# Structured Project Memory (.ai/)

Keep project state inside the repo so any agent or tool can resume with a clean context:
- `.ai/SPEC.md`: Approved scope, architecture, and acceptance criteria (source of truth).
- `.ai/STATE.md`: Current phase, completed tasks, active blockers, and exact next step (< 80 lines).
- `.ai/DECISIONS.md`: Architectural choices, `Ruling:` entries, and recurring lessons (`Pattern:` tags).
- `.ai/CHANGELOG.md`: Executed milestones and system/schema changes with rollback notes.

## Compound Loop & Clean Handoff (After Every Milestone)
1. Update `.ai/STATE.md` with a compact handoff snapshot so the next phase starts in a fresh session (prevents Context Rot).
2. Log 1–3 concrete lessons in `.ai/DECISIONS.md` (prefix recurring corrections with `Pattern:` so `meta-audit-hook.sh` detects them automatically).
3. Run `~/agent-os/scripts/meta-audit-hook.sh` to check if a pattern qualifies for promotion via `optimizer`.
