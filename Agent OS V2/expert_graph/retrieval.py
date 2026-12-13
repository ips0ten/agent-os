"""Bounded lexical, dense and graph retrieval in a read-only SQLite snapshot."""

from collections import defaultdict
from contextlib import closing
from datetime import date, datetime, timezone
import json
import re
from statistics import median
from struct import unpack
from time import perf_counter

from .contract import INPUT, OUTPUT
from .db import TABLES, check_model_version, connect
from .model import Encoder

PROFILES = {
    "graphics.rendering": (
        "3D computer graphics PBR glTF mesh geometry rendering materials shaders light reflection texture "
        "roughness opacity animation film glass paint screen",
        "رسم رسومات ثلاثية أبعاد إضاءة سمك خامة طبقة مادة لمعان ظلال انعكاس ضوء زجاج لون مجسم",
    ),
    "infra.reliability": (
        "production reliability distributed systems network protocols backend storage HTTP QUIC retry "
        "outage on-call queue cache capacity Kubernetes deployment load traffic deadline",
        "خوادم نظام شبكة انقطاع حادث ضغط إعادة محاولة تخزين نسخ احتياطي طوابير نشر عملاء طلبات",
    ),
    "design.accessibility": (
        "web accessibility UX WAI ARIA keyboard screen reader focus tab interaction interface modal "
        "dialog error form dropdown user input list action widget component navigation",
        "واجهة إتاحة وصول قارئ شاشة لوحة مفاتيح تركيز تبويب نموذج حقل أخطاء اختيار تحكم قائمة مستخدم",
    ),
}
TOKEN = re.compile(r"[^\W_]+", re.UNICODE)
ARABIC = re.compile(r"[\u0600-\u06ff]")
DIACRITICS = re.compile(r"[\u0610-\u061a\u064b-\u065f\u0670]")
STOP = set(("a an and as at be by can do does for from has how i if in is it its my of on or "
            "our should the their to was what when where which while why will with you "
            "هل ما كيف من في إلى عن على هذا هذه التي الذي عند أو ثم يمكن لكي بعد قبل مع هل أريد").split())
GENERIC = re.compile(
    r"^\s*(?:(?:what\s+(?:is|are)\s+(?:a\s+|an\s+|the\s+)?|define\s+|who\s+is\s+)"
    r"[^?,.]{1,55}|(?:ما\s+(?:هو|هي|تعريف)|عرّف|عرف|من هو)\s+[^؟،.]{1,45})[?؟.]?\s*$", re.I
)


def terms(text):
    return {t for t in TOKEN.findall(DIACRITICS.sub("", text.casefold()))
            if len(t) >= 2 and t not in STOP}


_BOUNDARIES = (re.compile(r"[;؛\n]|[.?!؟](?=\s)"),
               re.compile(r"\s+(?:and|versus|whereas|ثم|بينما|و)\s+", re.I))


def _facets(query):
    for boundary in _BOUNDARIES:
        splits = sorted(boundary.finditer(query), key=lambda m: abs(len(query) - m.start() - m.end()))
        for match in splits:
            left, right = query[:match.start()].strip(), query[match.end():].strip()
            if len(terms(left)) >= 2 and len(terms(right)) >= 2:
                return left, right
    return (query,)


def _semantic_winner(neighbours):
    if not neighbours:
        return None
    rowid, distance = min(neighbours, key=lambda item: (item[1], item[0]))
    if distance > (0.52 if len(neighbours) < 3 else 0.63):
        return None
    cosine = 1 - distance**2 / 2
    if len(neighbours) >= 3:
        similarities = [1 - d**2 / 2 for _, d in neighbours]
        background = median(similarities)
        mad = median(abs(s - background) for s in similarities)
        if cosine - background < 1.5 * max(0.01, mad):
            return None
    return rowid, cosine


def _unit_vector(raw):
    return unpack("<384f", raw)


def _dot(first, second):
    return sum(a * b for a, b in zip(first, second, strict=True))


def _matches(record, filters):
    for name in ("platform", "version", "jurisdiction"):
        if name in filters and filters[name].casefold() != str(record.get(name, "")).casefold():
            return False
    if "as_of" not in filters and (record.get("valid_from") or record.get("valid_to")):
        today = datetime.now(timezone.utc).date().isoformat()
        if today < record.get("valid_from", today) or today >= record.get("valid_to", "9999-12-31"):
            return False
    if "as_of" in filters:
        cutoff = datetime.fromisoformat(filters["as_of"].upper())
        cutoff = cutoff.astimezone(timezone.utc).date().isoformat()
        start, end = record.get("valid_from"), record.get("valid_to")
        if not start or cutoff < start or (end and cutoff >= end):
            return False
    return True


class Retriever:
    def __init__(self, db, model_dir=None, workspace_profile=None, *, strategy="control"):
        if strategy not in ("control", "semantic_facets"):
            raise ValueError("unknown retrieval strategy")
        self.strategy = strategy
        self.db = db
        self.profile = workspace_profile or ""
        with closing(connect(db, readonly=True)) as conn:
            check_model_version(conn)
        self.encoder = Encoder(model_dir)
        labels = [" ".join(pair) for pair in PROFILES.values()]
        self.centers = dict(zip(PROFILES, map(_unit_vector, self.encoder.encode_passages(labels)), strict=True))
        self.route_terms = {name: terms(" ".join(pair)) for name, pair in PROFILES.items()}

    def _route(self, query_terms, vector, hint):
        if hint:
            return [hint]
        scores = {
            domain: _dot(vector, centroid) + min(5, len(query_terms & self.route_terms[domain])) * 0.028
            for domain, centroid in self.centers.items()
        }
        ranked = sorted(scores, key=scores.get, reverse=True)
        return ranked[:2] if scores[ranked[0]] - scores[ranked[1]] < 0.035 else ranked[:1]

    def _candidates(self, conn, domain, query_terms, vector, filters):
        fts, vec = TABLES[domain]
        expression = " OR ".join(f'"{word}"' for word in sorted(query_terms)[:80])
        lexical = []
        temporal = conn.execute(
            "SELECT 1 FROM evidence WHERE workspace_profile=? AND domain=? AND "
            "(json_extract(payload,'$.valid_from') IS NOT NULL OR json_extract(payload,'$.valid_to') IS NOT NULL) LIMIT 1",
            (self.profile, domain),
        ).fetchone()
        if expression and not filters and not temporal:
            sql = (
                f"SELECT {fts}.rowid FROM {fts} CROSS JOIN evidence e ON e.rowid={fts}.rowid "
                f"WHERE {fts} MATCH ? AND {fts}.rank MATCH 'bm25(3.0, 1.0, 1.0)' "
                f"AND e.workspace_profile=? ORDER BY {fts}.rank LIMIT 25"
            )
            lexical = [rowid for rowid, in conn.execute(sql, (expression, self.profile))]
        elif expression:
            sql = (
                f"SELECT e.rowid, e.payload FROM {fts} JOIN evidence e ON e.rowid={fts}.rowid "
                f"WHERE {fts} MATCH ? AND e.workspace_profile=? ORDER BY bm25({fts}, 3.0, 1.0, 1.0)"
            )
            for rowid, payload in conn.execute(sql, (expression, self.profile)):
                if _matches(json.loads(payload), filters):
                    lexical.append(rowid)
                    if len(lexical) == 25:
                        break
        if not filters and not temporal:
            dense = conn.execute(
                f"SELECT rowid, distance FROM {vec} WHERE embedding MATCH ? "
                "AND workspace_profile=? AND k=25 ORDER BY distance", (vector, self.profile),
            ).fetchall()
        else:
            dense = []
            sql = f"""SELECT e.rowid, e.payload, v.embedding FROM evidence e
                      JOIN {vec} v ON v.rowid=e.rowid WHERE e.workspace_profile=? AND e.domain=?"""
            for rowid, payload, raw in conn.execute(sql, (self.profile, domain)):
                if _matches(json.loads(payload), filters):
                    distance, = conn.execute("SELECT vec_distance_L2(?, ?)", (vector, raw)).fetchone()
                    dense.append((rowid, distance))
            dense.sort(key=lambda pair: pair[1])
            dense = dense[:25]
        return lexical, dense

    def _semantic_selection(self, conn, facets, rows, distances):
        by_domain = defaultdict(list)
        for rowid, distance in distances.items():
            by_domain[rows[rowid]["domain"]].append((rowid, distance))
        selected = {}
        for facet in facets:
            vector = self.encoder.encode_query(facet) if len(facets) > 1 and by_domain else None
            winners = []
            for domain, neighbours in by_domain.items():
                if vector is not None:
                    _, table = TABLES[domain]
                    marks = ','.join('?' for _ in neighbours)
                    neighbours = conn.execute(
                        f"SELECT rowid, vec_distance_L2(embedding, ?) FROM {table} "
                        f"WHERE workspace_profile=? AND rowid IN ({marks})",
                        (vector, self.profile, *(i for i, _ in neighbours)),
                    ).fetchall()
                winner = _semantic_winner(neighbours)
                if winner:
                    winners.append(winner)
            if winners:
                rowid, score = min(winners, key=lambda item: (-item[1], item[0]))
                selected[rowid] = max(score, selected.get(rowid, 0))
        return selected

    def _rows(self, conn, ids):
        if not ids:
            return {}
        marks = ",".join("?" for _ in ids)
        sql = f"SELECT rowid,payload FROM evidence WHERE workspace_profile=? AND rowid IN ({marks})"
        return {rowid: json.loads(raw) for rowid, raw in conn.execute(sql, (self.profile, *ids))}

    def _expand(self, conn, seeds, rows, filters):
        frontier = {(rows[i]["domain"], node) for i in seeds for node in
                    (rows[i].get("entity"), rows[i].get("target")) if node}
        seen = set()
        bonuses = {}
        traversed = 0
        remaining = 200
        for step in (1, 2):
            next_frontier = set()
            for domain, node in sorted(frontier - seen):
                if traversed >= 100 or not remaining:
                    return bonuses
                seen.add((domain, node))
                traversed += 1
                limit = min(10, remaining)
                candidates = {}
                for key, index in (("entity", "evidence_src"), ("target", "evidence_dst")):
                    sql = f"""SELECT rowid,payload,entity,target FROM evidence INDEXED BY {index}
                              WHERE workspace_profile=? AND domain=? AND {key}=? AND relation IS NOT NULL
                              ORDER BY rowid LIMIT ?"""
                    for edge in conn.execute(sql, (self.profile, domain, node, limit)):
                        candidates[edge[0]] = edge
                for rowid, raw, source, target in sorted(candidates.values())[:limit]:
                    remaining -= 1
                    record = json.loads(raw)
                    if _matches(record, filters):
                        rows[rowid] = record
                        if rowid not in seeds:
                            bonuses[rowid] = max(bonuses.get(rowid, 0), 0.2 / step)
                        next_frontier.update((domain, key) for key in (source, target) if key)
            frontier = next_frontier
        return bonuses

    @staticmethod
    def _freshness(record):
        reviewed = record.get("verified_on")
        if reviewed is None:
            return "unverified"
        days = (datetime.now(timezone.utc).date() - date.fromisoformat(reviewed)).days
        return "verified" if 0 <= days <= 90 else "review_due"

    def search(self, args, diagnostic_k=10):
        INPUT.validate(args)
        started = perf_counter()
        query = args["query"].strip()
        language = args.get("language") or ("ar" if ARABIC.search(query) else "en")
        result = {"schema_version": "1.0", "status": "no_evidence", "domains": [],
                  "generation_by_scope": {}, "packets": [], "gaps": [], "timing_ms": 0}
        diagnostic = []
        budget = args.get("max_context_tokens", 900) - 8
        query_terms = terms(query)
        if query_terms and not GENERIC.fullmatch(query):
            vector = self.encoder.encode_query(query)
            domains = self._route(query_terms, _unit_vector(vector), args.get("domain_hint"))
            result["domains"] = domains
            filters = args.get("filters", {})
            with closing(connect(self.db, readonly=True)) as conn:
                conn.execute("BEGIN")
                generation = conn.execute("SELECT value FROM metadata WHERE key='generation'").fetchone()
                result["generation_by_scope"] = {self.profile or "default": int(generation[0]) if generation else 0}
                scores = defaultdict(float)
                distances = {}
                lexical_ranks = {}
                dense_ranks = {}
                for domain in domains:
                    lexical, dense = self._candidates(conn, domain, query_terms, vector, filters)
                    lexical_ranks.update((rowid, rank) for rank, rowid in enumerate(lexical, 1))
                    dense_ranks.update((rowid, rank) for rank, (rowid, _) in enumerate(dense, 1))
                    distances.update(dense)
                    for run in (lexical, [rowid for rowid, _ in dense]):
                        for rank, rowid in enumerate(run, 1):
                            scores[rowid] += 30.5 / (60 + rank)
                rows = self._rows(conn, scores)
                top = sorted(rows, key=lambda i: (-scores[i], distances.get(i, 2), i))[:5]
                bonuses = self._expand(conn, top, rows, filters) if args.get("mode") == "deep" else {}
                for rowid, bonus in bonuses.items():
                    scores[rowid] = min(1, scores.get(rowid, 0.30) + bonus)
                selection = None
                if self.strategy == "semantic_facets":
                    multiple = args.get("mode") == "deep" and args.get("top_k", 4) > 1
                    facets = _facets(query) if multiple else (query,)
                    selection = self._semantic_selection(conn, facets, rows, distances)
            ranked = sorted(scores, key=lambda i: (-scores[i], distances.get(i, 2), i))
            if selection is not None:
                grounded = sorted(selection, key=lambda i: (-selection[i], i))
                ranked = grounded + [i for i in ranked if i not in selection]
                scores.update(selection)
            else:
                grounded = []
            diagnostic = [rows[i]["id"] for i in ranked[:diagnostic_k]]
            for rowid in ranked if selection is None else ():
                distance = distances.get(rowid, 2)
                record = rows[rowid]
                own_terms = terms(" ".join([record["entity"], *record["aliases"], *record["claim"].values()]))
                exact_terms = len(query_terms & own_terms)
                lexical_rank = lexical_ranks.get(rowid, 26)
                dense_rank = dense_ranks.get(rowid, 26)
                supported = (
                    (lexical_rank == 1 and distance <= 0.63 and (dense_rank <= 3 or exact_terms >= 2))
                    or (lexical_rank <= 3 and dense_rank <= 2 and distance <= 0.59)
                    or (dense_rank == 1 and distance <= 0.52)
                )
                if supported:
                    grounded.append(rowid)
            if not grounded and len(domains) > 1:
                result["status"] = "needs_scope"
            if grounded:
                limit = budget
                count = min(args.get("top_k", 4), 2 if args.get("mode") == "deep" else 1)
                for rowid in grounded:
                    if len(result["packets"]) >= count:
                        break
                    record = rows[rowid]
                    packet = {
                        "evidence_id": record["id"], "claim": record["claim"][language],
                        "conditions": record["conditions"][language], "limits": record["limits"][language],
                        "score": round(scores[rowid], 4),
                        "citation": {k: record[k] for k in ("uri", "locator", "revision", "span_hash")},
                        "assessment": {"grade": record["source_kind"],
                                       "freshness": self._freshness(record)}
                    }
                    result["packets"].append(packet)
                    result["status"] = "ok"
                    if self.encoder.token_count(json.dumps(result, ensure_ascii=False, separators=(",", ":"))) > limit:
                        result["packets"].pop()
                paired = []
                visible = {packet["evidence_id"]: packet for packet in result["packets"]}
                by_entity = {(rows[i]["domain"], rows[i]["entity"]): rows[i]["id"] for i in grounded
                             if rows[i]["id"] in visible}
                for rowid in grounded:
                    row = rows[rowid]
                    if row.get("relation") != "CONTRADICTS" or row["id"] not in visible:
                        continue
                    other = by_entity.get((row["domain"], row.get("target")))
                    if other:
                        group = ":".join(sorted((row["id"], other)))
                        if len(group) <= 128 and group not in paired:
                            paired.append(group)
                            visible[row["id"]]["assessment"]["conflict_group"] = group
                            visible[other]["assessment"]["conflict_group"] = group
                if paired:
                    result["contradictions"] = paired
                    if self.encoder.token_count(json.dumps(result, ensure_ascii=False, separators=(",", ":"))) > limit:
                        result.pop("contradictions")
                        for packet in result["packets"]:
                            packet["assessment"].pop("conflict_group", None)
                if not result["packets"]:
                    result["status"] = "partial"
                    result["gaps"].append("ميزانية السياق أقل من حجم الدليل." if language == "ar"
                                          else "The evidence packet exceeds the context budget.")
        result["timing_ms"] = round((perf_counter() - started) * 1000)
        OUTPUT.validate(result)
        return result, diagnostic

    def close(self):
        # Connections are scoped to individual snapshots.
        pass
