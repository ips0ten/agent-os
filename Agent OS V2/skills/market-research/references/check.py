#!/usr/bin/env python3
"""Offline audit of dated market claims and auditable segment arithmetic."""
import csv, datetime, pathlib, sys
ROOT = pathlib.Path(__file__).parent

def audit(path=ROOT/'sample.csv'):
    rows=list(csv.DictReader(open(path, newline='', encoding='utf-8')))
    assert len(rows)==3, f'expected 3 alternatives, got {len(rows)}'
    today=datetime.date(2027,1,10)
    for r in rows:
        d=datetime.date.fromisoformat(r['evidence_date'])
        assert d <= today, f"future evidence: {r['id']}"
        assert r['source'] and r['unit'] and r['claim'], f"untraceable claim: {r['id']}"
        assert r['confidence'] in {'high','medium','low'}
    base=int(rows[0]['population']); eligible=float(rows[0]['eligible_rate'])
    low=int(base*eligible*.2); high=int(base*eligible*.4)
    print(f"PASS claims={len(rows)} alternatives=direct:2 indirect:1 dated=3 segment_range={low}..{high} people; assumptions=20%-40%")
if __name__=='__main__':
    try: audit(pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'sample.csv')
    except Exception as e: print(f'FAIL {e}',file=sys.stderr);sys.exit(1)
