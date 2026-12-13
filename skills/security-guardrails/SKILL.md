---
name: security-guardrails
description: Use before modifying OS/system configs, databases, authentication, medical/financial records, or triggering external outreach.
---

# Security & Safety Guardrails

## 1. Action Tiers
- **Read-Only (Auto-Allowed):** Diagnostics, file reads, `git status/diff`, local unit tests.
- **Protected Write (Approval Required):** OS/kernel/package/disk changes, production DB migrations, secret access, destructive deletes (`rm -rf`, `git push --force`), and external client messages.

## 2. Mandatory Pre-Change Card (For Protected Writes)
Before executing any protected action, present:
1. Exact command or change.
2. Technical reason and expected impact.
3. Concrete **Rollback Plan** to undo it safely.
Wait for explicit user approval.
- **Root / `sudo`-Gated Edits:** When `sudo -n true` fails, never ask for the sudo password in chat or attempt unattended privilege escalation; package privileged changes into idempotent `apply-*.sh` + `rollback-*.sh` scripts, get `Verifier PASS` on both + dry-runs, then present the exact `sudo` command for the user to run.

## 3. Sensitive Systems (Medical / Financial / AI-Controlled ERPs)
- AI agents inside apps must act ONLY through validated, parameterized tools — never raw SQL or unrestricted shell.
- Enforce Role-Based Access Control (RBAC), input validation, and an immutable `Audit Log` (who/which agent changed what and when).
- Never log secrets, tokens, or raw patient/financial PII in plaintext logs or prompts.
