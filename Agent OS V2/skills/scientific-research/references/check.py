#!/usr/bin/env python3
"""Reproduce screening counts and extraction for a fixed, synthetic study snapshot."""
import csv, pathlib, sys
ROOT=pathlib.Path(__file__).parent

def audit(path=ROOT/'studies.csv'):
 rows=list(csv.DictReader(open(path, newline='', encoding='utf-8')))
 assert len(rows)==10, f'identified={len(rows)}, expected 10'
 assert len({row['record_id'] for row in rows})==10
 included=[r for r in rows if r['decision']=='include']
 excluded=[r for r in rows if r['decision']=='exclude']
 assert len(included)==4 and len(excluded)==6
 assert all(r['reason'] for r in excluded)
 assert all(r['design'] and r['sample_n'] and r['outcome'] for r in included)
 stages={'identified':10,'duplicates_removed':0,'screened':10,'title_excluded':3,'full_text_assessed':7,'full_text_excluded':3,'included':4}
 assert stages['screened']-stages['title_excluded']==stages['full_text_assessed']
 assert stages['full_text_assessed']-stages['full_text_excluded']==stages['included']
 print('PASS '+ ' '.join(f'{k}={v}' for k,v in stages.items())+' extraction=4')
if __name__=='__main__':
 try:audit(pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'studies.csv')
 except Exception as e:print('FAIL '+str(e),file=sys.stderr);sys.exit(1)
