"""اشتق عينة تطوير استكشافية بلا استدعاء للمسترجع."""
import json
from pathlib import Path
import unicodedata

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = ROOT / 'expert_graph/data'


def lines(path):
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def norm(text):
    return ' '.join(unicodedata.normalize('NFKC', text).casefold().split())


def sample():
    rows = [dict(id='check-' + x['id'], query=x['decision_check'], language='en',
                 expected=x['id'], domain=x['domain']) for x in lines(DATA / 'seed.jsonl')]
    routing = ROOT / 'benchmarks/routing'
    key = json.loads((routing / 'answers.json').read_text())['cases']
    for x in lines(routing / 'cases.jsonl'):
        a = key[x['case_id']]
        if a['deliverable'] in {'project-handoff', 'project-specification', 'audio-master', 'video-master'}:
            rows.append(dict(id=x['case_id'], query=x['text'], language=a['language'], expected=None, domain=None))
    queries = {norm(x['query']) for x in rows}
    historical = {norm(x['query']) for x in lines(DATA / 'questions.jsonl')}
    if len(queries) != len(rows) or queries & historical:
        raise ValueError('تكرار سؤال أو تداخل نصي مع المجموعة التاريخية')
    return json.dumps(rows, ensure_ascii=False, indent=2) + '\n'


if __name__ == '__main__':
    print(sample(), end='')
