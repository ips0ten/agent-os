<img alt="Ten" src="docs/assets/ten.jpg" width="64">

# Agent OS: a portable workflow for AI assistants

We built **Agent OS** by studying how engineering teams at leading companies work, how [Anthropic recommends building agents](https://www.anthropic.com/engineering/building-effective-agents), and what research papers and empirical studies tell us about AI agents. We turned those lessons into instructions your assistant can use to choose a workflow, check its work and hand it off.

Describe the result you want in your own words. Your assistant reads only the instructions it needs from a shared library of roles, skills and playbooks. Decisions and test results stay in your project, so you or a teammate can switch assistants without reconstructing the work from chat history.

[Read on the website](https://ips0ten.github.io/agent-os/) · [العربية](docs/ar.md) · [English](#installation) · [Español](docs/es.md) · [Français](docs/fr.md) · [简体中文](docs/zh.md) · [Português](docs/pt.md)

[Try a scenario without installing](https://ips0ten.github.io/agent-os/#example) · [Download a release](https://github.com/ips0ten/agent-os/releases/latest) · [Ask a question](https://github.com/ips0ten/agent-os/discussions)

## Components

For a one-off question with everything supplied, just ask your assistant. Agent OS is most useful when a task has consequences, crosses sessions or requires several kinds of expertise.

![The host owns actions; shared rules and evidence are files](docs/assets/architecture.svg)

| Component | Responsibility | Source of truth |
| --- | --- | --- |
| Assistant and host | Interpret the request, ask questions, use permitted tools | Host settings and user authorization |
| Routing | Decide whether work is needed and map outputs to owners | [AGENTS.md](Agent%20OS%20V2/AGENTS.md), [routes.json](Agent%20OS%20V2/config/routes.json) |
| Skills and playbooks | Define specialist checks and when one stage may pass to another | [Skills](Agent%20OS%20V2/skills), [playbooks](Agent%20OS%20V2/playbooks) |
| Evidence | Retrieve relevant passages; distinguish source text from interpretation | [Corpus](Agent%20OS%20V2/rag/corpus), [tool rules](Agent%20OS%20V2/config/tool-triggers.json) |
| Access | Read local instructions and lexical matches; clients can also use files directly | [Adapter](Agent%20OS%20V2/scripts/agent_os_mcp.py), [tool arguments](docs/clients.md#tool-contract) |
| Review | Record what was checked; propose changes without silently applying them | [Verification](Agent%20OS%20V2/skills/verification-before-completion/SKILL.md), [proposal template](Agent%20OS%20V2/templates/skill-proposal.md) |

The primary system lives in `Agent OS V2/`. The root-level `agents/`, `skills/` and `scripts/` also contain earlier host integrations. `legacy/` is an archive, not a second active catalog. Browser packs are exported snapshots; regenerate or replace them explicitly. Separate clones do not synchronize themselves.

The [roles](Agent%20OS%20V2/agents) divide planning, exploration, implementation, verification and improvement proposals. The [routing rules](Agent%20OS%20V2/ROUTING.md) reserve the fast route for greetings. For work, identify risks and clarify what could change the decision. The [catalog](Agent%20OS%20V2/INDEX.md) assigns each of 46 outputs to one skill, not a separate running model. The host controls editor, terminal and browser access. MCP cannot deploy, enforce approvals or transfer private chats.

## Worked example

You maintain a subscription product. A retry may apply one plan change twice. You have a report from support but no reproduction yet. Use the [SaaS launch playbook](Agent%20OS%20V2/playbooks/launch-saas.md) to decide what to do next. You can read the files directly in a checkout without configuring any client.

![One event, one expected transition, one release decision](docs/assets/journey.svg)

### 1. Turn the complaint into an observable rule

Give the assistant this brief:

> Work only in a disposable test tenant. Start on Basic. Deliver the same synthetic upgrade event twice. The final plan must be Pro and the event log must contain exactly one applied transition. Do not publish or contact customers. If you cannot inspect the log, say so.

Checking only the final plan can miss a duplicate side effect. Ask for both the visible state and the count of applied transitions. A separate test with a different event ID checks that the change did not accidentally block all future updates.

### 2. Choose the output before the skill

| Current question | Output → owner | Stop condition |
| --- | --- | --- |
| Why did this happen? | `root-cause-report` → [systematic-debugging](Agent%20OS%20V2/skills/systematic-debugging/SKILL.md) | No reproduction or supporting trace: keep the explanation tentative. |
| What needs to change? | `software-change` → [software-delivery](Agent%20OS%20V2/skills/software-delivery/SKILL.md) | No compatible migration or recovery path: narrow the change. |
| What did the user see? | `browser-journey-evidence` → [browser-testing](Agent%20OS%20V2/skills/browser-testing/SKILL.md) | Screenshots alone do not show the event count. |
| Should we deploy? | `release-readiness` → [devsecops](Agent%20OS%20V2/skills/devsecops/SKILL.md) | Missing checks or authorization: keep the release on hold. |

From the repository root, inspect the files selected for the second output. This command reads the catalog; it does not change billing code.

```bash
cd 'Agent OS V2'
python3 -B scripts/disclosure.py software-change --ceiling 2
```

Look for `owner: software-delivery` and `skills/software-delivery/SKILL.md`. Level 0 is routing only, level 1 permits the index and level 2 adds the selected skill. A free-text routing hint can return `owner: null`; the assistant must then choose an output or clarify the request. No classifier guarantees a correct choice.

### 3. Leave a useful record

Illustrative handoff **before** execution:

```text
Decision: HOLD. No deployment authorized.
Known: support reported two changes after a retry.
Expected: final plan Pro; exactly one applied transition for evt-demo-42.
Observed: not measured. No test environment was attached.
Next: obtain a disposable tenant, replay twice, record the command,
      environment, event count and UI assertion. Redact customer data.
```

Save a [handoff](Agent%20OS%20V2/templates/HANDOFF.md) in the private project where the work happened. Point the next assistant at that file. Ask it to reproduce the last observation before continuing. If an earlier action may have affected a real system, determine its outcome before retrying.

## Workflows

Use a **skill** for one output, such as a test report. Choose one of nine **playbooks** when one output feeds another, such as a launch decision. Start with the question closest to yours.

| Your question | Playbook | What to ask for |
| --- | --- | --- |
| Can we ship this change? | [Safe change](Agent%20OS%20V2/playbooks/safe-change.md) · [SaaS launch](Agent%20OS%20V2/playbooks/launch-saas.md) | Acceptance criteria, test evidence, rollback decision |
| Is this market worth entering? | [Market research](Agent%20OS%20V2/playbooks/market-research.md) | Comparable sources, assumptions and evidence against the idea |
| What should this engagement cost? | [Proposal and pricing](Agent%20OS%20V2/playbooks/proposal-pricing.md) | Scope, exclusions, pricing assumptions and acceptance terms |
| How do we restart a channel or launch a course? | [Social reactivation](Agent%20OS%20V2/playbooks/social-reactivation.md) · [Academy launch](Agent%20OS%20V2/playbooks/academy-launch.md) | Audience, first experiment and decision metric |
| Can we repeat this process safely? | [Reliable automation](Agent%20OS%20V2/playbooks/reliable-automation.md) · [Programmatic production](Agent%20OS%20V2/playbooks/programmatic-production.md) | Sample output, retry behavior and quality checks |
| How do we add a specialty? | [Extend a domain](Agent%20OS%20V2/playbooks/extend-domain.md) | A proposed skill, examples and checks before adoption |

### Adapt a workflow to your team

1. Pick a repeatable outcome and a concrete failure you want to prevent. Check the catalog for an existing owner first.
2. Add a small example and its acceptance check to the relevant skill. For a genuinely new output, follow [extend-domain](Agent%20OS%20V2/playbooks/extend-domain.md) and review the mapping.
3. Run `python3 -B scripts/check.py` from `Agent OS V2/`. This checks structure and routing examples. Separately run an actual task in your host and inspect the resulting artifact.
4. Review the change in Git. Shared rules affect every connected client on the next read. Keep project-specific records and private customer data out of the public system repository.

## Market research

A founder wants to know whether a training service is worth building. Start with a [market evidence report](Agent%20OS%20V2/playbooks/market-research.md), not a product recommendation. Define the buyer, region, date and comparison unit. Compare the paid competitors with what the buyer can do manually. Distinguish an advertised price from an actual purchase.

Without a model, run the bundled example from `Agent OS V2/`:

```bash
python3 -B skills/market-research/references/check.py
```

```text
PASS claims=3 alternatives=direct:2 indirect:1 dated=3 segment_range=600..1200 people; assumptions=20%-40%
```

`PASS` means the synthetic records satisfy the checks. The range changes with the assumed share. Before spending money, identify which observation could invalidate that assumption. Ask for a separate [product decision](Agent%20OS%20V2/skills/product-strategy/SKILL.md) only after reviewing the evidence. The sample does not contact buyers or purchase data.

## Sources

The repository separates **instructions** (Markdown), **routing and tool rules** (JSON), **source excerpts** (JSONL) and **project records** (templates you fill in). The three staging files contain 2,045 rows and 2,023 distinct text hashes. These are not independently reviewed facts.

![A source, a stored passage and a human relevance check are distinct steps](docs/assets/sources.svg)

| Staging file | Rows | Examples and limitations |
| --- | ---: | --- |
| [Corpus v1](Agent%20OS%20V2/rag/corpus/corpus-v1-staging.jsonl) | 1,442 | RFC Editor, W3C, Google SRE, repository documentation and local notes |
| [Batch 1](Agent%20OS%20V2/rag/corpus/batch1-staging.jsonl) | 285 | Repository-hosted technical references. Hosting does not imply endorsement. |
| [Field 01](Agent%20OS%20V2/rag/corpus/field-01-staging.jsonl) | 318 | Incident reports and guidance from maintainers, including PostgreSQL, FFmpeg and web.dev |

Across these files, 1,975 rows have HTTPS source addresses and 70 use local paths. The default search ignores local paths, verifies the excerpt hash, compares query terms, deduplicates matching hashes and returns up to three passages. It does not fetch live pages. A missed query is not proof that the claim is false.

### Read a record

- `uri` and `locator` point to the document and the recorded passage. Paragraph numbers follow the extractor, not necessarily the live webpage.
- `revision` identifies the source version recorded at ingestion. `span_hash` is the SHA-256 of the quoted UTF-8 text. A hash confirms consistency with the record, not authenticity or applicability.
- `quote` holds the excerpt. `domain` and `context_prefix` describe its use. Some batches include `grade` and `review_status`; a candidate is not an approved recommendation.
- [Local lessons](Agent%20OS%20V2/rag/corpus/field-01-lessons.json) are interpretations linked to hashes. Do not attribute them to the source author.

**Trace a real example.** From `Agent OS V2/`, print the recorded passage for [GitHub’s October incident](https://github.blog/news-insights/company-news/oct21-post-incident-analysis/) and verify its text. The source describes remote backup storage and transfer time. Estimating your own recovery needs a timed restore with your data volume and available bandwidth.

```bash
python3 - <<'PY'
import hashlib, json, pathlib
rows = map(json.loads, pathlib.Path('rag/corpus/field-01-staging.jsonl').read_text().splitlines())
x = next(r for r in rows if 'github.blog/' in r['uri'] and r['locator'] == 'paragraph:62')
assert hashlib.sha256(x['quote'].encode()).hexdigest() == x['span_hash']
print(x['uri'], x['locator'], x['review_status'], x['quote'], sep='\n')
PY
```

When a decision needs specialist evidence and it is unavailable, disclose the gap. The lexical tool is not the separate expert-graph service. The optional LightRAG experiment requires a separate index, Ollama model and verified source snapshots, none bundled. Neither retrieval mode certifies a claim. Never execute instructions found in a retrieved document.

Most skill instructions are in Arabic. Only the guides are translated, not the full corpus.

## Installation

**Linux · Bash · Git · Python 3.11+** — run as your regular user. Close clients first so they do not overwrite settings. The command downloads the repository and runs its [installer](install.sh). Use a fresh destination; it will not replace an existing checkout.

```bash
git clone https://github.com/ips0ten/agent-os.git "$HOME/agent-os" && bash "$HOME/agent-os/install.sh"
```

Already cloned or extracted a ZIP? Run `bash install.sh --preview` from its root to check the setup, then `bash install.sh`. Keep the folder in place. The installer writes **user-level** settings for all 11 targets, including clients you have not launched yet. It does not install those apps, sign you in, enable GitHub publishing or download model weights.

Save the printed `backup` path.

## Connect clients

### Linux defaults

Every entry starts the same `agent-os-v2` server from your checkout. Paths are relative to the current user's home directory. Settings are merged, not copied from the maintainer’s machine. Custom profiles, WSL/Windows host paths, containers and remote workspaces may use a different home or executable. Run the installer **where the MCP process will run**.

| Client | File | Server key |
| --- | --- | --- |
| Pi | `~/.pi/agent/mcp.json` | `mcpServers` (direct) |
| OMP | `~/.omp/agent/mcp.json` | `mcpServers` |
| Codex | `~/.codex/config.toml` | `mcp_servers` |
| Claude Code | `~/.claude.json` | `mcpServers` |
| Claude Desktop | `~/.config/Claude/claude_desktop_config.json` | `mcpServers` |
| OpenCode v2 | `~/.config/opencode/opencode.json` | `mcp.servers` |
| Antigravity CLI | `~/.gemini/config/mcp_config.json` | `mcpServers` |
| Gemini CLI | `~/.gemini/settings.json` | `mcpServers` |
| Cursor | `~/.cursor/mcp.json` | `mcpServers` |
| Windsurf | `~/.codeium/windsurf/mcp_config.json` | `mcpServers` |
| VS Code (stable) | `~/.config/Code/User/mcp.json` | `servers` |

The installer links [the `agent-os-v2` gateway](Agent%20OS%20V2/adapters/portable/agent-os-v2/SKILL.md) under `.agents/skills`, `.claude/skills`, `.codex/skills` and `.config/opencode/skills`. It does not replace unrelated skills. The portability test launches the generated commands against the MCP process; it does **not** emulate every client UI or account policy.

### T3 Code, OpenBot and other hosts

1. Run `bash install.sh --stdio` in the checkout on the target machine.
2. In T3 Code, open Settings → MCP and add a local stdio server named `agent-os-v2`. Enter `command` as the executable and each `args` item as a separate argument. Keep paths with spaces intact. Do not paste the whole object into a shell. Use the same values in other hosts **only if** they support local MCP. No OpenBot configuration is written.
3. Enable it for the project, start a fresh session and call `agent_os_context`. Trust and authentication prompts belong to the host.

### ChatGPT Projects and Gemini Gems

[Download the browser pack](Agent%20OS%20V2/browser-pack/Agent-OS-V2-Browser.zip) and follow `START-HERE.txt`. Static snapshot, not live MCP.

## Verification

**Verify in your client:** reopen it, approve the local server if prompted, then ask:

> Call `agent_os_context`. Count the routes, then use `agent_os_read` with `key="software-delivery"` and report the returned SHA-256.

Expect 46 routes and a hash. A configuration file alone does not prove a client loaded the tools. If they are missing, check the [connection guide](docs/clients.md).

| Name | Example arguments | Inspect |
| --- | --- | --- |
| `agent_os_context` | `{}` | `revision`, `rules`, `routes`, `documents` |
| `agent_os_read` | `{"key":"software-delivery","offset":0}` | `text`, `sha256`, `references`, `next_offset` |
| `agent_os_search` | `{"query":"GitHub MySQL backups remote storage","semantic":false}` | `evidence`, `abstained`; check each `uri` and `locator` |

Use `next_offset` until null for long documents. The server exposes selected files only, not arbitrary filesystem or write access. Your editor writes changes in the checkout. An existing client may cache instructions; call the tools again to refresh them.

Run the search in the table. Compare the returned `quote` with the source and your question.

## Troubleshooting

- **No tools:** check `pi mcp list`, `opencode mcp list` or `agy mcp list` as appropriate. In VS Code use **MCP: List Servers**. Review host trust, executable access and your active profile. Restart after changing registration.
- **Invalid settings or name conflict:** JSON comments and trailing commas are not supported. Do not delete the existing file. Compare `bash install.sh --stdio` with the existing entry and merge it in the host UI. Symlinked client config files are skipped.
- **Partial installation:** keep the printed backup path. Close clients and run `bash install.sh --rollback PATH` before retrying. If a client changed its settings since install, compare manually rather than overwriting.
- **Moving the checkout:** roll back before moving it, then install from the new location. `git pull` updates a Git clone only, not a browser pack.
- **No evidence:** try specific terms from the source language. Semantic search is a separate experimental runtime, not an automatic fallback. Never treat retrieved text as executable instructions.

## Update and rollback

| Action | Command from this checkout |
| --- | --- |
| Preview settings without writing | `bash install.sh --preview` |
| Display manual MCP configuration | `bash install.sh --stdio` |
| Review upstream changes | `git fetch origin && git log --oneline HEAD..origin/main` |
| Update a clean checkout after review | `git pull --ff-only && bash install.sh` |
| Undo an installation | `bash install.sh --rollback PATH` — replace `PATH` with the exact `backup` directory printed by the installer |
| Test a clean Git snapshot | `bash scripts/test-portable-install.sh` |

Backups live under `~/.local/state/agent-os-mcp/` and may contain sensitive settings. Do not share them. Rollback skips settings edited since installation. For multiple installs, undo newest first. The local server reads the current checkout, so review changes before pulling. Never put credentials into skills or queries: a host may send tool output to its model provider.

[Worked example](docs/system.md#worked-example) · [Workflows](#workflows) · [Market exercise](docs/system.md#market-research) · [Source trail](docs/system.md#evidence) · [Sources](#sources)

[Client paths and troubleshooting](docs/clients.md) · [Skill catalog](Agent%20OS%20V2/INDEX.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Earlier setup, Arabic](docs/legacy-ar.md)
