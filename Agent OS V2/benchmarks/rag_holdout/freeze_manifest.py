"""Create-once local SHA-256 freeze records; this tool does not certify provenance."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import sys


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def digest_file(path: Path) -> tuple[str, int]:
    h = hashlib.sha256()
    size = 0
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
            size += len(chunk)
    return h.hexdigest(), size


def build_record(root: Path, spec: dict) -> dict:
    root = root.resolve(strict=True)
    groups = spec.get("groups")
    config = spec.get("configuration")
    if not isinstance(groups, dict) or not groups or not isinstance(config, dict):
        raise ValueError("spec requires non-empty groups and configuration objects")
    items = {}
    for group, paths in sorted(groups.items()):
        if not isinstance(group, str) or not group or not isinstance(paths, list) or not paths:
            raise ValueError("each group must have a name and non-empty path list")
        entries = []
        for raw in paths:
            rel = Path(raw)
            if rel.is_absolute() or ".." in rel.parts:
                raise ValueError("input paths must be relative and contained")
            path = root / rel
            if any(part.is_symlink() for part in (path, *path.parents) if part != root.parent):
                raise ValueError("symlinks are not allowed")
            if not path.resolve(strict=False).is_relative_to(root):
                raise ValueError("input paths must resolve inside root")
            if path.is_dir():
                members = sorted(p for p in path.rglob("*") if p.is_file())
                if any(p.is_symlink() for p in path.rglob("*")):
                    raise ValueError("symlinks are not allowed")
                if not members:
                    raise ValueError("empty directory input")
                for member in members:
                    entries.append(member)
            elif path.is_file():
                entries.append(path)
            else:
                raise ValueError(f"missing input for group {group}")
        if not entries:
            raise ValueError(f"empty group {group}")
        items[group] = []
        for path in entries:
            sha256, size = digest_file(path)
            member = path.relative_to(root).as_posix().encode('utf-8')
            items[group].append({"member_sha256": hashlib.sha256(member).hexdigest(),
                                 "sha256": sha256, "bytes": size})
        items[group].sort(key=lambda item: item['member_sha256'])
    return {"format": "agent-os-rag-freeze-v2", "items": items,
            "configuration_sha256": hashlib.sha256(canonical(config)).hexdigest()}


def record_hash(record: dict) -> str:
    return hashlib.sha256(canonical(record)).hexdigest()


def create(root: Path, spec_path: Path, output: Path) -> str:
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    record = build_record(root, spec)
    payload = canonical(record) + b"\n"
    output.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "wb") as stream:
        stream.write(payload)
        stream.flush()
        os.fsync(stream.fileno())
    return record_hash(record)


def verify(root: Path, spec_path: Path, record_path: Path, expected: str) -> bool:
    record = json.loads(record_path.read_text(encoding="utf-8"))
    if record_hash(record) != expected.lower():
        raise ValueError("external record digest mismatch")
    current = build_record(root, json.loads(spec_path.read_text(encoding="utf-8")))
    if current != record:
        raise ValueError("inputs changed, missing, or configuration differs")
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("create", "verify"):
        p = sub.add_parser(name)
        p.add_argument("--root", type=Path, required=True)
        p.add_argument("--spec", type=Path, required=True)
        p.add_argument("--record", type=Path, required=True)
        if name == "verify":
            p.add_argument("--sha256", required=True)
    args = parser.parse_args()
    try:
        if args.command == "create":
            print(create(args.root, args.spec, args.record))
        else:
            verify(args.root, args.spec, args.record, args.sha256)
            print("verified: inputs match externally pinned record digest")
        return 0
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"freeze_manifest: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
