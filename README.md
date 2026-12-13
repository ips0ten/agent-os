# Agent OS

[العربية](docs/ar.md) · [English](#quick-start) · [Español](docs/es.md) · [Français](docs/fr.md) · [简体中文](docs/zh.md) · [Português](docs/pt.md)

![Coding clients share routing rules, 46 skills and local evidence via MCP](docs/assets/agent-os.svg)

**One checkout for your coding assistants.** Agent OS exposes project rules, 46 task-specific skills and a searchable collection of excerpts through a local MCP server. Edit a skill once; every connected client can read the change on its next request. No network port, cloud account or resident model is required for core search.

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

## A first task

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
