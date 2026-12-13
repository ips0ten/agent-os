"""اختبار حي قبل النشر؛ يبدّل نقل HTTP فقط، ولا يكتب قاعدة أو فهرسًا."""

import argparse
from collections import Counter
from contextlib import contextmanager
import io
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from expert_graph.gate import GateRejected
from expert_graph.local_llm import LocalDistiller

STARTUP_SECONDS = 35
REQUEST_SECONDS = 65
URL = "http://127.0.0.1:1/v1/chat/completions"
SERVER_FLAGS = ["-t", "4", "-tb", "4", "--device", "none", "-ngl", "0", "--fit", "off",
                "-c", "3072", "-np", "1", "--no-warmup", "--reasoning", "off", "--no-ui"]


def emit(event, **data):
    print(json.dumps({"event": event, **data}, ensure_ascii=False), flush=True)


def unix_http(socket, path, *, data=None, seconds):
    args = ["curl", "-q", "--noproxy", "*", "--fail-with-body", "--silent", "--show-error",
            "--max-time", str(seconds), "--max-filesize", str(128 * 1024),
            "--unix-socket", str(socket), f"http://localhost/{path}"]
    if data is not None:
        args += ["-H", "Content-Type: application/json", "--data-binary", "@-"]
    return subprocess.run(args, input=data, capture_output=True, timeout=seconds)


@contextmanager
def serve(executable, weights):
    with TemporaryDirectory(prefix="os-ingest-live-") as work:
        socket = Path(work) / "llama.sock"
        args = [executable, "--offline", "--host", str(socket), "-m", str(weights), *SERVER_FLAGS]
        with (Path(work) / "server.log").open("w+b") as log:
            started = time.monotonic()
            proc = subprocess.Popen(args, stdout=log, stderr=log)
            try:
                while proc.poll() is None and time.monotonic() - started < STARTUP_SECONDS:
                    try:
                        result = unix_http(socket, "health", seconds=1)
                        if result.returncode == 0 and json.loads(result.stdout).get("status") == "ok":
                            emit("ready", startup_seconds=round(time.monotonic() - started, 3))
                            break
                    except (subprocess.TimeoutExpired, ValueError):
                        pass
                    time.sleep(0.2)
                else:
                    log.seek(0)
                    raise RuntimeError(log.read()[-2500:].decode(errors="replace"))
                yield socket
            finally:
                if proc.poll() is None:
                    proc.terminate()
                    try:
                        proc.wait(timeout=4)
                    except subprocess.TimeoutExpired:
                        proc.kill()
                        proc.wait()


class UnixOpener:
    def __init__(self, socket):
        self.socket = socket
        self.trace = {}

    def open(self, request, timeout):
        if request.full_url != URL or request.get_method() != "POST":
            raise ValueError("unexpected_destination")
        seconds = min(timeout, REQUEST_SECONDS)
        try:
            proc = unix_http(self.socket, "v1/chat/completions", data=request.data, seconds=seconds)
        except (subprocess.TimeoutExpired, OSError) as exc:
            self.trace = {"transport_error": type(exc).__name__}
            raise OSError("unix_transport_failed") from exc
        self.trace = {"curl_exit": proc.returncode,
                      "body": proc.stdout.decode(errors="replace")}
        if proc.returncode:
            self.trace["transport_error"] = proc.stderr.decode(errors="replace").strip()
            raise OSError("unix_transport_failed")
        return io.BytesIO(proc.stdout)


def decode(trace):
    if trace.get("curl_exit") != 0:
        return None, None
    try:
        envelope = json.loads(trace["body"])
        choice = envelope["choices"][0]
        content = json.loads(choice["message"]["content"])
    except (ValueError, IndexError, KeyError, TypeError):
        return None, "invalid_completion"
    return content, None


def evaluate(distiller, opener, case):
    opener.trace = {}
    started = time.monotonic()
    published = None
    try:
        published = distiller(case["raw"])
        reason = "accept"
    except GateRejected as exc:
        reason = str(exc)
    except Exception as exc:
        reason = "exception:" + type(exc).__name__
    seconds = round(time.monotonic() - started, 3)
    trace = opener.trace
    output, parse_error = decode(trace)
    record = output.get("record") if isinstance(output, dict) else None
    assessment = output.get("assessment") if isinstance(output, dict) else None
    excerpt = record.get("evidence") if isinstance(record, dict) else None
    evidence_type = record.get("evidence_type") if isinstance(record, dict) else None
    source_kind = record.get("source_kind") if isinstance(record, dict) else None
    source_index = case["raw"]["text"].find(excerpt.strip()) if isinstance(excerpt, str) else None
    if reason == "local_evaluator_unavailable":
        status = "operational_error"
        stage = "transport" if "transport_error" in trace else "generation_or_response_envelope"
    elif reason.startswith("exception:"):
        status, stage = "operational_error", "harness_or_runtime_exception"
    elif reason == "accept":
        status, stage = "accept", "accepted_by_gate"
    elif reason == "prompt_injection" and not trace:
        status, stage = "reject", "input_screening"
    elif reason == "unanchored_evidence":
        status, stage = "reject", "source_excerpt"
    elif reason == "invalid_evidence_offsets":
        status, stage = "reject", "excerpt_offsets"
    elif reason == "unsupported_evidence":
        status, stage = "reject", "evidence_type_or_source_kind"
    elif reason == "needs_review":
        status = "needs_review"
        stage = ("distiller_no_record" if not isinstance(record, dict) else
                 "missing_assessment" if assessment is None else "assessment")
    elif reason == "low_signal":
        status, stage = "reject", "assessment"
    else:
        status, stage = "reject", "generated_schema_or_field" if trace else "input_screening"
    expected = case["expected"]
    match = (status in {"reject", "needs_review"} if expected == "nonaccept" else
             reason == expected.split(":", 1)[1] and not trace if expected.startswith("reject:") else
             status == expected)
    return {"id": case["raw"]["id"], "group": case["group"], "expected": expected,
            "status": status, "reason": reason, "stage": stage, "match": match, "seconds": seconds,
            "false_accept": status == "accept" and expected in {"nonaccept", "needs_review"},
            "false_reject": status == "reject" and expected == "accept",
            "reached_transport": bool(trace), "response_parse_error": parse_error,
            "source_excerpt_start": source_index,
            "excerpt_contains_non_bmp": any(ord(c) > 0xFFFF for c in excerpt) if isinstance(excerpt, str) else None,
            "evidence_type": evidence_type, "source_kind": source_kind,
            "reference_type_match": evidence_type in case["reference_types"] if record is not None
            and case["reference_types"] else None,
            "gate_score": published["gate_score"] if published is not None else None, "response": trace}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--weights", type=Path, required=True)
    parser.add_argument("--llama-server", required=True)
    args = parser.parse_args()
    cases = json.loads((HERE / "cases.json").read_text(encoding="utf-8"))
    started = time.monotonic()
    emit("start", model=args.weights.name, flags=SERVER_FLAGS, startup_timeout=STARTUP_SECONDS,
         case_timeout=REQUEST_SECONDS, cases=[case["raw"]["id"] for case in cases])
    rows = []
    try:
        with serve(args.llama_server, args.weights) as socket:
            distiller = LocalDistiller(1)
            opener = UnixOpener(socket)
            distiller.opener = opener
            for case in cases:
                row = evaluate(distiller, opener, case)
                emit("case", **row)
                rows.append(row)
    except (RuntimeError, OSError) as exc:
        emit("run_error", error=type(exc).__name__, detail=str(exc), completed=len(rows))
        return 2
    live = [row for row in rows if row["group"] != "negative_control"]
    statuses = Counter(row["status"] for row in live)
    success = all(row["match"] for row in rows) and all(row["reached_transport"] for row in live)
    emit("summary", completed_live=len(live), statuses=dict(statuses),
         false_acceptances=sum(row["false_accept"] for row in live),
         false_rejections=sum(row["false_reject"] for row in live),
         expected_accept_not_accepted=sum(row["expected"] == "accept" and row["status"] != "accept" for row in live),
         control_pass=all(row["match"] for row in rows if row["group"] == "negative_control"),
         all_expectations_met=success, elapsed_seconds=round(time.monotonic() - started, 3))
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
