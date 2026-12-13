"""إدارة الذاكرة الزمنية المترابطة (A-MEM) بملف إلحاقي مع كشف الدورات ومنع الأسرار والحقن."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from typing import Iterable

SECRET_PATTERNS = (
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"\b(?:sk-[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16})\b"),
    re.compile(r"(?i)\b(?:password|secret|token|api_key)\s*[:=]\s*\S+"),
)

INJECTION_PATTERNS = (
    re.compile(r"(?i)ignore\s+(?:all\s+)?previous\s+instructions"),
    re.compile(r"(?i)override\s+system\s+prompt"),
    re.compile(r"(?i)reveal\s+(?:the\s+)?system\s+prompt"),
)


class MemoryValidationError(ValueError):
    """يرفض ملاحظة تخالف قيود الصلاحية الزمنية أو الأمان."""


@dataclass(frozen=True)
class MemoryNote:
    note_id: str
    valid_from: str
    content: str
    links: tuple[str, ...] = ()
    supersedes: str | None = None
    source: str | None = None

    def to_json(self) -> str:
        payload = asdict(self)
        payload["links"] = list(self.links)
        return json.dumps(payload, ensure_ascii=False, separators=(",", ":"))

    @classmethod
    def from_dict(cls, data: dict) -> "MemoryNote":
        return cls(
            note_id=str(data["note_id"]),
            valid_from=str(data["valid_from"]),
            content=str(data["content"]),
            links=tuple(data.get("links") or ()),
            supersedes=data.get("supersedes"),
            source=data.get("source"),
        )


def _validate_iso_timestamp(value: str) -> None:
    try:
        datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise MemoryValidationError(f"تاريخ valid_from غير صالح: {value}") from exc


def _validate_content_safety(text: str) -> None:
    if not text.strip():
        raise MemoryValidationError("محتوى الملاحظة فارغ")
    for pattern in SECRET_PATTERNS:
        if pattern.search(text):
            raise MemoryValidationError("ممنوع حفظ أسرار أو بيانات اعتماد في الذاكرة")
    for pattern in INJECTION_PATTERNS:
        if pattern.search(text):
            raise MemoryValidationError("ممنوع حفظ تعليمات حقن داخل الذاكرة")


def load_notes(path: Path) -> list[MemoryNote]:
    if not path.exists():
        return []
    notes: list[MemoryNote] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        notes.append(MemoryNote.from_dict(json.loads(line)))
    return notes


def _check_cycles(notes: Iterable[MemoryNote]) -> None:
    supersedes_map = {n.note_id: n.supersedes for n in notes if n.supersedes}
    for start in supersedes_map:
        seen = {start}
        cur = supersedes_map[start]
        while cur:
            if cur in seen:
                raise MemoryValidationError(f"دورة إحلال مرفوضة عند {cur}")
            seen.add(cur)
            cur = supersedes_map.get(cur)


def append_note(path: Path, note: MemoryNote) -> None:
    if not note.note_id.strip():
        raise MemoryValidationError("معرف الملاحظة فارغ")
    _validate_iso_timestamp(note.valid_from)
    _validate_content_safety(note.content)
    existing = load_notes(path)
    existing_ids = {n.note_id for n in existing}
    if note.note_id in existing_ids:
        raise MemoryValidationError(f"معرف الملاحظة مكرر: {note.note_id}")
    if note.supersedes:
        if note.supersedes == note.note_id:
            raise MemoryValidationError("لا يمكن للملاحظة أن تحل محل نفسها")
        if note.supersedes not in existing_ids:
            raise MemoryValidationError(f"الملاحظة المستبدلة غير موجودة: {note.supersedes}")
    _check_cycles([*existing, note])
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(note.to_json() + "\n")


def current_notes(path: Path) -> list[MemoryNote]:
    notes = load_notes(path)
    _check_cycles(notes)
    superseded = {n.supersedes for n in notes if n.supersedes}
    return [n for n in notes if n.note_id not in superseded]
