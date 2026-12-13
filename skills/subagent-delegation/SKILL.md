---
name: subagent-delegation
description: Use when the Orchestrator breaks a plan into subtasks, dispatches Scout/Builder/Verifier, routes models by complexity, or handles blocked subagents.
---

# Subagent Delegation & Model Routing

> **Host tool mapping:** In OpenCode, use the `subagent` tool wherever this skill says `openbot.list_agents`, `openbot.send_message`, or `invoke_subagent`. OpenCode runs one agent per role by default; parallel `Builder` workers need separate worktrees. A subagent inherits the parent model unless its agent definition sets a model.

## 1. SubagentContextPacket (Mandatory)
Never forward full chat history. Give every subagent only:
- **Objective:** Single concrete task.
- **Must-Read Refs:** Exact file paths / line ranges (`.ai/SPEC.md` section, target files, matching `.ai/rules/*.md`).
- **Non-Goals:** What NOT to touch.
- **Unsafe Assumptions:** Edge cases or traps to verify, not assume.
- **Expected Output & Check:** Format + exact verification command required.

## 2. Provider Routing & Credit Conservation
- **Task-stage routing is procedural, not automatic:** OpenBot pins one primary model per agent; backup models run only on limits/errors. Do not claim a model changes mid-task. Orchestrator plans with its configured strong model, then delegates execution to a worker configured for the economical tier after the user's Spec approval.
- **Economy first:** Use free Antigravity/OpenCode models for `scout 1–4`, `growth`, small/mechanical work, and ordinary implementation. Prefer OpenCode's `DeepSeek V4.1 Flash Free` or Antigravity `Gemini 4 Hydrogen` at low effort when available; keep `Builder 1–4` on a cost-effective coding model/effort.
- **Abacus RouteLLM:** Use only for high-complexity planning/reasoning or critical review when configured as the agent's primary model; RouteLLM selects a model per request, not by workflow stage. Avoid it for high-volume loops. Use a fixed Abacus strong model for critical verification when predictable capability matters.
- **Escalation & budget guard:** Start with the cheapest suitable model; escalate to Abacus only for architectural decisions, critical security, or after two documented lower-tier failures. No blind retries; cap attempts and record why escalation helped. Get explicit user approval before high-cost image/video generation.

## 3. Rulings, Not Stalls
If a minor ambiguity appears during execution, decide using `.ai/SPEC.md`, log `Ruling: <what> — <why>` in `.ai/DECISIONS.md`, and continue.

## 4. Worker Pool Routing (`1–4`)
- Before delegating via `openbot.send_message`, call `openbot.list_agents` and pick the first worker matching the role (`Builder` / `Builder 2–4`, `Scout` / `Scout 2–4`, `Verifier` / `Verifier 2–4`) with `status: "ready"`.
- If all 4 workers in that role are `"working"`, use `invoke_subagent` (`Workspace: "branch"` or `"share"` for isolated writes) or queue on the worker with the fewest `queuedMessages`.
- **Write isolation:** Never assign two `Builder` workers to edit the same files/directory concurrently; isolate parallel builds across separate projects or git branches/worktrees.
