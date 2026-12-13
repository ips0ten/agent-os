#!/usr/bin/env bash
set -euo pipefail

AGENT_OS_DIR="${AGENT_OS_DIR:-$HOME/agent-os}"
CODEX_AGENTS_DIR="${CODEX_AGENTS_DIR:-${CODEX_HOME:-$HOME/.codex}/agents}"

python3 - "$AGENT_OS_DIR" "$CODEX_AGENTS_DIR" <<'PYEOF'
import json
import re
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile

source_dir = Path(sys.argv[1]) / "agents"
destination_dir = Path(sys.argv[2])
header = "# Agent OS — نسخة مولّدة من agents/*.md بواسطة sync-codex.sh\n"
profiles = {}

for source in sorted(source_dir.glob("*.md")):
    parts = source.read_text(encoding="utf-8").split("---\n", 2)
    if len(parts) != 3 or parts[0]:
        raise SystemExit(f"ترويسة Markdown غير صالحة في {source}")

    metadata = dict(line.split(": ", 1) for line in parts[1].splitlines() if ": " in line)
    name = metadata.get("name", "").strip()
    description = metadata.get("description", "").strip()
    instructions = parts[2].strip()
    if not re.fullmatch(r"[a-z][a-z0-9_-]*", name) or not description or not instructions:
        raise SystemExit(f"تعريف دور غير صالح في {source}")
    if name in profiles:
        raise SystemExit(f"اسم دور مكرر {name}")

    fields = {"name": name, "description": description, "developer_instructions": instructions}
    profiles[name] = header + "".join(
        f"{key} = {json.dumps(value, ensure_ascii=False)}\n" for key, value in fields.items()
    )

if not profiles:
    raise SystemExit(f"لا توجد تعريفات أدوار في {source_dir}")

destination_dir.mkdir(parents=True, exist_ok=True)
for name in profiles:
    target = destination_dir / f"{name}.toml"
    if target.is_symlink() or (
        target.exists()
        and (not target.is_file() or not target.read_text(encoding="utf-8").startswith(header))
    ):
        raise SystemExit(f"يوجد تعريف لم ينشئه Agent OS في {target}")

for name, profile in profiles.items():
    target = destination_dir / f"{name}.toml"
    if target.exists() and target.read_text(encoding="utf-8") == profile:
        continue
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=destination_dir, delete=False) as temp:
        staged = Path(temp.name)
        try:
            temp.write(profile)
            temp.close()
            staged.replace(target)
        finally:
            staged.unlink(missing_ok=True)

print(f"تمت مزامنة {len(profiles)} أدوار في {destination_dir}")
PYEOF
