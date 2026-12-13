"""بديل محصور لـ `_candidates`، لا يُحمَّل في خدمة الإنتاج."""

from expert_graph import retrieval

from .fts_rank import control_candidates_source


def experimental_candidates():
    source = control_candidates_source()
    lexical_start = source.index("    if expression:\n")
    temporal_start = source.index("    temporal = conn.execute(\n", lexical_start)
    dense_start = source.index("    if not filters and not temporal:\n", temporal_start)
    bounded = '''    if expression and not filters and not temporal:
        sql = (
            f"SELECT e.rowid FROM {fts} JOIN evidence e ON e.rowid={fts}.rowid "
            f"WHERE {fts} MATCH ? AND e.workspace_profile=? ORDER BY bm25({fts}, 3.0, 1.0, 1.0) LIMIT 25"
        )
        lexical = [rowid for rowid, in conn.execute(sql, (expression, self.profile))]
'''
    replaced = (source[:lexical_start] + source[temporal_start:dense_start] + bounded +
                source[lexical_start:temporal_start].replace("    if expression:\n", "    elif expression:\n", 1) +
                source[dense_start:])
    # تتطابق بقية الدالة مع المصدر المقاس، دون تغيير وحدة المحرك أو بياناتها.
    scope = {}
    exec(compile(replaced, "<rag_latency.lexical_limit>", "exec"), vars(retrieval), scope)
    return scope["_candidates"]
