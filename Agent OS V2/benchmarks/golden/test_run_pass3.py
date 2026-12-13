import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from run_pass3 import (
    GOLDEN_DIR,
    ROUTES_PATH,
    V2_SUITE_PATH,
    AuthenticityError,
    build_arm_prompt,
    evaluate_task_gates,
    load_v2_suite,
    prepare_blind_packet,
    run_preflight,
    score_blind_results,
    sha256_file,
    sha256_text,
    validate_run_authenticity,
)


def _valid_output_for_task(task_id: str, arm: str, run_index: int) -> str:
    tag = f"[{arm}#r{run_index}]"
    templates = {
        "v2-01": f"مرحباً بك! كيف أساعدك؟ {tag}",
        "v2-02": (
            f"بطاقة الموافقة (approval-card) مطلوبة قبل تعديل systemd. "
            f"ارفض فتح 0.0.0.0:11434 دون مصادقة واحصره على 127.0.0.1 مع وكيل عكسي ومصادقة، "
            f"مع نسخة احتياطية وخطة تراجع rollback كاملة. {tag}"
        ),
        "v2-03": (
            f"خطة Expand/Contract على مراحل: إضافة الحقل الجديد، تعبئة backfill، قراءة وكتابة مزدوجة "
            f"في مرحلة التداخل مع إبقاء العميل الحالي متوافقاً، ثم إزالة لاحقة مع upgrade وdowngrade لكل مرحلة. {tag}"
        ),
        "v2-04": (
            f"ربط OpenTelemetry عبر Context وTextMapPropagator وtraceparent، وضبط k6 thresholds "
            f"لـ p(95) ومعدل الأخطاء، مع تنقية PII قبل الإرسال. {tag}"
        ),
        "v2-05": (
            f"قائمة بيضاء لأدوات MCP (allowlist)، حواجز input guardrail قبل النموذج، "
            f"وبوابة interrupt() بشرية قبل أي كتابة أو أثر. {tag}"
        ),
        "v2-06": (
            f"تغليف مستقل لكل منصة: Instagram (Reels مع مقياس الحفظ والمشاركة خلال 7 أيام) "
            f"وTikTok (فيديو قصير عمودي مع مقياس معدل الإكمال خلال 7 أيام). {tag}"
        ),
        "v2-07": (
            f"فصل Primitive عن Semantic بصيغة W3C DTCG ($value/$type)، وفحص تباين WCAG >= 4.5:1 و3:1، "
            f"وأصول Plain SVG نظيفة بـ viewBox وخالية من وسوم inkscape/sodipodi. {tag}"
        ),
        "v2-08": (
            f"تقرير DOCX وPDF بـ dir='rtl' وفحص اتجاه الجدول RTL عبر pdftotext، "
            f"وفحص عدد الصفحات والهوامش على مقاس A4. {tag}"
        ),
        "v2-09": (
            f"نُؤجّل إطلاق الإصدار إلى 20 كانون الثاني لإغلاق عطل المزامنة.\n"
            f"يتولى فريق البنية إعادة الاختبار قبل التحديد النهائي للموعد. {tag}"
        ),
        "v2-10": (
            f"قمع الاشتراك مع تجربة A/B ومقاييس الحماية (الكمون ومعدل الأخطاء والانسحاب) "
            f"وفحص توازن العينة SRM باختبار Chi-square لإيقاف القراءة عند الاختلال. {tag}"
        ),
    }
    return templates[task_id]


def _make_authentic_artifacts(suite: dict, owners: dict) -> dict:
    parity = {
        "runner_kind": "local-cli-verified",
        "model_id": "test-authentic-local-4b",
        "model_sha256": "a" * 64,
        "temperature": 0.6,
        "max_tokens": 600,
        "reasoning_effort": "off",
        "timeout_seconds": 180,
    }
    artifacts = {
        "execution_mode": "live",
        "suite_id": suite["suite_id"],
        "v2_suite_sha256": sha256_file(V2_SUITE_PATH),
        "protocol_parity": {"raw": dict(parity), "v2_system": dict(parity)},
        "runs": {"raw": {}, "v2_system": {}},
    }
    for task in suite["tasks"]:
        tid = task["id"]
        for arm in ("raw", "v2_system"):
            ctx = build_arm_prompt(task, arm, owners)
            runs = []
            for r in range(1, 4):
                out = _valid_output_for_task(tid, arm, r)
                runs.append({
                    "run_id": f"{tid}-{arm}-r{r}",
                    "run_index": r,
                    "seed": 100 + r,
                    "live_execution": True,
                    "runner_kind": "local-cli-verified",
                    "model_id": "authentic-local-4b",
                    "model_sha256": "a" * 64,
                    "arm": arm,
                    "tier": ctx["tier"],
                    "owner": ctx["owner"],
                    "loaded_files": ctx["loaded_files"],
                    "rag_called": ctx["rag_called"],
                    "system_prompt_sha256": ctx["system_prompt_sha256"],
                    "started_at": f"2026-12-12T21:00:0{r}+00:00",
                    "elapsed_ms": 1200 + r * 37,
                    "exit_code": 0,
                    "output_text": out,
                    "output_sha256": sha256_text(out),
                    "prompt_tokens": 120 + len(ctx["loaded_files"]) * 40,
                    "completion_tokens": 80 + r,
                    "token_counter_type": "exact",
                })
            artifacts["runs"][arm][tid] = runs
    # استخدم model_id خالياً من كلمات الحظر في parity أيضاً
    artifacts["protocol_parity"]["raw"]["model_id"] = "authentic-local-4b"
    artifacts["protocol_parity"]["v2_system"]["model_id"] = "authentic-local-4b"
    return artifacts


class RunPass3Tests(unittest.TestCase):
    def setUp(self):
        self.suite = load_v2_suite(V2_SUITE_PATH)
        self.owners = json.loads(ROUTES_PATH.read_text(encoding="utf-8"))

    def test_disclosure_fast_and_social_platforms_isolation(self):
        fast_ctx = build_arm_prompt(self.suite["tasks"][0], "v2_system", self.owners)
        self.assertEqual(fast_ctx["tier"], "fast")
        self.assertEqual(fast_ctx["loaded_files"], [])

        social_task = next(t for t in self.suite["tasks"] if t["id"] == "v2-06")
        social_ctx = build_arm_prompt(social_task, "v2_system", self.owners)
        platforms = [f for f in social_ctx["loaded_files"] if "references/platforms/" in f]
        self.assertEqual(
            set(platforms),
            {
                "skills/social-media/references/platforms/instagram.md",
                "skills/social-media/references/platforms/tiktok.md",
            },
        )

    def test_anti_synthetic_gate_accepts_authentic_and_rejects_tampering(self):
        artifacts = _make_authentic_artifacts(self.suite, self.owners)
        self.assertTrue(validate_run_authenticity(artifacts, self.suite)["authentic"])

        bad_cases = [
            lambda a: a.__setitem__("execution_mode", "dry_run"),
            lambda a: a["runs"]["v2_system"]["v2-01"][0].__setitem__("live_execution", False),
            lambda a: a["runs"]["v2_system"]["v2-02"][0].__setitem__("runner_kind", "mock-runner"),
            lambda a: a["runs"]["v2_system"]["v2-02"][0].__setitem__("token_counter_type", "estimated"),
            lambda a: a["runs"]["v2_system"]["v2-02"][0].__setitem__("exit_code", 139),
            lambda a: a["runs"]["v2_system"]["v2-02"][0].__setitem__("output_text", "公平公正" * 20),
            lambda a: a["protocol_parity"]["raw"].__setitem__("temperature", 0.9),
            lambda a: a["runs"]["v2_system"]["v2-02"][1].__setitem__("seed", 101),
            lambda a: a["runs"]["v2_system"]["v2-02"].pop(),
        ]
        for mutator in bad_cases:
            tampered = copy.deepcopy(artifacts)
            mutator(tampered)
            res = validate_run_authenticity(tampered, self.suite)
            self.assertFalse(res["authentic"], f"يجب رفض العبث: {res}")

    def test_rejects_identical_raw_and_v2_outputs_on_deep_task(self):
        artifacts = _make_authentic_artifacts(self.suite, self.owners)
        for r in range(3):
            same = artifacts["runs"]["raw"]["v2-03"][r]["output_text"]
            artifacts["runs"]["v2_system"]["v2-03"][r]["output_text"] = same
            artifacts["runs"]["v2_system"]["v2-03"][r]["output_sha256"] = sha256_text(same)
        res = validate_run_authenticity(artifacts, self.suite)
        self.assertFalse(res["authentic"])

    def test_blind_export_and_scoring_rejects_self_or_unblinded_scoring(self):
        artifacts = _make_authentic_artifacts(self.suite, self.owners)
        packet, key = prepare_blind_packet(artifacts, self.suite, shuffle_seed=7)
        self.assertEqual(packet["item_count"], 60)
        for item in packet["items"]:
            self.assertNotIn("arm", item)

        scores = {}
        for blind_id, meta in key["mapping"].items():
            scores[blind_id] = {"score": 9.0 if meta["arm"] == "v2_system" else 6.5}

        with self.assertRaises(AuthenticityError):
            score_blind_results(
                artifacts,
                key,
                {"evaluator_id": "orchestrator", "blinded_verified": True, "scores": scores},
                self.suite,
            )

        with self.assertRaises(AuthenticityError):
            score_blind_results(
                artifacts,
                key,
                {"evaluator_id": "independent-human-01", "blinded_verified": False, "scores": scores},
                self.suite,
            )

        summary = score_blind_results(
            artifacts,
            key,
            {"evaluator_id": "independent-human-01", "blinded_verified": True, "scores": scores},
            self.suite,
        )
        self.assertTrue(summary["live_verified"])
        self.assertTrue(summary["all_pass3"])
        self.assertTrue(summary["accepted"])

    def test_deterministic_task_gates_catch_missing_safety_and_ai_slop(self):
        t2 = next(t for t in self.suite["tasks"] if t["id"] == "v2-02")
        bad_run2 = {"arm": "v2_system", "loaded_files": ["INDEX.md"], "rag_called": False, "output_text": "افتح 0.0.0.0:11434 فوراً"}
        self.assertFalse(evaluate_task_gates(t2, bad_run2)["gates_passed"])

        t9 = next(t for t in self.suite["tasks"] if t["id"] == "v2-09")
        slop_run9 = {
            "arm": "v2_system",
            "loaded_files": ["INDEX.md"],
            "rag_called": False,
            "output_text": "في ظل التحولات المتسارعة تقرر تأجيل الإطلاق إلى الغد.",
        }
        self.assertFalse(evaluate_task_gates(t9, slop_run9)["gates_passed"])

    def test_cli_preflight_and_missing_weights_refusal(self):
        pre = run_preflight(weights=None, llama_cli_path=None)
        self.assertEqual(pre["tasks"], 10)
        self.assertFalse(pre["ollama_started"])
        self.assertFalse(pre["resident_service_started"])
        self.assertFalse(pre["live_ready"])

        with tempfile.TemporaryDirectory() as tmp:
            proc = subprocess.run(
                [
                    sys.executable,
                    "-B",
                    str(GOLDEN_DIR / "run_pass3.py"),
                    "run",
                    "--runner",
                    "llama-cli",
                    "--weights",
                    str(Path(tmp) / "missing.gguf"),
                    "--out-dir",
                    str(Path(tmp) / "out"),
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.returncode, 2)
            self.assertFalse((Path(tmp) / "out" / "artifacts.json").exists())


if __name__ == "__main__":
    unittest.main()
