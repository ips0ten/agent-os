"""فحص اكتشاف Pi وOMP دون إرسال طلب لنموذج أو طباعة سياق الجلسة."""
import json
import subprocess
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
TOOLS={'agent_os_context','agent_os_read','agent_os_search','agent_os_reference','agent_os_brief','query_expert_graph'}

def require(ok,where):
    if not ok:raise RuntimeError(where)

def rpc(host,cmd):
    flags=['--mode','rpc','--no-session','--offline','--no-extensions']
    if host=='omp':flags+=['--no-lsp','--no-ui']
    with subprocess.Popen([host,*flags],cwd=ROOT,stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL,text=True) as p:
        import select,time
        try:
            p.stdin.write(json.dumps({'type':cmd,'id':'discovery'})+'\n');p.stdin.flush()
            deadline=time.monotonic()+20
            while time.monotonic()<deadline:
                if not select.select([p.stdout],[],[],1)[0]:continue
                line=p.stdout.readline()
                if not line:break
                obj=json.loads(line)
                if obj.get('type')=='response' and obj.get('id')=='discovery' and obj.get('success'):
                    data=obj['data']
                    # قد يصل get_state قبل اكتمال اكتشاف MCP داخل OMP.
                    if host=='omp' and not all(t in json.dumps(data['dumpTools']) for t in TOOLS):
                        time.sleep(0.25)
                        p.stdin.write(json.dumps({'type':cmd,'id':'discovery'})+'\n');p.stdin.flush()
                        continue
                    return data
            raise RuntimeError(host+' RPC')
        finally:
            p.terminate()
            try:p.wait(timeout=5)
            except subprocess.TimeoutExpired:p.kill()

def main():
    gateway=ROOT/'adapters/portable/agent-os-v2'
    for base in ['.agents','.codex','.claude','.config/opencode']:
        require((Path.home()/base/'skills/agent-os-v2').resolve()==gateway,base)
    for host in ('pi','omp'):
        file=Path.home()/f'.{host}/agent/mcp.json'
        cfg=json.loads(file.read_text())['mcpServers']['agent-os-v2']
        require(cfg['args'][:2]==['-I','-B'] and Path(cfg['args'][-1]).resolve()==ROOT/'scripts/agent_os_mcp.py',host)
    pi=subprocess.check_output(['pi','mcp','list'],text=True,cwd=ROOT,timeout=30)
    require('agent-os-v2: connected' in pi and all(t in pi for t in TOOLS),'pi tools')
    commands=json.dumps(rpc('pi','get_commands'))
    require('agent-os-v2' in commands and '/legacy/skills/' not in commands,'pi gateway')
    print('Pi: MCP 6/6, RPC gateway OK')
    state=rpc('omp','get_state');context=json.dumps(state['systemPrompt'],ensure_ascii=False)
    require(all(t in json.dumps(state['dumpTools']) for t in TOOLS),'omp tools')
    require('agent-os-v2' in context and 'agent_os_context' in context and '/legacy/skills/' not in context,'omp gateway')
    print('OMP: RPC tools 6/6, gateway OK')
    msg={'jsonrpc':'2.0','id':1,'method':'tools/call','params':{'name':'agent_os_context','arguments':{}}}
    raw=subprocess.check_output([sys.executable,'-I','-B',str(ROOT/'scripts/agent_os_mcp.py')],input=json.dumps(msg)+'\n',text=True,timeout=10)
    ctx=json.loads(json.loads(raw)['result']['content'][0]['text'])
    require(ctx['routes']==json.loads((ROOT/'config/routes.json').read_text()),'routes')
    print('stdio: central routes',len(ctx['routes']),'links 4/4; autonomous choice not tested')

if __name__=='__main__':main()
