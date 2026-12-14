"""دمج قائمتين مستقلتين، ثم قرار منفصل لكل اقتباس. لا شبكة أو نموذج مقيم."""
import math
import re
import sqlite3
from collections import defaultdict
from production_rag import normalize

STOP = set('what for how when and the are with should why can from this have you that هل عند على الى بين كيف هذا التي وما لماذا في من ما or an of is to do a it as be i we'.split())


def tokens(text):
    return [w for w in re.findall(r'[^\W_]+', normalize(text)) if len(w) > 1 and w not in STOP]


def unsupported_identifier(query, vocabulary):
    # اسم تقني مركّب غير مفهرس؛ لا نجعل الكلمات العامة أو الأرقام قيدًا.
    names = re.findall(r'\b[A-Za-z]*[a-z][A-Z][A-Za-z0-9]*\b', query)
    return bool(names) and not any(name.casefold() in vocabulary for name in names)


class Lexical:
    def __init__(self, texts):
        self.db = sqlite3.connect(':memory:')
        self.db.execute('CREATE VIRTUAL TABLE passages USING fts5(body)')
        self.db.executemany('INSERT INTO passages(rowid,body) VALUES (?,?)',
                            ((i, ' '.join(tokens(t))) for i,t in enumerate(texts)))

    def rank(self, query, limit=64):
        words = dict.fromkeys(tokens(query))
        if not words:
            return []
        expression = ' OR '.join(f'"{word}"' for word in words)
        return [i for i, in self.db.execute(
            'SELECT rowid FROM passages WHERE passages MATCH ? ORDER BY bm25(passages),rowid LIMIT ?',
            (expression, limit))]


def fuse(dense, sparse):
    reciprocal = defaultdict(float)
    for ranking in (dense, sparse):
        for rank, i in enumerate(ranking, start=1):
            reciprocal[i] += 1 / (60 + rank)
    return sorted(reciprocal, key=reciprocal.get, reverse=True)


def select(rows, cutoff, k):
    if not math.isfinite(cutoff) or any(not math.isfinite(row['score']) for row in rows):
        raise ValueError('درجة غير صالحة')
    ranked = sorted(rows, key=lambda row:row['score'], reverse=True)
    return [r for r in ranked[:k] if r['score'] > cutoff and r['score'] >= ranked[0]['score'] - 2.0]


def response(hits):
    return {'mode':'lightrag-v3', 'status':'ok' if hits else 'no_evidence',
            'evidence':hits, 'abstained':not hits}
