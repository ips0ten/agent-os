#!/usr/bin/env python3
"""Validate fixture grain, schema and metric lineage; negative fixtures must fail."""
import csv,pathlib,sys
ROOT=pathlib.Path(__file__).parent
EXPECTED={'booking_id','center_id','service_day','status','seats'}
def check(path):
 rows=list(csv.DictReader(open(path,newline='',encoding='utf-8'))); fields=set(rows[0]) if rows else set()
 if fields!=EXPECTED: raise ValueError(f'schema drift missing={sorted(EXPECTED-fields)} extra={sorted(fields-EXPECTED)}')
 ids=[r['booking_id'] for r in rows]
 if any(not x for x in ids): raise ValueError('null booking_id')
 if len(set(ids))!=len(ids): raise ValueError('duplicate booking_id')
 for r in rows:
  if not r['center_id'] or not r['service_day'] or not r['status'] or int(r['seats'])<0: raise ValueError('invalid row')
 total=sum(int(r['seats']) for r in rows if r['status']=='confirmed')
 lineage=','.join(r['booking_id'] for r in rows if r['status']=='confirmed')
 return total,lineage
if __name__=='__main__':
 try:
  n,ids=check(pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'bookings.csv'); print(f'PASS confirmed_seats={n} contributors={ids}')
 except Exception as e: print(f'FAIL {e}',file=sys.stderr);sys.exit(1)
