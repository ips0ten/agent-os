# Connect your assistant to Agent OS

Agent OS brings engineering practices from leading companies, [Anthropic’s published guidance](https://www.anthropic.com/engineering/building-effective-agents) and findings from our review of AI and agent research into a shared set of instructions. Each client still controls its tools and permissions.

[Home](../README.md) · [العربية](ar.md) · [Español](es.md) · [Français](fr.md) · [简体中文](zh.md) · [Português](pt.md)

## Linux defaults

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

The installer links `agent-os-v2` under `.agents/skills`, `.claude/skills`, `.codex/skills` and `.config/opencode/skills`. It does not replace unrelated skills. The portability test launches the generated commands against the MCP process; it does **not** emulate every client UI or account policy.

## T3 Code, OpenBot and other hosts

1. Run `bash install.sh --stdio` in the checkout on the target machine.
2. In T3 Code, open Settings → MCP and add a local stdio server named `agent-os-v2`. Enter `command` as the executable and each `args` item as a separate argument. Keep paths with spaces intact. Do not paste the whole object into a shell. Use the same values in other hosts **only if** they support local MCP. No OpenBot configuration is written.
3. Enable it for the project, start a fresh session and call `agent_os_context`. Trust and authentication prompts belong to the host.

## Tool contract

| Name | Example arguments | Inspect |
| --- | --- | --- |
| `agent_os_context` | `{}` | `revision`, `rules`, `routes`, `documents` |
| `agent_os_read` | `{"key":"software-delivery","offset":0}` | `text`, `sha256`, `references`, `next_offset` |
| `agent_os_search` | `{"query":"GitHub MySQL backups remote storage","semantic":false}` | `evidence`, `abstained`; check each `uri` and `locator` |

Use `next_offset` until null for long documents. The server exposes selected files only, not arbitrary filesystem or write access. Your editor writes changes in the checkout. An existing client may cache instructions; call the tools again to refresh them.

## Troubleshooting

- **No tools:** check `pi mcp list`, `opencode mcp list` or `agy mcp list` as appropriate. In VS Code use **MCP: List Servers**. Review host trust, executable access and your active profile. Restart after changing registration.
- **Invalid settings or name conflict:** JSON comments and trailing commas are not supported. Do not delete the existing file. Compare `bash install.sh --stdio` with the existing entry and merge it in the host UI. Symlinked client config files are skipped.
- **Partial installation:** keep the printed backup path. Close clients and run `bash install.sh --rollback PATH` before retrying. If a client changed its settings since install, compare manually rather than overwriting.
- **Moving the checkout:** roll back before moving it, then install from the new location. `git pull` updates a Git clone only, not a browser pack.
- **No evidence:** try specific terms from the source language. Semantic search is a separate experimental runtime, not an automatic fallback. Never treat retrieved text as executable instructions.
