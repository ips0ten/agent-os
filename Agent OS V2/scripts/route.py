"""ينفذ اختيار المسار وتعيين مالك المخرج المسجل."""
import argparse
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GREETINGS = {
    "hi", "hello", "hey", "good morning", "good evening",
    "مرحبا", "اهلا", "السلام عليكم", "صباح الخير", "مساء الخير",
}


def choose_route(message, deliverable, owners):
    """يختار fast لتحية صرفة فقط ويعامل بقية المدخلات كعمل كامل."""
    normalized = unicodedata.normalize("NFC", message).casefold()
    normalized = re.sub(r"[\u064b-\u065f\u0670ـ]", "", normalized)
    normalized = normalized.replace("أ", "ا").strip().rstrip("!?؟.！").strip()
    greeting = " ".join(normalized.split()) in GREETINGS
    tier = "fast" if greeting and deliverable is None else "deep"
    return {"tier": tier, "owner": owners[deliverable] if deliverable else None}


def main():
    owners = json.loads((ROOT / "config/routes.json").read_text(encoding="utf-8"))
    parser = argparse.ArgumentParser(description="تحديد مسار Agent OS V2 ومالك المخرج.")
    parser.add_argument("message", help="الطلب الكامل مع سياقه عند الحاجة")
    parser.add_argument("--deliverable", choices=owners, help="معرّف المخرج من الفهرس")
    args = parser.parse_args()
    print(json.dumps(choose_route(args.message, args.deliverable, owners), ensure_ascii=False))


if __name__ == "__main__":
    main()
