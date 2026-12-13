"""ربط العملاء المحليين دون استبدال تسجيل آخر؛ تراجع مشروط ببصمة الملف."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import tempfile
import tomllib

HOME = Path.home()
ROOT = HOME/'agent-os/Agent OS V2'
NAME = 'agent-os-v2'
CMD = str(ROOT/'.expert-graph/venv/bin/python')
ARGS = ['-I','-B',str(ROOT/'scripts/agent_os_mcp.py')]
CLIENTS = {
    'pi':'.pi/agent/mcp.json', 'omp':'.omp/agent/mcp.json',
    'codex':'.codex/config.toml','claude-code':'.claude.json',
    'claude-desktop':'.config/Claude/claude_desktop_config.json',
    'opencode':'.config/opencode/opencode.json',
    'antigravity':'.gemini/config/mcp_config.json',
    'gemini-cli':'.gemini/settings.json',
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
        else:
            existing=data.setdefault('mcpServers',{})
            if client=='pi': entry['exposure']='direct'
            if client=='antigravity': entry['disabled']=False
    if NAME in existing:
        if existing[NAME]!=entry: raise ValueError(f'تعارض: {client}')
        return original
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
    args=parser.parse_args()
    os.umask(0o077)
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
        return
    if not Path(CMD).is_file() or not Path(ARGS[-1]).is_file():
        raise SystemExit('المصدر المركزي غير متاح')
    changes={}
    for client,relative in CLIENTS.items():
        path=HOME/relative
        if path.is_symlink() or not path.parent.is_dir():
            print(client,'تخطي')
            continue
        before=path.read_bytes() if path.exists() else None
        after=config(client,before or b'')
        print(client,'جاهز' if before==after else 'إضافة')
        if before!=after: changes[client]=(path,before,after)
    if not args.apply or not changes: return
    folder=HOME/'.local/state/agent-os-mcp'
    folder.mkdir(exist_ok=True,parents=True)
    backup=Path(tempfile.mkdtemp(dir=folder))
    print('backup',backup,flush=True)
    for client,(_,before,_) in changes.items():
        if before is not None: (backup/client).write_bytes(before)
    (backup/'changes.json').write_text(json.dumps({k:hashlib.sha256(v[2]).hexdigest() for k,v in changes.items()}))
    for path,before,after in changes.values(): replace(path,before,after)

if __name__=='__main__': main()
