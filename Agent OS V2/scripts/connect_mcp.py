"""ربط العملاء المحليين دون استبدال تسجيل آخر؛ تراجع مشروط ببصمة الملف."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import tempfile
import sys
import subprocess
import tomllib

HOME = Path.home()
ROOT = Path(__file__).resolve().parents[1]
if (HOME/'agent-os/Agent OS V2').resolve() == ROOT:
    ROOT = HOME/'agent-os/Agent OS V2'
NAME = 'agent-os-v2'
OLD_CMD = str(ROOT/'.expert-graph/venv/bin/python')
CMD = sys.executable
ARGS = ['-I','-B',str(ROOT/'scripts/agent_os_mcp.py')]
CLIENTS = {
    'pi':'.pi/agent/mcp.json', 'omp':'.omp/agent/mcp.json',
    'codex':'.codex/config.toml','claude-code':'.claude.json',
    'claude-desktop':'.config/Claude/claude_desktop_config.json',
    'opencode':'.config/opencode/opencode.json',
    'antigravity':'.gemini/config/mcp_config.json',
    'gemini-cli':'.gemini/settings.json',
    'cursor':'.cursor/mcp.json',
    'windsurf':'.codeium/windsurf/mcp_config.json',
    'vscode':'.config/Code/User/mcp.json',
}


def config(client, original):
    entry = dict(command=CMD,args=ARGS)
    if client=='codex':
        existing = tomllib.loads(original.decode()).get('mcp_servers',{})
        content = original + ('\n[mcp_servers.agent-os-v2]\ncommand = '+json.dumps(CMD)+'\nargs = '+json.dumps(ARGS)+'\n').encode()
    else:
        data=json.loads(original or b'{}')
        if client=='opencode':
            existing=data.setdefault('mcp',{}).setdefault('servers',{})
            entry={'type':'local','command':[CMD,'-u',*ARGS]}
        elif client=='vscode':
            existing=data.setdefault('servers',{})
            entry['type']='stdio'
        else:
            existing=data.setdefault('mcpServers',{})
            if client=='pi': entry['exposure']='direct'
            if client=='antigravity': entry['disabled']=False
    if NAME in existing:
        if existing[NAME]==entry: return original
        previous=dict(entry,command=([OLD_CMD,'-u',*ARGS] if client=='opencode' else OLD_CMD))
        if existing[NAME]!=previous: raise ValueError(f'تعارض: {client}')
        if client=='codex':
            old=json.dumps(OLD_CMD).encode()
            if original.count(old)!=1: raise ValueError(client)
            upgraded=original.replace(old,json.dumps(CMD).encode())
            if tomllib.loads(upgraded.decode())['mcp_servers'][NAME]!=entry: raise ValueError(client)
            return upgraded
    if client=='codex':
        assert tomllib.loads(content.decode())['mcp_servers'][NAME]==entry
        return content
    existing[NAME]=entry
    return (json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode()


def replace(path, before, after):
    if path.is_symlink() or (path.read_bytes() if path.exists() else None)!=before:
        raise RuntimeError('تغير الملف، توقفت: '+str(path))
    if after is None:
        path.unlink()
        return
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
        f.write(after)
    os.replace(f.name,path)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    group=parser.add_mutually_exclusive_group()
    group.add_argument('--apply',action='store_true')
    group.add_argument('--rollback',type=Path)
    group.add_argument('--stdio',action='store_true',help='عرض إعداد الاتصال اليدوي دون كتابة')
    parser.add_argument('--all',action='store_true',help='تهيئة العملاء حتى قبل تشغيلهم لأول مرة')
    parser.add_argument('--gateway',action='store_true',help='ربط مهارة البوابة')
    parser.add_argument('--client',action='append',choices=CLIENTS,help='حصر التغيير في هذا العميل')
    args=parser.parse_args()
    os.umask(0o077)
    if args.stdio:
        print(json.dumps({'mcpServers':{NAME:{'command':CMD,'args':ARGS}}},indent=2,ensure_ascii=False))
        return
    if args.rollback:
        for client,sha in json.loads((args.rollback/'changes.json').read_text()).items():
            path=HOME/CLIENTS[client]
            old=args.rollback/client
            now=path.read_bytes() if path.exists() else None
            if now is None or hashlib.sha256(now).hexdigest()!=sha:
                print(client,'تخطي: تغيّر الإعداد')
                continue
            replace(path,now,old.read_bytes() if old.exists() else None)
            print(client,'تراجع')
        manifest=args.rollback/'gateway.json'
        if manifest.exists():
            subprocess.run([sys.executable,'-B',str(ROOT/'scripts/link_v2_gateway.py'),'--rollback','--manifest',str(manifest)],check=True)
        return
    if not Path(CMD).is_file() or not Path(ARGS[-1]).is_file():
        raise SystemExit('المصدر المركزي غير متاح')
    if args.gateway:
        calls=[{'jsonrpc':'2.0','id':i,'method':'tools/call','params':{'name':'agent_os_'+name,'arguments':params}} for i,(name,params) in enumerate([('context',{}),('read',{'key':'software-delivery'}),('search',{'query':'GitHub MySQL backups remote storage'})])]
        probe=subprocess.run([CMD,*ARGS],input=''.join(json.dumps(c)+'\n' for c in calls),capture_output=True,text=True,timeout=30,check=True)
        ctx,skill,hits=[json.loads(json.loads(line)['result']['content'][-1]['text']) for line in probe.stdout.splitlines()]
        if not ctx['routes'] or not skill['text'] or not hits['evidence']: raise SystemExit('فشل فحص MCP')
        print('نجح فحص MCP والبحث المحلي، عدد المهارات:',len(ctx['routes']))
    changes={}
    for client,relative in CLIENTS.items():
        if args.client and client not in args.client: continue
        path=HOME/relative
        if path.is_symlink() or (not args.all and not path.parent.is_dir()):
            print(client,'تخطي')
            continue
        before=path.read_bytes() if path.exists() else None
        try:
            after=config(client,before or b'')
        except (ValueError,AttributeError,TypeError) as error:
            raise SystemExit(f'تعذّر دمج {path} بأمان. راجع صيغة الملف أو تسجيل {NAME}. لم يُعدّل أي إعداد.') from error
        print(client,'جاهز' if before==after else 'إضافة')
        if before!=after: changes[client]=(path,before,after)
    if not args.apply: return
    gateway=ROOT/'adapters/portable/agent-os-v2'
    if args.gateway:
        sys.path.insert(0,str(ROOT/'scripts'))
        from link_v2_gateway import default_targets
        targets=default_targets()
        for target in targets:
            link=target/gateway.name
            if os.path.lexists(link) and not (link.is_symlink() and link.resolve()==gateway.resolve()):
                raise SystemExit('تعارض في بوابة المهارات: '+str(link))
        if all((t/gateway.name).is_symlink() for t in targets): args.gateway=False
    if not changes and not args.gateway: return
    folder=HOME/'.local/state/agent-os-mcp'
    folder.mkdir(exist_ok=True,parents=True)
    backup=Path(tempfile.mkdtemp(dir=folder))
    print('backup',backup,flush=True)
    for client,(_,before,_) in changes.items():
        if before is not None: (backup/client).write_bytes(before)
    (backup/'changes.json').write_text(json.dumps({k:hashlib.sha256(v[2]).hexdigest() for k,v in changes.items()}))
    for path,before,after in changes.values():
        path.parent.mkdir(parents=True,exist_ok=True)
        replace(path,before,after)
    if args.gateway:
        for target in targets: target.mkdir(parents=True,exist_ok=True)
        subprocess.run([sys.executable,'-B',str(ROOT/'scripts/link_v2_gateway.py'),'--manifest',str(backup/'gateway.json')],check=True)

if __name__=='__main__': main()
