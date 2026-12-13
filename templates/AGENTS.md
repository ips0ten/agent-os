# Project Agent Gateway

This repository uses portable project memory in `.ai/` and global skills in `~/agent-os/skills/`.

## Mandatory Startup Sequence
1. Read `.ai/STATE.md` and `.ai/SPEC.md` before proposing changes.
2. Check `.ai/DECISIONS.md` and any matching `.ai/rules/*.md` for the files you touch.
3. Read project-local skills first (`.agents/skills/*/SKILL.md`, `.claude/skills/*/SKILL.md`), then `~/agent-os/skills/` (especially `verification-before-completion` and `security-guardrails`).

## Project Commands
- **Install:** `[FILL: e.g., pnpm install]`
- **Test:** `[FILL: e.g., pnpm test]`
- **Lint / Typecheck:** `[FILL: e.g., pnpm tsc --noEmit]`

## Hard Rules
- Never declare work done without running fresh verification commands and showing output.
- Never run destructive OS/DB commands or external outreach without user approval and a rollback plan.
- Update `.ai/STATE.md` before ending any milestone, then run `~/agent-os/scripts/meta-audit-hook.sh`.
