"""قياس زمن MCP عبر أنبوب stdio فعلي على Linux، دون استيراد مكتبة MCP أو نماذج."""
import json
import math
import os
from pathlib import Path
import statistics
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
KEY = 'skills/audio-post/references/upstream/ffmpeg/doc/filters.texi'
OFFSET = (ROOT/KEY).read_bytes().decode().index('@section loudnorm')


def check(value, label):
    if not value:
        raise RuntimeError(label)


def call(server, name, **args):
    payload={'jsonrpc':'2.0','id':1,'method':'tools/call',
             'params':{'name':'agent_os_'+name,'arguments':args}}
    server.stdin.write(json.dumps(payload,ensure_ascii=False)+'\n')
    server.stdin.flush()
    reply=json.loads(server.stdout.readline())['result']
    check(not reply.get('isError'),name)
    return json.loads(reply['content'][-1]['text'])


def jump(server):
    start=time.perf_counter_ns()
    result=call(server,'search',skill='audio-post',query='loudnorm')
    mid=time.perf_counter_ns()
    hit=result['evidence'][0]
    page=call(server,'read',key=hit['key'],offset=hit['offset'])
    end=time.perf_counter_ns()
    check(result['mode']=='fts5-bm25' and hit['key']==KEY and hit['offset']==OFFSET,'offset')
    check(page['text'].startswith('@section loudnorm') and '@section lowpass' not in page['text'],'section')
    check(all(len(r['quote'])<=400 for r in result['evidence']),'quote')
    return (mid-start)/1e6,(end-mid)/1e6,(end-start)/1e6


def main():
    p95=[];peaks=[]
    with tempfile.TemporaryDirectory() as cache:
        env=dict(os.environ,XDG_CACHE_HOME=cache)
        for run in range(5):
            with subprocess.Popen([sys.executable,'-I','-B',str(ROOT/'scripts/agent_os_mcp.py')],
                                  stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,env=env) as server:
                try:
                    first=jump(server)
                    doc=call(server,'read',key='document-suite')
                    check(doc['upstream_count']==184 and not any('/upstream/' in k for k in doc['references']),'references')
                    times=[jump(server) for _ in range(20)]
                    brief=call(server,'brief',request='إعلان فيديو موشن لتطبيق مواعيد')
                    check(brief['retrieval']['mode']=='fts5-bm25','brief')
                    info=Path(f'/proc/{server.pid}/status').read_text().splitlines()
                    peak=next(int(s.split()[1])*1024/1e6 for s in info if s.startswith('VmHWM:'))
                    peaks.append(peak)
                finally:
                    server.stdin.close()
                    server.wait(timeout=10)
                check(server.returncode==0,'exit')
            values=[sorted(xs)[math.ceil(.95*len(xs))-1] for xs in zip(*times)]
            p95.append(values[2])
            print('run',run+1,'first_ms',round(first[2],3),'p95_search_read_total_ms',*[round(v,3) for v in values],
                  'peak_MB',round(peak,3))
        print('offset',OFFSET,'local_refs',len(doc['references']),'upstream',doc['upstream_count'],
              'median_p95_ms',round(statistics.median(p95),3),'max_peak_MB',round(max(peaks),3))
        check(max(peaks)<30 and max(p95)<15,'تجاوز ميزانية الأداء')


if __name__=='__main__':main()
