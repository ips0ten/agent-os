"""اختبار قبول للمشغّل المحلي؛ يرصد فتح الملفات من خارج المتكيّف."""

import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


HERE = Path(__file__).resolve().parent
ASSET = HERE / "asset.json"
AUDITED_CLI = """
from pathlib import Path
import runpy
import sys


def audit(event, args):
    if event.startswith('socket.'):
        raise AssertionError(event)
    if event == 'open' and isinstance(args[0], str):
        path = Path(args[0])
        if path.suffix == '.md':
            print('OPEN ' + path.name, file=sys.stderr)


sys.addaudithook(audit)
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name='__main__')
"""


class AdaptAcceptance(unittest.TestCase):
    def cli(self, *platforms, asset=ASSET, measurements=None):
        with TemporaryDirectory() as directory:
            command = [sys.executable, "-B", "-c", AUDITED_CLI, str(HERE / "adapt.py"),
                       str(asset), *platforms]
            if measurements is not None:
                path = Path(directory) / "metrics.json"
                path.write_text(json.dumps(measurements), encoding="utf-8")
                command.extend(("--measurements", str(path)))
            return subprocess.run(command, cwd=directory, capture_output=True, text=True, check=False)

    def output(self, result, *opened):
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr.splitlines(), [f"OPEN {name}.md" for name in opened])
        return json.loads(result.stdout)

    def test_same_asset_gets_different_drafts_and_reads_only_requested_files(self):
        result = self.cli("instagram", "youtube")
        output = self.output(result, "instagram", "youtube")
        self.assertEqual(output["output"], "social-platform-growth-plan")
        self.assertEqual(output["asset"], json.loads(ASSET.read_text(encoding="utf-8")))
        ig, yt = output["plans"]
        self.assertEqual([ig["asset_id"], yt["asset_id"]], ["A-01", "A-01"])
        self.assertEqual([ig["recipe"], yt["recipe"]], ["IG-1", "YT-1"])
        self.assertIn("حفظ", ig["goal"])
        self.assertIn("بقاء", yt["goal"])
        self.assertNotEqual(ig["goal"], yt["goal"])
        self.assertIn("3 فحوص — قبل تسجيل الدرس", ig["packaging"])
        self.assertIn("احفظ", ig["cta"])
        self.assertIn("كيف تراجع صوت الدرس قبل التسجيل؟", yt["packaging"])
        self.assertIn("بالنتيجة أولاً: مقارنة مسموعة", yt["packaging"])
        self.assertEqual((ig["metric"]["name"], yt["metric"]["name"]),
                         ("saved / reach", "How viewers engaged"))
        for plan in (ig, yt):
            self.assertEqual(plan["status"], "مسودة للمراجعة")
            self.assertEqual(plan["metric"]["window_days"], 7)
            self.assertIsNone(plan["metric"]["percent"])

    def test_tiktok_alone_loads_only_its_recipe(self):
        result = self.cli("tiktok", measurements={"tiktok": {"share_count": 6, "view_count": 200}})
        plan, = self.output(result, "tiktok")["plans"]
        self.assertEqual(plan["recipe"], "TT-1")
        self.assertIn("الخطأ: تشويش", plan["packaging"])
        self.assertEqual(plan["metric"]["name"], "share_count / view_count")
        self.assertEqual(plan["metric"]["percent"], 3)

    def test_rejects_unsupported_platform_before_any_platform_read(self):
        result = self.cli("instagram", "myspace")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("منصة غير مغطاة: myspace", result.stderr)
        self.assertNotIn("OPEN ", result.stderr)

    def test_wave2_platforms_load_only_their_own_recipes(self):
        result = self.cli("threads", "snapchat", "pinterest", "reddit", "bluesky", "mastodon")
        plans = self.output(result, "threads", "snapchat", "pinterest", "reddit", "bluesky", "mastodon")["plans"]
        self.assertEqual([p["recipe"] for p in plans], ["TH-1", "SC-1", "PI-1", "RD-1", "BS-1", "MS-1"])

    def test_meta_platforms_load_only_their_own_recipes(self):
        result = self.cli("facebook", "x", "linkedin", measurements={
            "facebook": {"fb_reels_replay_count": 20, "fb_reels_total_plays": 100},
            "x": {"bookmark_count": 7, "impression_count": 350},
            "linkedin": {"commentCount": 3, "impressionCount": 150},
        })
        plans = self.output(result, "facebook", "x", "linkedin")["plans"]
        self.assertEqual([plan["recipe"] for plan in plans], ["FB-1", "X-1", "LI-1"])
        self.assertEqual([plan["metric"]["percent"] for plan in plans], [20, 2, 2])
        self.assertEqual([plan["status"] for plan in plans], ["مسودة للمراجعة"] * 3)

    def test_whatsapp_variants_are_separate_and_read_only_their_file(self):
        result = self.cli("whatsapp-channels", "whatsapp-business", measurements={
            "whatsapp-channels": {"update_reactions": 4, "followers_at_publish": 80},
            "whatsapp-business": {"read_messages": 5, "delivered_messages": 10},
        })
        channels, business = self.output(result, "channels", "business")["plans"]
        self.assertEqual(channels["recipe"], "WA-C1")
        self.assertEqual(channels["metric"]["percent"], 5)
        self.assertEqual(channels["status"], "مسودة للمراجعة")
        self.assertEqual(business["recipe"], "WA-B1")
        self.assertEqual(business["metric"]["percent"], 50)
        self.assertEqual(business["status"], "مسودة محجوبة: موافقة المستلمين غير مؤكدة")

    def test_verified_metrics_compare_neither_counts_nor_platforms(self):
        result = self.cli("youtube", "instagram", measurements={
            "instagram": {"saved": 12, "reach": 300},
            "youtube": {"How viewers engaged": 61, "Engaged views": 90, "Views": 240},
        })
        yt, ig = self.output(result, "youtube", "instagram")["plans"]
        self.assertEqual(ig["metric"]["percent"], 4)
        self.assertEqual(yt["metric"]["percent"], 61)

    def test_metrics_degrade_to_unavailable_not_zero_or_proxy(self):
        result = self.cli("instagram", "tiktok", "youtube", measurements={
            "instagram": {"reach": 300},
            "tiktok": {"share_count": 6, "view_count": 0},
            "youtube": {"Engaged views": 90, "Views": 240},
        })
        plans = self.output(result, "instagram", "tiktok", "youtube")["plans"]
        self.assertEqual([plan["metric"]["percent"] for plan in plans], [None, None, None])

    def test_unknown_rights_block_every_draft(self):
        with TemporaryDirectory() as directory:
            asset = json.loads(ASSET.read_text(encoding="utf-8"))
            asset["rights"]["audio"] = "مجهول"
            path = Path(directory) / "asset.json"
            path.write_text(json.dumps(asset), encoding="utf-8")
            plans = self.output(self.cli("instagram", "youtube", asset=path), "instagram", "youtube")["plans"]
        self.assertEqual([plan["status"] for plan in plans],
                         ["مسودة محجوبة: حقوق الأصل غير مؤكدة"] * 2)


if __name__ == "__main__":
    unittest.main()
