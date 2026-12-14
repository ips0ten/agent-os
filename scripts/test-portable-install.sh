#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
sandbox=$(mktemp -d)
export HOME="$sandbox"
trap 'rm -rf -- "$sandbox"' EXIT
mkdir -p "$HOME/نسخة جديدة" "$HOME/.pi/agent"
printf '%s' '{"mcpServers":{"other":{"command":"other"}}}' > "$HOME/.pi/agent/mcp.json"
cp "$HOME/.pi/agent/mcp.json" "$HOME/original"
git archive "${1:-HEAD}" | tar -x -C "$HOME/نسخة جديدة"
cd "$HOME/نسخة جديدة"
bash install.sh --stdio | python3 -I -c 'import json,sys; assert json.load(sys.stdin)["mcpServers"]["agent-os-v2"]["args"][-1].endswith("agent_os_mcp.py")'
bash install.sh --preview >/dev/null
test ! -e "$HOME/.claude.json"
bash install.sh >/dev/null
bash install.sh >/dev/null
python3 -I -B - <<'PY'
import json, pathlib, subprocess, tomllib
h=pathlib.Path.home()
assert len(list(h.glob('.local/state/agent-os-mcp/tmp*')))==1
assert all((h/p/'skills/agent-os-v2/SKILL.md').is_file() for p in ['.agents','.claude','.codex','.config/opencode','.gemini/config'])
for path in ['.pi/agent/mcp.json','.omp/agent/mcp.json','.codex/config.toml','.claude.json','.config/Claude/claude_desktop_config.json','.config/opencode/opencode.json','.gemini/config/mcp_config.json','.gemini/settings.json','.cursor/mcp.json','.codeium/windsurf/mcp_config.json','.config/Code/User/mcp.json']:
    text=(h/path).read_text()
    if path.endswith('toml'): servers=tomllib.loads(text)['mcp_servers']
    elif 'opencode' in path: servers=json.loads(text)['mcp']['servers']
    elif '/Code/' in path: servers=json.loads(text)['servers']
    else: servers=json.loads(text)['mcpServers']
    if path.startswith('.pi'): assert servers['other']['command']=='other'
    cfg=servers['agent-os-v2']
    cmd=cfg['command'] if isinstance(cfg['command'],list) else [cfg['command'],*cfg['args']]
    assert str(pathlib.Path.cwd()) in cmd[-1]
    msg={'id':1,'jsonrpc':'2.0','method':'tools/call','params':{'name':'agent_os_context','arguments':{}}}
    out=subprocess.check_output(cmd,input=json.dumps(msg)+'\n',text=True,cwd=h,timeout=15)
    assert len(json.loads(json.loads(out)['result']['content'][-1]['text'])['routes'])==51
print('11 configurations, 5 links, 51 skills, repeat OK')
PY
bash install.sh --rollback "$HOME"/.local/state/agent-os-mcp/tmp* >/dev/null
cmp "$HOME/original" "$HOME/.pi/agent/mcp.json"
test ! -L "$HOME/.agents/skills/agent-os-v2"
test ! -e "$HOME/.claude.json"
echo 'rollback OK'
