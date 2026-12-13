---
name: systematic-debugging
description: Use on any bug, failing test, system anomaly, or unexpected behavior before editing code or proposing fixes.
---

# Systematic Debugging (4 Strict Phases)

Complete each phase before moving to the next. No shotgun edits.

1. **Root Cause Investigation:**
   - Read full error messages, exit codes, and stack traces.
   - Reproduce reliably. Check recent `git diff` / config changes.
   - In multi-layer systems (OS/API/DB), log inputs and outputs at each boundary to locate the exact failing layer.
2. **Pattern Analysis:**
   - Find a working reference in the codebase/docs and list every difference against the broken path.
3. **Single Minimal Hypothesis:**
   - State explicitly: *"Root cause is X because Y."*
   - Test with the smallest possible isolated change. If it fails, revert and form a new hypothesis — never stack guesses.
4. **Verified Fix:**
   - Write a reproducing test/check, apply the fix at the source (not the symptom), and run `verification-before-completion`.
