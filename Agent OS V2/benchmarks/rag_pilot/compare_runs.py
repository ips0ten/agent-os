"""تقييم ذراعي الدفعة بعد قفل الاستجابات، بملصقات كل فهرس ومقامات منفصلة."""
import argparse
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'rag_holdout'))
from evaluate import CITE, evaluate, load, require, summarize


def summarize_rank(ids, data):
    selected = [data[k] for k in ids]
    positives = [x for x in selected if x['expected']]
    correct = [set(x['emitted']) & x['expected'] for x in positives]
    negatives = [x for x in selected if not x['expected']]
    packets = sum(len(x['packets']) for x in selected)
    matching = sum(map(len, correct))
    stats = dict(questions=len(selected), abstentions=sum(not x['packets'] for x in selected),
                 correct_packets=matching, wrong_packets=packets-matching, answerable=len(positives),
                 covered=sum(bool(x['packets']) for x in positives), any_correct=sum(map(bool, correct)),
                 complete=sum(x['expected'] <= seen for x,seen in zip(positives, correct, strict=True)),
                 negative=len(negatives), accepted_negative=sum(bool(x['packets']) for x in negatives))
    return {**summarize(stats),
            'recall_at_10':mean(len(x['expected'] & x['ranked'])/len(x['expected']) for x in positives) if positives else None,
            'all_expected_domains_searched':sum(x['expected_domains'] <= x['routed'] for x in positives)}


def arm(questions, directory):
    report = evaluate(questions, directory/'L.jsonl', directory/'P.jsonl', directory/'S.jsonl')
    labels, _ = load(directory/'L.jsonl')
    sources, _ = load(directory/'S.jsonl')
    exported, _ = load(directory/'P.jsonl')
    raw, response_sha = load(directory/'responses.jsonl', {'id','response','ranked_ids'})
    require(raw.keys() == exported.keys(), 'الاستجابات الخام وP لا تحملان المعرفات نفسها')
    data = defaultdict(dict)
    for key, label in labels.items():
        reply = raw[key]['response']
        packets = reply['packets']
        ranked = raw[key]['ranked_ids']
        require(packets == exported[key]['packets'], 'تنبؤ لا يطابق استجابته الخام')
        require(len(ranked) <= 10 and len(set(ranked)) == len(ranked) and set(ranked) <= sources.keys(),
                'قائمة الترتيب غير صالحة أو تخالف مخزون الذراع')
        valid = set()
        for packet in packets:
            evidence = packet['evidence_id']
            citation = packet.get('citation', {})
            source = sources.get(evidence, {})
            if (source and isinstance(citation,dict) and all(citation.get(k)==source[k] for k in CITE)
                    and citation.get('span_hash') == sha256(source['evidence'].strip().encode()).hexdigest()):
                valid.add(evidence)
        expected = set(label['expected_ids'])
        data[key] = dict(expected=expected, ranked=set(ranked), packets=packets, emitted=valid,
                         routed=set(reply['domains']), expected_domains={sources[k]['domain'] for k in expected})
    aggregate = summarize_rank(raw, data)
    require(all(aggregate[k] == v for k,v in report['total'].items()), 'اختلاف مع فاحص الحزم')
    return data, report, response_sha


def compare(questions, control, pilot):
    a, old, old_sha = arm(questions, control)
    b, new, new_sha = arm(questions, pilot)
    strata = {'all': [], 'both_answerable': [], 'newly_answerable': [], 'still_outside': [], 'lost_support':[]}
    for key in a:
        before, after = bool(a[key]['expected']), bool(b[key]['expected'])
        category = ('both_answerable' if before and after else 'newly_answerable' if after else
                    'lost_support' if before else 'still_outside')
        strata['all'].append(key)
        strata[category].append(key)
    return dict(certified=False,
                responses_sha256={'control':old_sha, 'pilot':new_sha}, arm_reports={'control':old, 'pilot':new},
                paired_cohorts={k:dict(control=summarize_rank(ids,a), pilot=summarize_rank(ids,b))
                                for k,ids in strata.items()})


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for flag in ('questions','control','pilot'):
        p.add_argument('--'+flag, required=True,type=Path)
    args = p.parse_args()
    print(json.dumps(compare(args.questions,args.control,args.pilot), ensure_ascii=False, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
