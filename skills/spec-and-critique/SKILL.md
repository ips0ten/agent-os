---
name: spec-and-critique
description: Use at the start of any new project or major feature to stress-test user assumptions (anti-sycophancy), run a focused clarification round, and write .ai/SPEC.md before implementation.
---

# Spec & Critique

1. **Premise Check (Anti-Sycophancy):**
   - Identify contradictions, unrealistic scope, security blind spots, or simpler alternatives in the user's request.
   - State objections directly and constructively before agreeing to a plan.
   - For high-stakes architecture choices, optionally request an independent second opinion (different model/verifier) before locking the design.
2. **Focused Interview (Max 1 Round):**
   - Ask at most 5–7 high-impact questions for genuinely missing requirements. Skip anything discoverable from existing files.
3. **Write `.ai/SPEC.md`:**
   - Include: Goal, Scope, **Explicit Non-Goals**, Architecture/Tech Choices, **Verifiable Acceptance Criteria** (commands/tests/metrics), and Risk/Rollback Gates.
4. **Stop for Approval:**
   - Present `.ai/SPEC.md` concisely and wait for user approval before starting implementation.
