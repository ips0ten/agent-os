# Overview & philosophy
Agent OS V2 gives a coding assistant a way to select a working method, cite the source it actually read and show the checks it ran. Start with the artifact you want, rather than a list of tools.

## One deliverable, one owner
“Explain this regression” calls for `systematic-debugging`. “Ship a fix” calls for `software-delivery`. Both can use the same evidence, but only the second request asks for a change. Define success before granting access to a workspace.

## Upstream-First
Open the owner’s `SKILL.md` for routing and boundaries, then `references/composition-map.md` to locate the relevant source. The upstream files preserve context; `sources.lock.json` pins their provenance. A source can support a decision but cannot grant permission to run a command.

## Skills-as-Knowledge
Read only what the task needs. A search hit is a pointer, not proof. Open the passage, check its applicability, then separate the source’s guidance from your local decision.

# Architecture & memory
A host passes a request to the routing layer. The output ID selects an owner, and the owner narrows the first search. Retrieval stays local with SQLite FTS5 and BM25 (`ZERO_OLLAMA`).

## Follow a lookup
1. Read `agent_os_context`, then `routing` and `index` via `agent_os_read`.
2. Open the owner and its composition map. Search with a precise term such as `contrast` for `frontend-design`.
3. Pass the returned key and offset to `agent_os_read`. Follow `next_offset` when a passage continues. Report a missing source rather than treating the rank as confidence.

## Zero-loss memory has a boundary
A snapshot preserves what reached the archive, not unrecorded host activity. Verify the snapshot before compaction. After a restart, restore the pinned core and confirm the project, branch and next action before resuming work.

## Architecture decision
[ADR 001](adr/001-retire-rag-adopt-fts5.md) records why the knowledge path uses lexical retrieval instead of a semantic service. Site search is separate: it matches the static documentation in your browser.

# Skills catalog
Filter by domain or type an owner, output ID or phrase. Open `SKILL.md` for the working method and the source lock for provenance. A catalog entry is not evidence that the skill ran.

# Workflows, hooks & review
## Compile the request
Give `agent_os_brief` the audience, intended outcome, available inputs, constraints and acceptance test. Recompile when an answer changes the brief. Pick the response style independently: Potato Mode shortens the answer, not the verification.

## Keep edits separate
Use a dedicated worktree for an independent change. Keep a single writer per file. For a bug with a cheap reproduction, run the failing test first, make the smallest fix and rerun the test along with nearby checks.

## Debate Review
Ask one reviewer for the strongest counterexample and another for evidence that the change meets its contract. Resolve disagreements against a reproducible input, not a vote. A hook can record a test run; it cannot establish that the test covered the intended behavior.

# Observability & MCP
## Read the activity line
A read identifies its skill, file, offset and latency. Opening a wrapper is different from consulting an upstream source. Look for the reference path before attributing guidance to it.

## Inspect a receipt
```
agent_os_telemetry(view="receipt")
```
Use `live` for current activity, `trace` for event order, `stats` for aggregates, `audit` for anomalies and `coverage` for gaps. Check repeated reads against the offsets: paging forward is different from reopening the same passage.

## Interpret missing events
Only instrumented calls can appear as observations. Treat `unobserved` as unknown, not success or failure. A fail-open logger can miss events while the task continues. Do not include raw prompts, secrets or file contents in telemetry.

# Creative production & local tools
## Check availability first
From the `Agent OS V2` directory, inspect the local registry without launching a render:
```
python3 -B scripts/local_tools.py
```
`local-tools.json` describes candidates. Verify the executable, version, device, input rights and permission before using any of them. A registry entry alone proves none of these.

## Choose by output
- For a rendered shot, verify Blender and the selected OptiX device with a small frame before scheduling the sequence. Check 3DGS support separately.
- For an interactive scene, test Three.js or Unreal Engine against the target hardware. For a timed composition, check Remotion frames at the delivery frame rate.
- For a master, inspect duration, audio sync and color after FFmpeg or DaVinci Resolve export. Keep a human review step for visual quality.

# Hosts & operations
## First run
Start from a trusted checkout. Review the [installation instructions](../README.md) before changing host settings. Test the core from the `Agent OS V2` directory:
```
python3 -B scripts/check.py
```
## Confirm host access
In Pi, OMP, T3 Code or Antigravity, request `agent_os_context`, read `index`, then open a known owner. Compare the returned file path with the checkout. Verify the receipt in the same session. A successful command-line check does not establish that a host renderer is active.

## Maintain the documentation
After changing a route, regenerate the guides from the repository root with `python3 -B scripts/sync_docs.py`. Review the diff, then run `python3 -B scripts/check.py --check-docs` from `Agent OS V2`. Open `docs-site/index.html` directly to test the offline site.
