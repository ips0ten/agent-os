"""تثبيت تنفيذ الضابط القديم لإعادة المقارنة مع المسار الحالي."""
from pathlib import Path

from expert_graph import retrieval


def control_candidates_source():
    return Path(__file__).with_name('CANDIDATES-CONTROL.txt').read_text(encoding='utf-8')


def control_candidates():
    scope = {}
    exec(compile(control_candidates_source(), '<rag_latency.control_candidates>', 'exec'),
         vars(retrieval), scope)
    return scope['_candidates']


def rank_candidates():
    return retrieval.Retriever._candidates
