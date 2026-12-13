# Turn a request into work you can verify and hand off

**Agent OS** gives your AI assistants a shared way to plan, carry out and review work. Define what counts as done, choose the right specialist instructions, and leave the next person enough evidence to continue.

[العربية](docs/ar.md) · [English](#quick-start) · [Español](docs/es.md) · [Français](docs/fr.md) · [简体中文](docs/zh.md) · [Português](docs/pt.md)

[Try a scenario without installing](https://ips0ten.github.io/agent-os/#example) · [Download a release](https://github.com/ips0ten/agent-os/releases/latest) · [Ask a question](https://github.com/ips0ten/agent-os/discussions)

## Why use it?

You ask one assistant to fix a billing bug. It changes the code and says “done.” Tomorrow a different assistant has to work out what failed, whether the fix was tested and whether anyone approved a release. Agent OS gives both assistants the same acceptance criteria and a place to record the answers.

> **Try this:** “Customers sometimes see two plan changes after a payment retry. Use the SaaS launch playbook. Define a replay test with synthetic data, identify what would block release, and leave a handoff. Do not deploy.”

![One event ID should cause one change: define the rule, build, replay, then record the release decision](docs/assets/journey.svg)

**What a useful answer looks like:** replay one event twice and check that the plan changes once. Record the command, observed count and environment. If the assistant cannot run the test, it should mark the result **unverified**, explain what is missing and leave deployment on hold. This example describes a test plan, not a production result.

[Walk through the example](docs/system.md#worked-example) · [Choose a workflow](#choose-a-workflow) · [Install](#quick-start) · [Understand the evidence](#where-the-knowledge-comes-from)

## Choose a workflow

Use a **skill** for one output, such as a test report. Use a **playbook** when one output feeds another, such as a launch decision. Start with the question closest to yours.

| Your question | Playbook | What to ask for |
| --- | --- | --- |
| Can we ship this change? | [Safe change](Agent%20OS%20V2/playbooks/safe-change.md) · [SaaS launch](Agent%20OS%20V2/playbooks/launch-saas.md) | Acceptance criteria, test evidence, rollback decision |
| Is this market worth entering? | [Market research](Agent%20OS%20V2/playbooks/market-research.md) | Comparable sources, assumptions and evidence against the idea |
| What should this engagement cost? | [Proposal and pricing](Agent%20OS%20V2/playbooks/proposal-pricing.md) | Scope, exclusions, pricing assumptions and acceptance terms |
| How do we restart a channel or launch a course? | [Social reactivation](Agent%20OS%20V2/playbooks/social-reactivation.md) · [Academy launch](Agent%20OS%20V2/playbooks/academy-launch.md) | Audience, first experiment and decision metric |
| Can we repeat this process safely? | [Reliable automation](Agent%20OS%20V2/playbooks/reliable-automation.md) · [Programmatic production](Agent%20OS%20V2/playbooks/programmatic-production.md) | Sample output, retry behavior and quality checks |
| How do we add a specialty? | [Extend a domain](Agent%20OS%20V2/playbooks/extend-domain.md) | A proposed skill, examples and checks before adoption |

**Try a non-code example without a model.** From the repository root, run the market-research exercise on synthetic records:

```bash
python3 -B 'Agent OS V2/skills/market-research/references/check.py'
```

The example checks three dated claims, compares two direct alternatives with one indirect alternative and reports a range of 600–1,200 people under the sample assumptions. That range is not a real market estimate or a sales forecast. [See how to interpret it](docs/system.md#market-research).

For a one-off question with everything supplied, just ask your assistant. Agent OS is most useful when a task has consequences, crosses sessions or requires several kinds of expertise.

## How the system works

![The assistant selects a deliverable, reads shared files and uses host tools to collect results](docs/assets/architecture.svg)

1. **Define the output.** The assistant consults [routing rules](Agent%20OS%20V2/ROUTING.md). It separates a diagnosis from a code change or release decision. A short greeting needs none of this.
2. **Load only what matters.** The [catalog](Agent%20OS%20V2/INDEX.md) maps each of 46 outputs to one responsible skill. An owner is an instruction set, not another running model.
3. **Do the work in the host.** Your assistant uses its existing editor, terminal or browser permissions. The local MCP adapter is one way to read the shared files. It does not edit your project, run deployments or enforce approvals on its own.
4. **Verify and hand off.** Record observed results, unresolved risks and the next safe action in a [handoff](Agent%20OS%20V2/templates/HANDOFF.md). Share that file explicitly. Your assistants do not exchange private chat history.

## Where the knowledge comes from

When choosing existing skills or building new ones, we draw on hands-on experience, analyze how leading companies and engineers work, and review research papers and studies on AI and AI agents.

![Standards, manuals and incident reports become traceable excerpts that still need review](docs/assets/sources.svg)

The repository separates **instructions** (Markdown), **routing and tool rules** (JSON), **source excerpts** (JSONL) and **project records** (templates you fill in). The three staging files contain 2,045 rows and 2,023 distinct text hashes. These are not 2,023 independently reviewed facts. The text search checks HTTPS excerpts against their recorded hashes and returns up to three matches.

For example, [GitHub’s incident report](https://github.blog/news-insights/company-news/oct21-post-incident-analysis/) explains why restoring terabytes of remote backups took time. It does not predict how long your own recovery will take. [Inspect the source trail, data fields and limits](docs/system.md#evidence).

## Quick start

**Linux · Bash · Git · Python 3.11+** — run as your regular user. Close clients first so they do not overwrite settings. The command downloads the repository and runs its [installer](install.sh). Use a fresh destination; it will not replace an existing checkout.

```bash
git clone https://github.com/ips0ten/agent-os.git "$HOME/agent-os" && bash "$HOME/agent-os/install.sh"
```

Already cloned or extracted a ZIP? Run `bash install.sh --preview` from its root to check the setup, then `bash install.sh`. Keep the folder in place. The installer writes **user-level** settings for all 11 targets, including clients you have not launched yet. It does not install those apps, sign you in, enable GitHub publishing or download model weights.

**Verify in your client:** reopen it, approve the local server if prompted, then ask:

> Call `agent_os_context`. Count the routes, then use `agent_os_read` with `key="software-delivery"` and report the returned SHA-256.

Expect 46 routes and a hash. A configuration file alone does not prove a client loaded the tools. If they are missing, check the [connection guide](docs/clients.md).

## What gets connected?

| Interface | What you get |
| --- | --- |
| MCP configuration | Pi, OMP, Codex, Claude Code, Claude Desktop, OpenCode v2, Antigravity CLI, Gemini CLI, Cursor, Windsurf and VS Code |
| Skill discovery | Four symbolic links to one [gateway](Agent%20OS%20V2/adapters/portable/agent-os-v2/SKILL.md) |
| T3 Code and other stdio clients | Run `bash install.sh --stdio` and register the printed command and arguments in the host’s MCP settings |
| ChatGPT Projects and Gemini Gems | [Download the browser pack](Agent%20OS%20V2/browser-pack/Agent-OS-V2-Browser.zip) and follow `START-HERE.txt`. Static snapshot, not live MCP. |

## Check local search

Ask your assistant to look up `GitHub MySQL backups remote storage` with `agent_os_search`. Open the returned `uri` and compare the `quote` with your question. A matching excerpt is not necessarily an answer. Core search is lexical; the experimental semantic mode requires a separate Ollama model, LightRAG index and verified source snapshots. These are not bundled. Most skill instructions are in Arabic; the guides are translated, not the full corpus.

## Maintain and undo

| Action | Command from this checkout |
| --- | --- |
| Preview settings without writing | `bash install.sh --preview` |
| Display manual MCP configuration | `bash install.sh --stdio` |
| Review upstream changes | `git fetch origin && git log --oneline HEAD..origin/main` |
| Update a clean checkout after review | `git pull --ff-only && bash install.sh` |
| Undo an installation | `bash install.sh --rollback PATH` — replace `PATH` with the exact `backup` directory printed by the installer |
| Test a clean Git snapshot | `bash scripts/test-portable-install.sh` |

Backups live under `~/.local/state/agent-os-mcp/` and may contain sensitive settings. Do not share them. Rollback skips settings edited since installation. For multiple installs, undo newest first. The local server reads the current checkout, so review changes before pulling. Never put credentials into skills or queries: a host may send tool output to its model provider.

[Client paths and troubleshooting](docs/clients.md) · [Skill catalog](Agent%20OS%20V2/INDEX.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Earlier setup, Arabic](docs/legacy-ar.md)
