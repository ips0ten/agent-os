#!/usr/bin/env bash
set -euo pipefail

AGENT_OS_DIR="${AGENT_OS_DIR:-$HOME/agent-os}"
OPENBOT_AGENTS_DIR="${OPENBOT_AGENTS_DIR:-$HOME/OpenBot/Agents}"
STRICT="${1:-}"

if [ ! -d "$OPENBOT_AGENTS_DIR" ]; then
  echo "[OpenBot Sync] Skipped: $OPENBOT_AGENTS_DIR not found."
  exit 0
fi

python3 - "$AGENT_OS_DIR/skills" "$OPENBOT_AGENTS_DIR" "$STRICT" <<'PYEOF'
import hashlib
import json
import os
import shutil
import sys
from pathlib import Path

skills_root = Path(sys.argv[1])
agents_root = Path(sys.argv[2])
strict = sys.argv[3] == "--strict"

def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

agent_os_skills = {}
for skill_md in sorted(skills_root.glob("*/SKILL.md")):
    slug = skill_md.parent.name
    agent_os_skills[slug] = {
        "dir": skill_md.parent,
        "sha": sha256_file(skill_md),
    }

checked = 0
synced_unmanaged = 0
drift = {}
corrupted = []

for agent_dir in sorted(agents_root.glob("agent-*")):
    if not agent_dir.is_dir():
        continue
    lock_path = agent_dir / ".openbot" / "skills-lock.json"
    locked_by_slug = {}
    if lock_path.is_file():
        data = json.loads(lock_path.read_text(encoding="utf-8"))
        for entry in data.get("skills", {}).values():
            slug = entry.get("slug")
            if slug:
                locked_by_slug[slug] = entry

    for slug, src in agent_os_skills.items():
        if slug.startswith("openbot-"):
            continue
        agents_copy = agent_dir / ".agents" / "skills" / slug / "SKILL.md"
        claude_copy = agent_dir / ".claude" / "skills" / slug / "SKILL.md"

        if slug in locked_by_slug:
            checked += 1
            entry = locked_by_slug[slug]
            lock_sha = entry.get("files", {}).get("SKILL.md", "")
            for copy_path in (agents_copy, claude_copy):
                if not copy_path.is_file() or sha256_file(copy_path) != lock_sha:
                    corrupted.append(f"{agent_dir.name}/{slug} ({copy_path})")
            if src["sha"] != lock_sha:
                key = (slug, entry.get("skillId", ""), str(entry.get("version", "?")))
                drift.setdefault(key, []).append(agent_dir.name)
        else:
            # Unmanaged folder already present in agent workspace (never touches openbot-*)
            updated = False
            for target_dir in (agents_copy.parent, claude_copy.parent):
                if target_dir.is_dir() and not target_dir.is_symlink():
                    shutil.copytree(src["dir"], target_dir, dirs_exist_ok=True)
                    updated = True
            if updated:
                synced_unmanaged += 1

print(f"=== OpenBot Sync ({agents_root}) ===")
print(f"[OK]   Verified {checked} locked agent-os skill installs against .openbot/skills-lock.json.")
if synced_unmanaged:
    print(f"[OK]   Updated {synced_unmanaged} unmanaged workspace copies.")
if corrupted:
    print("[WARN] Disk/lock mismatch detected (do not edit installed copies directly):")
    for item in corrupted:
        print(f"       - {item}")
if drift:
    print("[ACTION NEEDED] Source changed in ~/agent-os/skills/; publish via openbot.revise_skill + install_local_skill:")
    for (slug, skill_id, ver), agents in sorted(drift.items()):
        print(f"       - {slug} ({skill_id} v{ver}) -> {', '.join(agents)}")
    if strict:
        sys.exit(1)
elif not corrupted:
    print("[OK]   Zero drift between ~/agent-os/skills/ and OpenBot locked skills.")
PYEOF
