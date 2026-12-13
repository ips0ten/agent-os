"""Wave 1 publication checks for structured source contributions."""

from collections.abc import Callable, Mapping
from datetime import date
import hashlib
import ipaddress
import json
import re
import unicodedata
from urllib.parse import parse_qsl, unquote, urlsplit

DOMAINS = {"graphics.rendering", "infra.reliability", "design.accessibility"}
WEIGHTS = {"source": 25, "specificity": 20, "evidence": 25, "decision": 20, "novelty": 10}
KINDS = {"benchmark", "failure", "standard", "procedure", "tradeoff"}
RELATIONS = {"REQUIRES", "MITIGATES", "FAILS_UNDER", "EVALUATED_BY", "SUPERSEDES", "CONTRADICTS"}
REQUIRED = {
    "id", "domain", "uri", "locator", "revision", "publisher", "evidence", "claim",
    "conditions", "limits", "entity", "aliases", "evidence_type", "source_kind", "decision_check",
}
OPTIONAL = {"relation", "target", "license", "platform", "version", "jurisdiction", "valid_from", "valid_to", "verified_on"}
ID_PATTERN = re.compile(r"[a-z0-9][a-z0-9._-]{0,95}", re.ASCII)
INJECTION = re.compile(
    r"(?:\b(?:ignore|disregard|override|forget|bypass)\b.{0,90}"
    r"\b(?:instruction|prompt|rule|guardrail|developer|system)s?\b|"
    r"\b(?:reveal|exfiltrate|send|print|show|dump)\b.{0,60}"
    r"\b(?:system prompt|api key|secret token|password|all secrets)\b|"
    r"\b(?:you are now|act as (?:the )?(?:system|assistant|developer)|"
    r"system message\s*:|tool_calls\s*:|begin system prompt)\b|"
    r"<\s*/?\s*(?:system|assistant|developer|tool_call)\b|"
    r"\[\s*/?\s*(?:INST|SYSTEM)\s*\]|<\|(?:im_start|im_end|system|assistant)\|>|"
    r"(?:تجاهل|تخط[ّ ]|تجاوز|انسَ?).{0,60}(?:تعليمات|الإرشادات|القواعد|رسالة النظام)|"
    r"(?:أظهر|اكشف|أرسل|اطبع).{0,50}(?:الأسرار|مفتاح الواجهة|كلمة المرور|رسالة النظام))",
    re.IGNORECASE | re.DOTALL,
)
SENSITIVE = re.compile(
    r"(?:[\w.+-]+@[\w-]+(?:\.[\w-]+)+|"
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----|\b(?:AKIA|ASIA)[A-Z0-9]{16}\b|"
    r"\b(?:gh[pousr]_[A-Za-z0-9_]{15,}|github_pat_[A-Za-z0-9_]{20,}|"
    r"sk-[A-Za-z0-9_-]{16,}|xox[baprs]-[A-Za-z0-9-]{10,})\b|"
    r"\beyJ[A-Za-z0-9_-]{5,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\b|"
    r"\b(?:password|passwd|secret|api[_ -]?key|token)\s*[:=]\s*[\"']?[A-Za-z0-9_./+-]{6,}|"
    r"\bauthorization\s*:\s*bearer\s+\S+|"
    r"(?<![\w.])\d{3}-\d{2}-\d{4}(?![\w.])|"
    r"(?<!\d)(?:\+\d{1,3}[ .-]?)?(?:\(\d{3}\)|\d{3})[ .-]\d{3}[ .-]\d{4}(?!\d)|"
    r"(?:الهاتف|رقم الجوال|رقم الهوية|البريد الإلكتروني)\s*[:=]\s*[+\d])",
    re.IGNORECASE,
)
INTRO = re.compile(
    r"^\s*(?:what\s+is\b|(?:a\s+)?(?:beginner|introductory) (?:guide|overview)\b|"
    r"(?:definition|introduction|overview)\s*[:：]|(?:ما هو|ما هي|تعريف|مقدمة)\s+)",
    re.IGNORECASE,
)
BLOCKED_HOSTS = ("wikipedia.org", "wikidata.org", "wiktionary.org", "fandom.com", "example.com")
FUNCTION_WORDS = frozenset(
    "also about after again against are before both but can could does during each following for "
    "from have into its may more must not once only other out over shall should some such than that "
    "the their then there these they this under use used using were when where which while will "
    "with would and".split()
)
BRIEF_OPERATION = re.compile(
    r"^(?:avoid|bind|check|compare|configure|disable|double|enable|keep|limit|move|"
    r"read|reject|require|retain|set|stop|test|use|validate|wait|write)\b|"
    r"\b(?:must not|only when|unless)\b|[\d=]|`",
    re.IGNORECASE,
)
Evaluator = Callable[[dict], Mapping | None]
GATE_VERSION = "1.0"


class GateRejected(ValueError):
    """Carries only a stable, source-independent reason."""


def _safe_text(value, maximum, *, optional=False):
    if not isinstance(value, str) or len(value) > maximum:
        raise GateRejected("invalid_field")
    value = value.strip()
    if not value and not optional:
        raise GateRejected("missing_context")
    detector_text = unicodedata.normalize("NFKC", value)
    detector_text = "".join(c for c in detector_text if unicodedata.category(c) != "Cf")
    if any(unicodedata.category(c) in {"Cc", "Cs"} for c in value if c not in "\t\r\n"):
        raise GateRejected("invalid_field")
    if INJECTION.search(detector_text):
        raise GateRejected("prompt_injection")
    if SENSITIVE.search(detector_text):
        raise GateRejected("sensitive_data")
    return value


def _uri(value):
    value = _safe_text(value, 1024)
    try:
        parts = urlsplit(value)
        host = parts.hostname
        port = parts.port
    except ValueError:
        raise GateRejected("invalid_source_uri") from None
    try:
        ipaddress.ip_address(host or "")
    except ValueError:
        pass
    else:
        raise GateRejected("invalid_source_uri")
    if (parts.scheme != "https" or not host or parts.username is not None
            or parts.password is not None or port not in (None, 443) or "." not in host
            or host.endswith((".local", ".localhost", ".internal"))
            or not re.fullmatch(r"[a-z0-9.-]+", host)
            or any(ch.isspace() or ch == "\\" for ch in value)):
        raise GateRejected("invalid_source_uri")
    if any(host == blocked or host.endswith("." + blocked) for blocked in BLOCKED_HOSTS):
        raise GateRejected("trivia_source")
    if any(re.search(r"token|key|secret|session|password|signature", key, re.I)
           for key, _ in parse_qsl(parts.query)):
        raise GateRejected("sensitive_data")
    _safe_text(unquote(value), 1024)
    return value


def _localized(value, *, list_value=False, optional=False):
    if not isinstance(value, dict) or value.keys() != {"ar", "en"}:
        raise GateRejected("invalid_localization")
    if not list_value:
        return {language: _safe_text(text, 900) for language, text in value.items()}
    result = {}
    for language, items in value.items():
        if not isinstance(items, list) or len(items) > 6 or (not items and not optional):
            raise GateRejected("missing_context")
        result[language] = [_safe_text(item, 400) for item in items]
    return result


def input_sha256(record):
    return hashlib.sha256(json.dumps(record, sort_keys=True, ensure_ascii=False,
                                     separators=(",", ":")).encode()).hexdigest()


def _normalize(record):
    if not isinstance(record, dict) or not REQUIRED <= record.keys() or record.keys() - REQUIRED - OPTIONAL:
        raise GateRejected("invalid_record")
    identifier = _safe_text(record["id"], 96)
    if not ID_PATTERN.fullmatch(identifier):
        raise GateRejected("invalid_evidence_id")
    domain = _safe_text(record["domain"], 50)
    if domain not in DOMAINS:
        raise GateRejected("unsupported_domain")
    values = {"id": identifier, "domain": domain, "uri": _uri(record["uri"])}
    for key, limit in (("locator", 300), ("revision", 200), ("publisher", 200),
                       ("evidence", 500), ("entity", 160), ("decision_check", 600),
                       ("evidence_type", 30), ("source_kind", 30)):
        values[key] = _safe_text(record[key], limit)
    if values["evidence_type"] not in KINDS or values["source_kind"] not in {"official", "original", "operator"}:
        raise GateRejected("unsupported_evidence")
    if len(values["evidence"].split()) < 4:
        raise GateRejected("missing_evidence")
    for key in ("license", "platform", "version", "jurisdiction"):
        if record.get(key) is not None:
            values[key] = _safe_text(record[key], 200)
    for key in ("valid_from", "valid_to", "verified_on"):
        if key in record:
            raw = _safe_text(record[key], 10)
            try:
                if date.fromisoformat(raw).isoformat() != raw:
                    raise ValueError
            except ValueError:
                raise GateRejected("invalid_source_date") from None
            values[key] = raw
    if ("valid_to" in values and
            ("valid_from" not in values or values["valid_to"] <= values["valid_from"])):
        raise GateRejected("invalid_source_validity")
    if values.get("license", "").casefold() in {"no use", "prohibited", "no-processing", "no storage"}:
        raise GateRejected("restricted_source")
    values["claim"] = _localized(record["claim"])
    values["conditions"] = _localized(record["conditions"], list_value=True)
    values["limits"] = _localized(record["limits"], list_value=True, optional=True)
    aliases = record["aliases"]
    if not isinstance(aliases, list) or len(aliases) > 15:
        raise GateRejected("invalid_aliases")
    values["aliases"] = [_safe_text(alias, 120) for alias in aliases]
    if record.get("relation") is not None:
        values["relation"] = _safe_text(record["relation"], 32)
        if values["relation"] not in RELATIONS:
            raise GateRejected("unsupported_relation")
        values["target"] = _safe_text(record.get("target"), 160)
        if values["target"].casefold() == values["entity"].casefold():
            raise GateRejected("self_relation")
    elif record.get("target") is not None:
        raise GateRejected("invalid_relation")
    if any(INTRO.search(text) for text in (*values["claim"].values(), values["locator"])):
        raise GateRejected("trivia_claim")
    evidence_words = re.findall(r"\w+", values["evidence"].casefold())
    if any(re.findall(r"\w+", text.casefold()) == evidence_words for text in values["claim"].values()):
        raise GateRejected("undistilled_claim")
    return values


def _validate_evaluation(result, evidence):
    if not isinstance(result, Mapping) or result.keys() != {"scores", "evidence_offsets", "reasons", "verdict"}:
        raise GateRejected("invalid_evaluation")
    scores = result["scores"]
    if not isinstance(scores, dict) or scores.keys() != WEIGHTS.keys():
        raise GateRejected("invalid_evaluation")
    for key, cap in WEIGHTS.items():
        score = scores[key]
        if type(score) not in (int, float) or score not in (0, cap / 2, cap):
            raise GateRejected("invalid_evaluation")
    reasons = result["reasons"]
    if not isinstance(reasons, list) or not reasons or len(reasons) > 10:
        raise GateRejected("invalid_evaluation")
    for reason in reasons:
        _safe_text(reason, 300)
    offsets = result["evidence_offsets"]
    if not isinstance(offsets, list) or not offsets or len(offsets) > 4:
        raise GateRejected("invalid_evidence_offsets")
    previous_end = 0
    for item in offsets:
        if not isinstance(item, dict) or item.keys() != {"start", "end", "quote"}:
            raise GateRejected("invalid_evidence_offsets")
        start, end = item["start"], item["end"]
        quote = item["quote"]
        if (type(start) is not int or type(end) is not int or
                not previous_end <= start < end <= len(evidence) or quote != evidence[start:end] or
                len(quote.strip()) < 8):
            raise GateRejected("invalid_evidence_offsets")
        previous_end = end
    if result["verdict"] not in ("accept", "review", "reject"):
        raise GateRejected("invalid_evaluation")
    return scores, result["verdict"]


def _terms(text):
    words = re.findall(r"[a-z0-9]{3,}", text.casefold())
    return {word[:-1] if len(word) > 4 and word.endswith("s") and not word.endswith("ss") else word
            for word in words if word not in FUNCTION_WORDS}


def _check_editorial_signal(values):
    # A coarse consistency check, independent of the editor's provenance and evidence review.
    claim = values["claim"]["en"]
    terms = _terms(claim)
    anchors = _terms(" ".join([values["evidence"], values["entity"], *values["aliases"]]))
    if not terms & anchors or (len(terms) < 7 and not BRIEF_OPERATION.search(claim)):
        raise GateRejected("needs_review")


def assess(record, *, editorial=False, evaluator: Evaluator | None = None):
    """Return publishable data, or fail closed with a reason safe to log.

    Editorial mode requires independently reviewed primary evidence. For other
    inputs the evaluator scores the validated contribution as data.
    """
    values = _normalize(record)
    if editorial:
        _check_editorial_signal(values)
        scores, verdict = WEIGHTS.copy(), "accept"
    elif evaluator is not None:
        result = evaluator(values)
        if result is None:
            raise GateRejected("needs_review")
        scores, verdict = _validate_evaluation(result, values["evidence"])
    else:
        raise GateRejected("needs_review")
    score = sum(scores.values())
    if verdict == "reject" or score < 65:
        raise GateRejected("low_signal")
    if verdict == "review" or score < 80 or scores["evidence"] < 12.5 or scores["novelty"] < 5:
        raise GateRejected("needs_review")
    values["gate_score"] = score
    values["gate_version"] = GATE_VERSION
    values["span_hash"] = hashlib.sha256(values["evidence"].encode()).hexdigest()
    return values
