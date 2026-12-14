// قارئ جانبي؛ لا يعيد بث الرسائل الأصلية أو نتائج الأدوات.
import { createInterface } from 'node:readline';
import { fileURLToPath } from 'node:url';
import { attach, sessionId, record } from './activity.js';

const base = fileURLToPath(new URL('../../', import.meta.url));
const handlers = new Map();
const ctx = { ui: { setStatus(_, title) { if (title) console.log(title); } } };
const save = process.argv.includes('--record');
if (save) {
  process.env.AGENT_OS_SESSION = sessionId();
  console.error(`Agent OS → session=${process.env.AGENT_OS_SESSION}`);
}
attach({ on: (key, handler) => handlers.set(key, handler) }, base, save ? record : async () => true);
const active = new Set();
async function accept(e) {
  if (!e || typeof e !== 'object') return;
  const id = e.toolCallId ?? e.tool_use_id ?? e.id;
  if (typeof id !== 'string' || !id || id.length > 512) return;
  if (['tool_use', 'tool_call', 'tool_execution_start'].includes(e.type)) {
    const name = e.toolName ?? e.name;
    if (typeof name !== 'string' || active.has(id) || active.size >= 256) return;
    active.add(id);
    await handlers.get('tool_call')({ toolName: name, input: e.input ?? e.args, toolCallId: id }, ctx);
  } else if (['tool_result', 'tool_execution_end'].includes(e.type) && active.has(id)) {
    const failure = e.isError ?? e.is_error ?? (e.type === 'tool_result' && e.tool_use_id ? false : undefined);
    if (typeof failure !== 'boolean') return;
    active.delete(id);
    await handlers.get('tool_result')({ toolCallId: id, isError: failure }, ctx);
  }
}
for await (const line of createInterface({ input: process.stdin })) {
  let e;
  try { e = JSON.parse(line); } catch { continue; }
  if (Array.isArray(e?.message?.content)) {
    for (const part of e.message.content) await accept(part);
  } else await accept(e);
}
