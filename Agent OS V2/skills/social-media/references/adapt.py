"""يُكيّف بطاقة أصل محلية إلى مسودات JSON، دون معالجة الوسائط أو نشرها."""

import argparse
import json
from pathlib import Path


PLATFORMS = {
    "instagram": "instagram.md",
    "tiktok": "tiktok.md",
    "youtube": "youtube.md",
    "facebook": "facebook.md",
    "x": "x.md",
    "linkedin": "linkedin.md",
    "whatsapp-channels": "whatsapp/channels.md",
    "whatsapp-business": "whatsapp/business.md",
    "threads": "threads.md",
    "snapchat": "snapchat.md",
    "pinterest": "pinterest.md",
    "reddit": "reddit.md",
    "bluesky": "bluesky.md",
    "mastodon": "mastodon.md",
}
REFERENCES = Path(__file__).resolve().parent / "platforms"

# WhatsApp Business: لا يُرفع حجب مسودة الرد الفردي إلا بإثبات موافقة المستلم،
# حتى لو توفرت أرقام قياس.
BLOCKED_STATUS = {"whatsapp-business": "مسودة محجوبة: موافقة المستلمين غير مؤكدة"}


def metric_value(metric, sample):
    if "percent_field" in metric:
        value = sample.get(metric["percent_field"])
        return value if type(value) in (int, float) and 0 <= value <= 100 else None
    numerator = sample.get(metric["numerator"])
    denominator = sample.get(metric["denominator"])
    if type(numerator) is int and type(denominator) is int and numerator >= 0 and denominator > 0:
        return round(100 * numerator / denominator, 2)
    return None


def adapt(asset, platform, sample):
    document = (REFERENCES / PLATFORMS[platform]).read_text(encoding="utf-8")
    recipe = json.loads(document.split("\n```json\n", 1)[1].split("\n```", 1)[0])
    metric = recipe["metric"]
    percent = metric_value(metric, sample)
    return {
        **recipe,
        "asset_id": asset["id"],
        "platform": platform,
        "packaging": recipe["packaging"].format_map({**asset, "count": len(asset["steps"])}),
        "metric": {**metric, "window_days": 7, "percent": percent},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("asset", type=Path, metavar="ASSET.json")
    parser.add_argument("platforms", nargs="+", metavar="PLATFORM", help="، ".join(PLATFORMS))
    parser.add_argument("--measurements", type=Path, metavar="METRICS.json",
                        help="قراءات محلية مفصولة حسب المنصة للنافذة المحددة، إن وجدت.")
    args = parser.parse_args()
    for platform in args.platforms:
        if platform not in PLATFORMS:
            parser.error(f"منصة غير مغطاة: {platform}")
    if len(set(args.platforms)) != len(args.platforms):
        parser.error("اذكر كل منصة مرة واحدة.")

    try:
        asset = json.loads(args.asset.read_text(encoding="utf-8"))
        measurements = (json.loads(args.measurements.read_text(encoding="utf-8"))
                        if args.measurements else {})
        rights = asset.get("rights", {})
        if not isinstance(rights, dict):
            raise ValueError("حقوق الأصل يجب أن تكون سجلاً.")
        rights_confirmed = all(rights.get(kind) in ("مملوك", "مرخّص للوجهات المطلوبة")
                               for kind in ("image", "audio", "text"))
        plans = []
        for platform in args.platforms:
            if platform in BLOCKED_STATUS:
                status = BLOCKED_STATUS[platform]
            elif rights_confirmed:
                status = "مسودة للمراجعة"
            else:
                status = "مسودة محجوبة: حقوق الأصل غير مؤكدة"
            plans.append({**adapt(asset, platform, measurements.get(platform, {})), "status": status})
        print(json.dumps({"output": "social-platform-growth-plan", "asset": asset, "plans": plans},
                         ensure_ascii=False, indent=2))
    except (AttributeError, IndexError, KeyError, OSError, TypeError, ValueError) as error:
        parser.error(f"تعذر إنشاء المسودة من الملفات المحلية: {error}")


if __name__ == "__main__":
    main()
