import assert from 'node:assert/strict';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';
import { mkdtempSync, mkdirSync, writeFileSync, rmSync } from 'node:fs';
import { attach, classify, label, record } from './activity.js';

const base = fileURLToPath(new URL('../../', import.meta.url));
const handlers = new Map(), log = [], statuses = [];
const ctx = { ui: { setStatus: (_, text) => statuses.push(text) } };
const name = 'mcp__agent-os-v2__agent_os_read';
const key = 'skills/blender-production/references/composition-map.md';
const title = 'Agent OS → Read [blender-production / composition-map.md]';
assert.equal(label(name, { key }, base), title);
assert.equal(label('mcp__agent_os_v2_agent_os_read', { key }, base), title);
assert.equal(label(name, { key: '../SECRET\x1b' }, base), 'Agent OS → Read');
assert.equal(classify('bash', { command: 'echo git' }), 'bash');
assert.equal(classify('bash', { command: '/usr/bin/ffmpeg SECRET' }), 'ffmpeg');
assert.equal(classify('SECRET', {}), 'other');
process.env.AGENT_OS_SESSION = 'invalid SECRET';
const api = {
  on(k, h) { handlers.set(k, h); },
  getAllTools: () => [name, 'agent_os_telemetry'].map(name => ({name, parameters: { properties: {session: {type:'string'}} }})),
};
attach(api, base, async (_, ...args) => { log.push(args); return true; });
const send = (type, data) => handlers.get(type)(data, ctx);
const input = { key };
await send('tool_call', {toolName:name, toolCallId:'a', input});
assert.match(input.session, /^[0-9a-f]{32}$/);
assert.ok(send('before_agent_start', {systemPrompt:''}).systemPrompt.includes(`view="receipt", session="${input.session}"`));
await send('tool_call', {toolName:'bash', toolCallId:'b', input:{command:'pytest SECRET'}});
await send('tool_result', {toolCallId:'b', isError:true, content:'SECRET'});
await send('tool_execution_end', {toolCallId:'b', isError:true});
assert.equal(statuses.at(-1), title);
await send('tool_result', {toolCallId:'a', isError:false});
assert.deepEqual(log.map(row => row.slice(0,3)), [[input.session,'pytest','start'],[input.session,'pytest','error']]);
assert.ok(!JSON.stringify([log,statuses]).includes('SECRET'));
const old = {key};
api.getAllTools = () => [];
await send('tool_call', { toolName:name, input:old, toolCallId:'c' });
assert.deepEqual(old, {key});
const lines = [{type:'tool_use', id:'x',name,input:{key}}, {type:'tool_result',tool_use_id:'x',content:'SECRET'}];
const result = spawnSync(process.execPath, [fileURLToPath(new URL('stream.mjs', import.meta.url))], {
  input: JSON.stringify({message:{content:lines}})+'\nSECRET', encoding:'utf8',
});
assert.equal(result.status, 0);
assert.equal(result.stdout, `${title}\n${title} · ok\n`);
const tmp = mkdtempSync(fileURLToPath(new URL('./fixture-', import.meta.url)));
try {
  mkdirSync(`${tmp}/scripts`);
  writeFileSync(`${tmp}/scripts/telemetry.py`, `import sys, os
assert sys.argv[1:] == 'event --tool git --status ok --ms 12 --session test'.split()
assert 'SECRET' not in str(os.environ)
`);
  process.env.DUMMY_TOKEN = 'SECRET';
  assert.equal(await record(tmp, 'test', 'git', 'ok', 12), true);
} finally { rmSync(tmp, {recursive:true}); }
console.log('نجحت محاكاة التوازي والتنقية والجلسة والإيصال والبث');
