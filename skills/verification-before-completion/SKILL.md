---
name: verification-before-completion
description: Use before claiming any task, bug fix, or milestone is complete, fixed, or passing. Enforces fresh command evidence before assertions.
---

# Verification Before Completion

**The Iron Law:** NO COMPLETION CLAIMS WITHOUT FRESH VERIFICATION EVIDENCE IN THE SAME TURN.

## Mandatory 5-Step Gate
1. **IDENTIFY** the exact command(s) proving the claim (tests, build, typecheck, lint, runtime check).
2. **RUN** the full command fresh — never rely on earlier runs or partial checks.
3. **READ** the complete output and exit code.
4. **VERIFY** output matches every requirement in `.ai/SPEC.md`.
5. **REPORT** the claim paired with exact command + output.

## Red Flags (STOP Immediately)
- Words like *"should work"*, *"probably fixed"*, *"looks good"*, or *"all set"* without command output.
- Trusting a subagent's `DONE` report without checking the diff and test output.
- Weakening or editing tests just to make them pass (for bug fixes, confirm the test fails before the fix and passes after).
- Trusting an exit code when the CLI contract says it is non-informative — read the machine-readable field (e.g. `restore_incomplete` / `state.recovery_needed`) before deleting anything or declaring success.
