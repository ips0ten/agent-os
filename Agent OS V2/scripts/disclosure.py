"""سياسة محلية صريحة لكشف موارد الحزمة حسب المخرج المختار."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TIERS = {"0": 0, "1": 1, "2": 2}


def disclosure(deliverable: str, ceiling: str = "2", root: Path = ROOT) -> dict:
    """Return only resources applicable to the already-selected deliverable.

    Tier 0 is routing instructions, Tier 1 is the index, and Tier 2 opens the
    registered owner's SKILL.md plus explicitly selected matching resources.
    This helper does not classify natural language or establish host integration.
    """
    if ceiling not in TIERS:
        raise ValueError("tier ceiling must be 0, 1, or 2")
    package = root.resolve(strict=True)
    index_path = package / "INDEX.md"
    if TIERS[ceiling] < 1:
        return {"deliverable": deliverable, "ceiling": ceiling, "files": []}
    index_path = _inside(package, index_path)
    if not index_path.is_file():
        raise ValueError("package INDEX.md is missing")

    owners = _owners_from_index(index_path.read_text(encoding="utf-8"))
    owner = owners.get(deliverable)
    files = ["INDEX.md"]
    if owner and TIERS[ceiling] >= 2:
        skill_dir = _inside(package, package / "skills" / owner)
        skill_file = _inside(package, skill_dir / "SKILL.md")
        if not skill_file.is_file():
            raise ValueError(f"registered skill is missing: {owner}")
        files.append(skill_file.relative_to(package).as_posix())
        # Do not enumerate or read the skill's resources unless caller names one.
    return {"deliverable": deliverable, "owner": owner, "ceiling": ceiling, "files": files}


def open_resource(deliverable: str, resource: str, ceiling: str = "2", root: Path = ROOT) -> str:
    """Read one explicitly requested resource inside the selected skill only."""
    result = disclosure(deliverable, ceiling, root)
    if TIERS[ceiling] < 2 or not result.get("owner"):
        raise ValueError("requested resource is above the disclosure ceiling or has no owner")
    package = root.resolve(strict=True)
    skill_dir = _inside(package, package / "skills" / result["owner"])
    target = _inside(skill_dir, skill_dir / resource)
    if target == skill_dir or not target.is_file():
        raise ValueError("resource must name a file inside the selected skill")
    return target.read_text(encoding="utf-8")


def _inside(boundary: Path, target: Path) -> Path:
    resolved = target.resolve(strict=False)
    if not resolved.is_relative_to(boundary):
        raise ValueError("path escapes package boundary")
    return resolved


def _owners_from_index(text: str) -> dict[str, str]:
    owners = {}
    for line in text.splitlines():
        if not line.startswith("| `"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) < 2:
            continue
        deliverable = cells[0].strip("`")
        if deliverable.startswith("معرّف"):
            continue
        import re
        match = re.search(r"\]\(skills/([^/]+)/SKILL\.md\)", cells[1])
        if match:
            if deliverable in owners:
                raise ValueError(f"duplicate deliverable: {deliverable}")
            owners[deliverable] = match.group(1)
    return owners


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("deliverable", help="registered output id, selected elsewhere")
    parser.add_argument("--ceiling", choices=TIERS, default="2")
    parser.add_argument("--resource", help="explicit file path relative to selected skill")
    args = parser.parse_args()
    try:
        result = disclosure(args.deliverable, args.ceiling)
        if args.resource:
            print(open_resource(args.deliverable, args.resource, args.ceiling))
        else:
            print(json.dumps(result, ensure_ascii=False))
    except (OSError, ValueError) as error:
        parser.error(str(error))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
