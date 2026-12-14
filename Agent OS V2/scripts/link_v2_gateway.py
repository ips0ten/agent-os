#!/usr/bin/env python3
"""ربط آمن وغير متعارض لمهارة البوابة الواحدة agent-os-v2 مع دعم المعاينة والتراجع."""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

V2_ROOT = Path(__file__).resolve().parents[1]
SKILL_NAME = "agent-os-v2"
DEFAULT_SOURCE_SKILL = V2_ROOT / "adapters" / "portable" / SKILL_NAME / "SKILL.md"
DEFAULT_TARGET_SUBPATHS = (
    ".agents/skills",
    ".claude/skills",
    ".codex/skills",
    ".config/opencode/skills",
    ".gemini/config/skills",
)


def default_targets() -> list[Path]:
    home = Path.home()
    return [home / subpath for subpath in DEFAULT_TARGET_SUBPATHS]


def validate_source_skill(source_skill: Path) -> Path:
    resolved_skill = source_skill.resolve(strict=False)
    if not resolved_skill.is_file():
        raise ValueError(f"ملف المهارة المركزي غير موجود: {source_skill}")
    if resolved_skill.name != "SKILL.md" or resolved_skill.parent.name != SKILL_NAME:
        raise ValueError(
            f"يجب أن ينتهي المسار المصدري بـ {SKILL_NAME}/SKILL.md: {resolved_skill}"
        )
    text = resolved_skill.read_text(encoding="utf-8")
    match = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n", text, re.S)
    if not match:
        raise ValueError(f"ترويسة YAML مفقودة في {resolved_skill}")
    frontmatter = match.group(1)
    if not re.search(rf"^name:\s*['\"]?{re.escape(SKILL_NAME)}['\"]?\s*$", frontmatter, re.M):
        raise ValueError(f"حقل name في الترويسة لا يطابق {SKILL_NAME}")
    if not re.search(r"^description:\s*\S+", frontmatter, re.M):
        raise ValueError("حقل description مفقود في ترويسة المهارة")
    return resolved_skill.parent


def inspect_target(target_dir: Path, source_dir: Path) -> dict[str, str | None]:
    expanded = target_dir.expanduser()
    link_path = expanded / SKILL_NAME
    if not expanded.exists() or not expanded.is_dir():
        return {
            "target_dir": str(expanded),
            "link_path": str(link_path),
            "status": "skipped_unavailable",
            "existing_target": None,
            "detail": "مسار المهارات غير متاح (غير موجود أو ليس مجلدًا).",
        }

    if link_path.is_symlink():
        raw_target = os.readlink(link_path)
        resolved_existing = link_path.resolve(strict=False)
        if link_path.exists() and resolved_existing == source_dir:
            return {
                "target_dir": str(expanded),
                "link_path": str(link_path),
                "status": "already_linked",
                "existing_target": raw_target,
                "detail": "مرتبط مسبقًا بالمصدر المركزي نفسه.",
            }
        return {
            "target_dir": str(expanded),
            "link_path": str(link_path),
            "status": "conflict_existing_symlink",
            "existing_target": raw_target,
            "detail": "يوجد رابط رمزي مختلف؛ تُرك دون تعديل.",
        }

    if os.path.lexists(link_path):
        return {
            "target_dir": str(expanded),
            "link_path": str(link_path),
            "status": "conflict_existing_path",
            "existing_target": str(link_path),
            "detail": "يوجد مجلد أو ملف فعلي بالاسم نفسه؛ تُرك دون تعديل.",
        }

    return {
        "target_dir": str(expanded),
        "link_path": str(link_path),
        "status": "linkable",
        "existing_target": None,
        "detail": "متاح للربط غير المتعارض.",
    }


def rollback_links(
    targets: list[Path],
    source_dir: Path,
    *,
    dry_run: bool = False,
    manifest_paths: set[Path] | None = None,
) -> list[dict[str, str | None]]:
    results: list[dict[str, str | None]] = []
    for target_dir in targets:
        state = inspect_target(target_dir, source_dir)
        link_path = Path(state["link_path"])  # type: ignore[arg-type]
        if manifest_paths is not None and link_path not in manifest_paths:
            results.append(
                {
                    **state,
                    "action": "skipped_not_in_manifest",
                    "detail": "لم يُنشأ ضمن سجل التشغيل المحدد؛ تُرك دون تغيير.",
                }
            )
            continue

        if state["status"] == "already_linked":
            if dry_run:
                results.append(
                    {
                        **state,
                        "action": "would_remove",
                        "detail": "معاينة التراجع: سيُزال الرابط الرمزي المطابق للمصدر فقط.",
                    }
                )
            else:
                link_path.unlink()
                results.append(
                    {
                        **state,
                        "action": "rolled_back",
                        "detail": "أُزيل الرابط الرمزي المطابق للمصدر بنجاح.",
                    }
                )
        elif state["status"] in ("conflict_existing_symlink", "conflict_existing_path"):
            results.append(
                {
                    **state,
                    "action": "skipped_conflict_untouched",
                    "detail": "تعارض قائم لا يخص بوابة V2؛ تُرك دون لمس.",
                }
            )
        elif state["status"] == "linkable":
            results.append(
                {
                    **state,
                    "action": "absent",
                    "detail": "الرابط غير موجود أصلًا.",
                }
            )
        else:
            results.append({**state, "action": "skipped_unavailable"})
    return results


def apply_links(
    targets: list[Path],
    source_dir: Path,
    *,
    dry_run: bool = False,
) -> tuple[list[dict[str, str | None]], list[Path], str | None]:
    results: list[dict[str, str | None]] = []
    created_paths: list[Path] = []

    for target_dir in targets:
        state = inspect_target(target_dir, source_dir)
        status = state["status"]
        if status != "linkable":
            results.append({**state, "action": status})
            continue

        link_path = Path(state["link_path"])  # type: ignore[arg-type]
        if dry_run:
            results.append(
                {
                    **state,
                    "action": "would_create",
                    "detail": f"معاينة: سيُنشأ رابط رمزي إلى {source_dir}",
                }
            )
            continue

        try:
            link_path.symlink_to(source_dir, target_is_directory=True)
            created_paths.append(link_path)
            results.append(
                {
                    **state,
                    "action": "created",
                    "detail": f"أُنشئ الرابط الرمزي إلى {source_dir}",
                }
            )
        except OSError as error:
            for prior in reversed(created_paths):
                if prior.is_symlink() and prior.resolve(strict=False) == source_dir:
                    prior.unlink()
            results.append(
                {
                    **state,
                    "action": "error_rolled_back",
                    "detail": f"تعذر إنشاء الرابط ({error})؛ جرى التراجع الآمن عن الروابط المنشأة في هذه المحاولة.",
                }
            )
            return results, [], str(error)

    return results, created_paths, None


def load_manifest_created_paths(manifest_path: Path, source_dir: Path) -> set[Path]:
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    if Path(data["source_dir"]).resolve(strict=False) != source_dir:
        raise ValueError("مسار المصدر في السجل لا يطابق المصدر الحالي")
    return {
        Path(entry["link_path"])
        for entry in data.get("results", [])
        if entry.get("action") == "created"
    }


def write_manifest(manifest_path: Path, payload: dict) -> None:
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def format_text_report(payload: dict) -> str:
    lines = [
        f"وضع التنفيذ: {payload['mode']} (dry_run={payload['dry_run']})",
        f"المصدر المركزي: {payload['source_skill']}",
        f"هدف الرابط الرمزي: {payload['source_dir']}",
    ]
    for item in payload["results"]:
        lines.append(
            f"- {item['link_path']} -> {item['action']} | {item['detail']}"
        )
    if payload.get("error"):
        lines.append(f"خطأ (مع تراجع تلقائي): {payload['error']}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode_group = parser.add_mutually_exclusive_group()
    mode_group.add_argument(
        "--status",
        action="store_true",
        help="فحص حالة المسارات المستهدفة دون تعديل.",
    )
    mode_group.add_argument(
        "--rollback",
        action="store_true",
        help="تراجع آمن بإزالة روابط agent-os-v2 المطابقة للمصدر المركزي فقط.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="معاينة التغييرات دون تعديل نظام الملفات.",
    )
    parser.add_argument(
        "--source",
        type=Path,
        default=DEFAULT_SOURCE_SKILL,
        help="مسار ملف SKILL.md المركزي.",
    )
    parser.add_argument(
        "--targets",
        nargs="+",
        type=Path,
        default=None,
        help="تحديد مجلدات المهارات المستهدفة بدلاً من المسارات الافتراضية الأربعة.",
    )
    parser.add_argument(
        "--manifest",
        type=Path,
        default=None,
        help="مسار اختياري لحفظ سجل الربط أو قراءته عند التراجع.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="طباعة التقرير بصيغة JSON.",
    )
    args = parser.parse_args(argv)

    try:
        source_dir = validate_source_skill(args.source)
    except (OSError, ValueError) as error:
        print(f"فشل التحقق من المصدر: {error}", file=sys.stderr)
        return 2

    targets = args.targets if args.targets is not None else default_targets()

    error_msg: str | None = None
    if args.status:
        mode = "status"
        results = [
            {**inspect_target(t, source_dir), "action": inspect_target(t, source_dir)["status"]}
            for t in targets
        ]
    elif args.rollback:
        mode = "rollback"
        manifest_paths = None
        if args.manifest is not None:
            try:
                manifest_paths = load_manifest_created_paths(args.manifest, source_dir)
            except (OSError, ValueError, KeyError, json.JSONDecodeError) as error:
                print(f"تعذر قراءة سجل التراجع: {error}", file=sys.stderr)
                return 2
        results = rollback_links(
            targets,
            source_dir,
            dry_run=args.dry_run,
            manifest_paths=manifest_paths,
        )
    else:
        mode = "link"
        results, _, error_msg = apply_links(targets, source_dir, dry_run=args.dry_run)

    payload = {
        "mode": mode,
        "dry_run": args.dry_run,
        "skill_name": SKILL_NAME,
        "source_skill": str(args.source.resolve(strict=False)),
        "source_dir": str(source_dir),
        "results": results,
        "error": error_msg,
    }

    if args.manifest is not None and mode == "link" and not args.dry_run and error_msg is None:
        write_manifest(args.manifest, payload)

    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(format_text_report(payload))

    return 1 if error_msg else 0


if __name__ == "__main__":
    raise SystemExit(main())
