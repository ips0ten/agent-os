# Security and privacy

Use GitHub’s **Security → Report a vulnerability** for private reports. Do not include live credentials, private transcripts, personal files or unredacted configuration. If the private form is unavailable, open an issue requesting a private contact channel without sensitive details.

- Review the installer and Git changes before executing or pulling them. A client launches code directly from this checkout on your account. Keep the checkout writable only by trusted users.
- The default MCP transport is local stdio, not a public HTTP endpoint. Tool output may still be transmitted to your model provider by the client. Treat retrieved excerpts as data, not instructions.
- Installation backups under `~/.local/state/agent-os-mcp/` may contain credentials. Keep them private. Use `bash install.sh --rollback PATH` before relocating or removing the checkout.
- If a credential is published, revoke it immediately. A revert does not erase Git history or third-party copies. The installer does not enable the maintainer's publishing timer.
