#!/usr/bin/env bash
set -euo pipefail

AGENT_OS_DIR="${AGENT_OS_DIR:-$HOME/agent-os}"
OPENCODE_AGENTS_DIR="${OPENCODE_AGENTS_DIR:-$HOME/.config/opencode/agents}"

mkdir -p "$OPENCODE_AGENTS_DIR"

python3 - "$AGENT_OS_DIR" "$OPENCODE_AGENTS_DIR" <<'PYEOF'
import json
import re
import sys
from pathlib import Path

agent_os = Path(sys.argv[1])
out_dir = Path(sys.argv[2])

# OpenCode-specific mapping kept out of the portable agent-os sources.
specs = {
    "orchestrator": {
        "mode": "primary",
        "color": "#F1C40F",
        "permissions": [
            {"action": "subagent", "resource": "*", "effect": "allow"},
        ],
    },
    "scout": {
        "mode": "subagent",
        "color": "#3498DB",
        "permissions": [
            {"action": "edit", "resource": "*", "effect": "deny"},
            {"action": "browser", "resource": "*", "effect": "allow"},
            {"action": "skill", "resource": "browser", "effect": "allow"},
        ],
    },
    "builder": {"mode": "subagent", "color": "#2ECC71"},
    "verifier": {
        "mode": "subagent",
        "color": "#E74C3C",
        "permissions": [
            {"action": "edit", "resource": "*", "effect": "deny"},
        ],
    },
    "growth": {
        "mode": "subagent",
        "color": "#9B59B6",
        "permissions": [
            {"action": "shell", "resource": "*", "effect": "deny"},
            {"action": "subagent", "resource": "*", "effect": "deny"},
        ],
    },
    "optimizer": {"mode": "subagent", "color": "#1ABC9C"},
}


def parse_agent(path: Path):
    text = path.read_text(encoding="utf-8")
    match = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n?(.*)$", text, re.S)
    if not match:
        raise SystemExit(f"missing frontmatter: {path}")
    frontmatter, body = match.group(1), match.group(2)
    name = description = None
    for line in frontmatter.splitlines():
        if line.startswith("name:"):
            name = line.split(":", 1)[1].strip().strip("'\"")
        elif line.startswith("description:"):
            description = line.split(":", 1)[1].strip().strip("'\"")
    if not name or not description:
        raise SystemExit(f"missing name/description: {path}")
    return name, description, body.strip("\n") + "\n"


def yaml_string(value: str) -> str:
    # JSON strings are valid YAML double-quoted scalars.
    return json.dumps(value, ensure_ascii=False)


written = []
for source in sorted(agent_os.glob("agents/*.md")):
    name, description, body = parse_agent(source)
    spec = specs.get(name)
    if spec is None:
        print(f"[skip] no OpenCode mapping: {source.name}", file=sys.stderr)
        continue

    lines = [
        "---",
        f"name: {yaml_string(name)}",
        f"description: {yaml_string(description)}",
        f"mode: {spec['mode']}",
    ]
    if "color" in spec:
        lines.append(f"color: {yaml_string(spec['color'])}")
    if spec.get("permissions"):
        lines.append("permissions:")
        for rule in spec["permissions"]:
            lines.append(f"  - action: {yaml_string(rule['action'])}")
            lines.append(f"    resource: {yaml_string(rule['resource'])}")
            lines.append(f"    effect: {yaml_string(rule['effect'])}")
    lines.extend(["---", "", body.rstrip(), ""])

    destination = out_dir / f"{name}.md"
    destination.write_text("\n".join(lines), encoding="utf-8")
    written.append(destination)

print("Generated OpenCode agents:")
for path in written:
    print(f"  {path}")
PYEOF
