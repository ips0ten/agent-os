"""اختبارات شاملة لأرشيف الجلسات: Pinned Core، FTS5، اللقطات غير الفاقدة، تمهيد superpowers، والتشعب /tree."""

from __future__ import annotations

from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

SCRIPTS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS_DIR))

import session_archive as sa


def _make_tmp_dir() -> tempfile.TemporaryDirectory[str]:
    return tempfile.TemporaryDirectory()


class SessionArchiveTests(unittest.TestCase):
    def test_quoted_credentials_leave_no_blobs(self):
        with _make_tmp_dir() as temp:
            store = Path(temp)/'store'
            archive = sa.SessionArchive.open(store)
            for field in ('password', 'api_key', 'access_token', 'client_secret'):
                with self.assertRaises(sa.SecretDetectedError):
                    archive.append_entry(project_id='p',session_id='s',text=json.dumps({field:'private-value'}),consent=True)
            self.assertEqual(list((store/'blobs').iterdir()), [])

    def test_parent_tamper_prevents_snapshot(self):
        with _make_tmp_dir() as temp:
            store = Path(temp)/'store'
            archive = sa.SessionArchive.open(store)
            for i in range(3):
                last=archive.append_entry(project_id='p',session_id='s',text=str(i),consent=True)
            with closing(sqlite3.connect(store/'index.sqlite')) as db, db:
                db.execute('UPDATE entries SET parent_id=NULL WHERE entry_id=?',(last['entry_id'],))
            self.assertFalse(archive.verify()['ok'])
            with self.assertRaises(sa.IntegrityError):
                archive.create_pre_compaction_snapshot(project_id='p',session_id='s',consent=True)

    def test_long_tree_bootstrap(self):
        with _make_tmp_dir() as temp:
            archive=sa.SessionArchive.open(Path(temp)/'store')
            for i in range(150):
                last=archive.append_entry(project_id='p',session_id='s',text=str(i),consent=True)
            limit=sys.getrecursionlimit()
            try:
                sys.setrecursionlimit(120)
                self.assertIn(last['entry_id'],archive.tree_view(project_id='p',session_id='s')['ascii_tree'])
                archive.build_post_compaction_bootstrap(project_id='p',session_id='s')
            finally:
                sys.setrecursionlimit(limit)

    def test_byte_exact_crlf_and_utf8_roundtrip_api_and_cli(self):
        with _make_tmp_dir() as tmp:
            store = Path(tmp) / "store"
            archive = sa.SessionArchive.open(store)
            payload = (
                "السطر الأول دَقِيقٌ 🧪\r\n"
                "Line two with CRLF\r\n"
                "Lone-CR\rEnd-LF\n"
                "Arabic + English BiDi: ملف `config/routes.json` — انتهى\r\n"
            ).encode("utf-8")

            rec = archive.append_entry(
                project_id="proj-alpha",
                session_id="sess-01",
                data=payload,
                role="user",
                kind="turn",
                title="CRLF UTF8 Test",
                consent=True,
            )
            self.assertTrue(rec["has_crlf"])
            self.assertEqual(rec["byte_len"], len(payload))
            self.assertEqual(rec["payload_sha256"], hashlib.sha256(payload).hexdigest())

            fetched = archive.get_entry(project_id="proj-alpha", entry_id=rec["entry_id"])
            self.assertEqual(fetched["raw_bytes"], payload)
            self.assertIn(b"\r\n", fetched["raw_bytes"])

            proc = subprocess.run(
                [
                    sys.executable,
                    "-B",
                    str(SCRIPTS_DIR / "session_archive.py"),
                    "--store",
                    str(store),
                    "get",
                    "--project",
                    "proj-alpha",
                    "--entry-id",
                    rec["entry_id"],
                    "--raw",
                ],
                capture_output=True,
                check=True,
            )
            self.assertEqual(proc.stdout, payload)

    def test_pinned_core_never_auto_compressed_or_deleted(self):
        with _make_tmp_dir() as tmp:
            store = Path(tmp) / "store"
            archive = sa.SessionArchive.open(store)
            pin_text = "قاعدة ثابتة:\r\n1) لا تحذف سجل القرارات.\r\n2) التزم بحد 60-120 سطرًا."
            pin = archive.pin_core(
                project_id="proj-pin",
                pin_id="CORE-001",
                title="ثوابت المشروع",
                text=pin_text,
                consent=True,
            )
            self.assertTrue(pin["immutable_auto"])

            # منع الاستبدال الصامت لنفس المعرف النشط
            with self.assertRaises(sa.ArchiveError):
                archive.pin_core(
                    project_id="proj-pin",
                    pin_id="CORE-001",
                    text="محاولة طمس",
                    consent=True,
                )

            archive.append_entry(
                project_id="proj-pin",
                session_id="s1",
                text="تفاصيل تنفيذ طويلة v1.2.3 سيتم ضغط ملخصها",
                consent=True,
            )
            snap = archive.create_pre_compaction_snapshot(
                project_id="proj-pin",
                session_id="s1",
                summary_note="ملخص مضغوط يحفظ v1.2.3",
                required_anchors=["v1.2.3"],
                consent=True,
            )
            self.assertEqual(len(snap["pinned_core"]), 1)
            self.assertEqual(snap["pinned_core"][0]["text"], pin_text)
            self.assertEqual(snap["pinned_core"][0]["payload_sha256"], pin["payload_sha256"])

            boot = archive.build_post_compaction_bootstrap(project_id="proj-pin", session_id="s1")
            self.assertEqual(boot["pinned_core"][0]["text"], pin_text)
            self.assertIn(pin_text, boot["markdown"])

            # فك التثبيت يتطلب موافقة وسبباً صريحاً ويبقى في السجل التاريخي
            with self.assertRaises(sa.ConsentRequiredError):
                archive.unpin_core(project_id="proj-pin", pin_id="CORE-001", reason="test", consent=False)
            archive.unpin_core(
                project_id="proj-pin",
                pin_id="CORE-001",
                reason="انتهت المرحلة وتم استبدالها بقاعدة جديدة",
                consent=True,
            )
            self.assertEqual(archive.list_pins(project_id="proj-pin"), [])
            all_pins = archive.list_pins(project_id="proj-pin", include_unpinned=True)
            self.assertEqual(len(all_pins), 1)
            self.assertFalse(all_pins[0]["active"])

    def test_fts5_search_arabic_english_and_branch_scope(self):
        with _make_tmp_dir() as tmp:
            store = Path(tmp) / "store"
            archive = sa.SessionArchive.open(store)
            e1 = archive.append_entry(
                project_id="proj-fts",
                session_id="s1",
                branch_id="main",
                title="تَوثِيق البِداية",
                text="اعتماد أرشيف SQLite FTS5 للاسترجاع الدقيق عند الضغط",
                consent=True,
            )
            archive.fork_branch(
                project_id="proj-fts",
                session_id="s1",
                new_branch_id="feat/crlf",
                from_entry_id=e1["entry_id"],
                consent=True,
            )
            e2 = archive.append_entry(
                project_id="proj-fts",
                session_id="s1",
                branch_id="feat/crlf",
                text="اختبار Byte-Exact مع محارف CRLF وUTF-8",
                consent=True,
            )

            # بحث عربي بدون تشكيل يطابق العنوان المشكّل + المتن عبر FTS5
            ar_hits = archive.search_archive(project_id="proj-fts", query="توثيق الدقيق")
            self.assertEqual([h["entry_id"] for h in ar_hits], [e1["entry_id"]])

            # بحث خاص بالفرع لا يظهر نتائج فرع آخر
            main_hits = archive.search_archive(project_id="proj-fts", query="CRLF", branch_id="main")
            self.assertEqual(main_hits, [])
            feat_hits = archive.search_archive(project_id="proj-fts", query="CRLF", branch_id="feat/crlf")
            self.assertEqual([h["entry_id"] for h in feat_hits], [e2["entry_id"]])

            # استعلام برموز خاصة لا يكسر FTS5
            self.assertEqual(archive.search_archive(project_id="proj-fts", query='" ) * NEAR('), [])

    def test_lossless_snapshot_and_superpowers_bootstrap(self):
        with _make_tmp_dir() as tmp:
            store = Path(tmp) / "store"
            archive = sa.SessionArchive.open(store)
            b1 = "Turn 1: check src/app.py#L10-L20\r\n".encode("utf-8")
            b2 = "Turn 2: verified release v3.1.0\r\n".encode("utf-8")
            archive.pin_core(project_id="p1", pin_id="INV-1", text="لا تعدّل .ai/ يدوياً", consent=True)
            e1 = archive.append_entry(project_id="p1", session_id="s1", data=b1, role="user", consent=True)
            e2 = archive.append_entry(project_id="p1", session_id="s1", data=b2, role="assistant", consent=True)

            # رفض اللقطة إذا سقط anchor من الملخص
            with self.assertRaises(sa.ArchiveError):
                archive.create_pre_compaction_snapshot(
                    project_id="p1",
                    session_id="s1",
                    summary_note="ملخص عام بدون رقم الإصدار",
                    required_anchors=["v3.1.0"],
                    consent=True,
                )

            snap = archive.create_pre_compaction_snapshot(
                project_id="p1",
                session_id="s1",
                summary_note="ثبتنا src/app.py#L10-L20 عند v3.1.0",
                required_anchors=["src/app.py#L10-L20", "v3.1.0"],
                retrieval_pointers=[f"entry:{e1['entry_id']}", f"entry:{e2['entry_id']}"],
                consent=True,
            )
            self.assertTrue(snap["lossless"])
            self.assertEqual(snap["total_raw_bytes"], len(b1) + len(b2))

            restored = archive.restore_snapshot(project_id="p1", snapshot_id=snap["snapshot_id"])
            combined = b"".join(item["raw_bytes"] for item in restored["entries"])
            self.assertEqual(combined, b1 + b2)
            with self.assertRaises(sa.ArchiveError):
                archive.build_post_compaction_bootstrap(project_id='p1', session_id='other', snapshot_id=snap['snapshot_id'])

            boot = archive.build_post_compaction_bootstrap(
                project_id="p1",
                session_id="s1",
                active_skill="structured-memory",
                next_action="تشغيل check.py بعد الاستعادة",
                confirmed=["تثبيت v3.1.0"],
                unverified=["تكامل المضيف الحي"],
            )
            self.assertEqual(boot["bootstrap_style"], "superpowers-post-compaction")
            self.assertIn("agent_os_context", boot["markdown"])
            self.assertIn("لا تعدّل .ai/ يدوياً", boot["markdown"])
            self.assertIn(snap["snapshot_id"], boot["markdown"])
            self.assertIn("تشغيل check.py بعد الاستعادة", boot["markdown"])

    def test_tree_branching_and_path_isolation(self):
        with _make_tmp_dir() as tmp:
            store = Path(tmp) / "store"
            archive = sa.SessionArchive.open(store)
            e1 = archive.append_entry(project_id="p1", session_id="s1", text="root-1", consent=True)
            e2 = archive.append_entry(project_id="p1", session_id="s1", text="main-2", consent=True)

            # تشعب /tree من العقدة الأولى e1
            archive.fork_branch(
                project_id="p1",
                session_id="s1",
                new_branch_id="exp-a",
                from_entry_id=e1["entry_id"],
                label="تجربة بديلة",
                consent=True,
            )
            e3 = archive.append_entry(
                project_id="p1", session_id="s1", branch_id="exp-a", text="exp-a-3", consent=True
            )
            e4 = archive.append_entry(
                project_id="p1", session_id="s1", branch_id="main", text="main-4", consent=True
            )

            main_path = [x["entry_id"] for x in archive.branch_path(project_id="p1", session_id="s1", branch_id="main")]
            exp_path = [x["entry_id"] for x in archive.branch_path(project_id="p1", session_id="s1", branch_id="exp-a")]
            self.assertEqual(main_path, [e1["entry_id"], e2["entry_id"], e4["entry_id"]])
            self.assertEqual(exp_path, [e1["entry_id"], e3["entry_id"]])

            tree = archive.tree_view(project_id="p1", session_id="s1")
            self.assertEqual({b["branch_id"] for b in tree["branches"]}, {"main", "exp-a"})
            self.assertIn("/tree p1/s1", tree["ascii_tree"])
            self.assertIn("[HEAD: exp-a]", tree["ascii_tree"])
            self.assertIn("[HEAD: main]", tree["ascii_tree"])

            # منع التشعب من عقدة في جلسة أو مشروع آخر
            with self.assertRaises(sa.ArchiveError):
                archive.fork_branch(
                    project_id="p1",
                    session_id="s2",
                    new_branch_id="bad-fork",
                    from_entry_id=e1["entry_id"],
                    consent=True,
                )

    def test_append_only_permissions_and_sha_tamper_detection(self):
        with _make_tmp_dir() as tmp:
            store = Path(tmp) / "store"
            archive = sa.SessionArchive.open(store)
            e1 = archive.append_entry(project_id="p1", session_id="s1", text="alpha", consent=True)
            archive.append_entry(project_id="p1", session_id="s1", text="beta", consent=True)

            # صلاحيات خاصة 0700 للمجلد و0600 للملفات
            self.assertEqual(os.stat(store).st_mode & 0o777, 0o700)
            self.assertEqual(os.stat(store / "ledger.jsonl").st_mode & 0o777, 0o600)
            self.assertEqual(os.stat(store / "blobs" / f"{e1['payload_sha256']}.bin").st_mode & 0o777, 0o600)

            res = archive.verify()
            self.assertTrue(res["ok"], res["errors"])
            self.assertEqual(res["entries"], 2)

            # 1) عبث ببايت في blob
            blob_path = store / "blobs" / f"{e1['payload_sha256']}.bin"
            orig_blob = blob_path.read_bytes()
            blob_path.write_bytes(b"ALPHA")
            bad_blob = archive.verify()
            self.assertFalse(bad_blob["ok"])
            blob_path.write_bytes(orig_blob)
            self.assertTrue(archive.verify()["ok"])

            # 2) عبث بسجل SQLite
            with sqlite3.connect(store / "index.sqlite") as conn:
                conn.execute("UPDATE branches SET head_entry_id='tampered'")
                conn.commit()
            bad_db = archive.verify()
            self.assertFalse(bad_db["ok"])
            self.assertTrue(any("head_entry_id" in err for err in bad_db["errors"]))

            # 3) عبث بسلسلة ledger.jsonl
            ledger = store / "ledger.jsonl"
            lines = ledger.read_text(encoding="utf-8").splitlines()
            lines[0] = lines[0].replace('"alpha"', '"tampered"')
            ledger.write_text("\n".join(lines) + "\n", encoding="utf-8")
            bad_ledger = archive.verify()
            self.assertFalse(bad_ledger["ok"])

    def test_project_isolation_consent_and_secret_guardrails(self):
        with _make_tmp_dir() as tmp:
            store = Path(tmp) / "store"
            archive = sa.SessionArchive.open(store)

            # رفض أي كتابة بدون موافقة صريحة
            for fn in (
                lambda: archive.pin_core(project_id="pa", pin_id="p1", text="ok", consent=False),
                lambda: archive.append_entry(project_id="pa", session_id="s1", text="ok", consent=False),
                lambda: archive.fork_branch(project_id="pa", session_id="s1", new_branch_id="b2", consent=False),
                lambda: archive.create_pre_compaction_snapshot(project_id="pa", session_id="s1", consent=False),
            ):
                with self.assertRaises(sa.ConsentRequiredError):
                    fn()
            self.assertFalse((store / "ledger.jsonl").exists())

            # رفض الأسرار بأنواعها
            secret_samples = (
                "sk-1234567890abcdefghijklmnop",
                "ghp_1234567890abcdefghijklmnopqrstuv",
                "AKIA1234567890ABCDEF",
                "-----BEGIN RSA PRIVATE KEY-----\nMIIE",
                "api_key=super_secret_value_123",
                "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9",
            )
            for secret in secret_samples:
                with self.assertRaises(sa.SecretDetectedError):
                    archive.append_entry(project_id="pa", session_id="s1", text=secret, consent=True)
                with self.assertRaises(sa.SecretDetectedError):
                    archive.pin_core(project_id="pa", pin_id="SEC", text=secret, consent=True)

            # رفض قراءة .env عبر CLI
            env_file = Path(tmp) / ".env"
            env_file.write_text("SAFE=1\n", encoding="utf-8")
            proc_env = subprocess.run(
                [
                    sys.executable,
                    "-B",
                    str(SCRIPTS_DIR / "session_archive.py"),
                    "--store",
                    str(store),
                    "append",
                    "--project",
                    "pa",
                    "--session",
                    "s1",
                    "--file",
                    str(env_file),
                    "--consent",
                ],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(proc_env.returncode, 0)
            self.assertFalse((store / "ledger.jsonl").exists())

            # عزل المشاريع التام
            archive.pin_core(project_id="proj-a", pin_id="SHARED-ID", text="سرية مشروع أ", consent=True)
            archive.pin_core(project_id="proj-b", pin_id="SHARED-ID", text="سرية مشروع ب", consent=True)
            ea = archive.append_entry(project_id="proj-a", session_id="s1", text="tokenAlphaProjectOnly", consent=True)
            archive.append_entry(project_id="proj-b", session_id="s1", text="tokenBetaProjectOnly", consent=True)

            self.assertEqual([p["text"] for p in archive.list_pins(project_id="proj-a")], ["سرية مشروع أ"])
            self.assertEqual(archive.search_archive(project_id="proj-a", query="tokenBetaProjectOnly"), [])
            self.assertEqual(len(archive.search_archive(project_id="proj-a", query="tokenAlphaProjectOnly")), 1)
            with self.assertRaises(sa.ArchiveError):
                archive.get_entry(project_id="proj-b", entry_id=ea["entry_id"])

    def test_private_store_must_be_outside_git_and_no_symlinks(self):
        with _make_tmp_dir() as tmp:
            tmp_path = Path(tmp)
            # 1) رفض أي مسار داخل مستودع Git
            git_repo = tmp_path / "repo"
            (git_repo / ".git").mkdir(parents=True)
            with self.assertRaises(sa.UnsafeStoreError):
                sa.SessionArchive.open(git_repo / "private-store")

            # 2) رفض جذر Agent OS V2 نفسه لأنه تحت مستودع Git
            with self.assertRaises(sa.UnsafeStoreError):
                sa.SessionArchive.open(SCRIPTS_DIR.parent / ".tmp-illegal-store")

            # 3) رفض الروابط الرمزية
            real_dir = tmp_path / "real"
            real_dir.mkdir()
            sym_dir = tmp_path / "sym-store"
            sym_dir.symlink_to(real_dir)
            with self.assertRaises(sa.UnsafeStoreError):
                sa.SessionArchive.open(sym_dir)

            # 4) احترام AGENT_OS_SESSION_STORE وXDG_DATA_HOME
            with patch.dict(os.environ, {"AGENT_OS_SESSION_STORE": str(tmp_path / "env-store")}, clear=False):
                self.assertEqual(sa.default_store_dir(), tmp_path / "env-store")
            with patch.dict(
                os.environ,
                {"AGENT_OS_SESSION_STORE": "", "XDG_DATA_HOME": str(tmp_path / "xdg")},
                clear=False,
            ):
                self.assertEqual(sa.default_store_dir(), tmp_path / "xdg" / "agent-os-v2" / "session-archive")

    def test_cli_end_to_end_tree_snapshot_bootstrap_verify(self):
        with _make_tmp_dir() as tmp:
            store = Path(tmp) / "cli-store"
            cli = [sys.executable, "-B", str(SCRIPTS_DIR / "session_archive.py"), "--store", str(store)]

            def run_cli(*args: str, input_bytes: bytes | None = None, check: bool = True) -> subprocess.CompletedProcess[bytes]:
                return subprocess.run(cli + list(args), input=input_bytes, capture_output=True, check=check)

            # رفض بدون --consent
            denied = run_cli("pin", "--project", "pcli", "--pin-id", "P1", "--text", "rule", check=False)
            self.assertEqual(denied.returncode, 2)

            run_cli("pin", "--project", "pcli", "--pin-id", "P1", "--title", "Invariant", "--text", "لا تضغط Pinned Core", "--consent")
            e1 = json.loads(
                run_cli(
                    "append",
                    "--project",
                    "pcli",
                    "--session",
                    "scli",
                    "--stdin",
                    "--consent",
                    input_bytes=b"Step1\r\n",
                ).stdout.decode("utf-8")
            )
            run_cli("fork", "--project", "pcli", "--session", "scli", "--new-branch", "alt", "--from-entry", e1["entry_id"], "--consent")
            run_cli("append", "--project", "pcli", "--session", "scli", "--branch", "alt", "--stdin", "--consent", input_bytes=b"Alt2\r\n")

            tree_out = run_cli("tree", "--project", "pcli", "--session", "scli").stdout.decode("utf-8")
            self.assertIn("/tree pcli/scli", tree_out)
            self.assertIn("[HEAD: alt]", tree_out)

            snap = json.loads(
                run_cli(
                    "snapshot",
                    "--project",
                    "pcli",
                    "--session",
                    "scli",
                    "--branch",
                    "alt",
                    "--summary",
                    "حفظ v9.0",
                    "--anchor",
                    "v9.0",
                    "--consent",
                ).stdout.decode("utf-8")
            )
            raw_restored = run_cli(
                "restore-snapshot", "--project", "pcli", "--snapshot-id", snap["snapshot_id"], "--raw"
            ).stdout
            self.assertEqual(raw_restored, b"Step1\r\nAlt2\r\n")

            boot_md = run_cli(
                "bootstrap",
                "--project",
                "pcli",
                "--session",
                "scli",
                "--branch",
                "alt",
                "--next-action",
                "اكمل اختبار التكامل",
                "--confirmed",
                "v9.0 verified",
                "--unverified",
                "host auto-hook",
            ).stdout.decode("utf-8")
            self.assertIn("superpowers-post-compaction", boot_md)
            self.assertIn("لا تضغط Pinned Core", boot_md)
            self.assertIn("اكمل اختبار التكامل", boot_md)

            ver = json.loads(run_cli("verify", "--project", "pcli").stdout.decode("utf-8"))
            self.assertTrue(ver["ok"], ver)


if __name__ == "__main__":
    unittest.main()
