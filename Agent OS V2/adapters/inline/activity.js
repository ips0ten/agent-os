import { execFile } from 'node:child_process';
import { randomBytes } from 'node:crypto';
import { existsSync } from 'node:fs';
import { join } from 'node:path';

// يثبت المثبّت مسار الحزمة المراجعة، لا مجلد المشروع المفتوح.
const root = '__V2_ROOT__';
const operations = /^(?:(?:mcp__)?agent[-_]os[-_]v2_{1,2})?agent_os_(read|search|context|brief|reference|telemetry)$/;
const tools = new Set(['read', 'edit', 'write', 'bash', 'blender', 'ffmpeg', 'ffprobe', 'git', 'pytest', 'aria2c']);

export function classify(name, input) {
  if (name === 'bash' && typeof input?.command === 'string') {
    if (/[;&|`\n<>]|\$\(/.test(input.command)) return 'bash';
    if (/^\s*python3?\s+(?:-[BI]+\s+)?scripts\/check\.py(?:\s|$)/.test(input.command)) return 'check';
    const match = /^\s*(?:\/[\w./-]+\/)?(blender|ffmpeg|ffprobe|aria2c|git|pytest)(?=\s|$)/.exec(input.command);
    if (match) return match[1];
  }
  return tools.has(name) ? name : 'other';
}

export function label(name, input, base = root) {
  const op = operations.exec(name)?.[1];
  if (!op) return `Agent OS → ${classify(name, input)}`;
  let title = `Agent OS → ${op[0].toUpperCase()}${op.slice(1)}`;
  const key = op === 'search' ? input?.skill : op === 'read' ? input?.key : null;
  if (typeof key !== 'string' || key.length > 512) return title;
  const segments = key.replace(/^skills\//, '').split('/');
  const skill = segments[0];
  if (!/^[a-z][a-z0-9-]{0,63}$/.test(skill)) return title;
  if (['routing', 'index', 'triggers', 'decision-forks'].includes(key)) return `${title} [${key}]`;
  if (segments.some(s => !/^[a-zA-Z0-9_][a-zA-Z0-9_.-]*$/.test(s))) return title;
  if (segments.length === 1) segments.push('SKILL.md');
  const file = segments.at(-1);
  if (file.length > 100 || !existsSync(join(base, 'skills', ...segments))) return title;
  return `${title} [${skill}${op === 'read' ? ` / ${file}` : ''}]`;
}

export function sessionId() {
  const id = process.env.AGENT_OS_SESSION;
  return id && /^[A-Za-z0-9_][A-Za-z0-9_-]{0,63}$/.test(id) ? id : randomBytes(16).toString('hex');
}

export function record(base, session, tool, status, ms) {
  if (!existsSync(join(base, 'scripts', 'telemetry.py'))) return Promise.resolve(false);
  return new Promise(resolve => {
    const args = ['-I', '-B', join(base, 'scripts', 'telemetry.py'), 'event', '--tool', tool,
      '--status', status, '--ms', String(ms), '--session', session];
    execFile('/usr/bin/python3', args, { cwd: base, timeout: 2000, maxBuffer: 8192,
      env: { HOME: process.env.HOME, PATH: '/usr/bin:/bin', XDG_STATE_HOME: process.env.XDG_STATE_HOME } },
      error => resolve(!error));
  });
}

export default function activity(api) { attach(api, root, record); }

export function attach(api, base, emit) {
  let session = sessionId();
  const calls = new Map();
  const show = (ctx, text) => {
    try { if (ctx?.hasUI !== false) ctx?.ui?.setStatus?.('agent-os-v2', text); } catch { /* واجهة اختيارية */ }
  };
  api.on('session_start', () => { calls.clear(); session = sessionId(); });
  api.registerCommand?.('agent-os-session', {
    description: 'معرّف جلسة Agent OS للإيصال',
    handler: async (_, ctx) => { ctx.ui?.notify?.(`Agent OS → ${session}`, 'info'); },
  });
  api.on('before_agent_start', event => {
    try {
      const receipt = api.getAllTools?.().find(t => operations.exec(t.name)?.[1] === 'telemetry');
      if (typeof event.systemPrompt !== 'string') return;
      if (!receipt?.parameters?.properties?.session) {
        return { systemPrompt: `${event.systemPrompt}\nلمهمة غير تافهة مرّر session="${session}" في أدوات Agent OS عند دعمها واطلب agent_os_telemetry(view="receipt",session="${session}") قبل التسليم. عند عدم توفرها اذكر unobserved.` };
      }
      const rule = `لعمل Agent OS فقط: استخدم session="${session}" حيث تدعمه الأداة. قبل الرد الختامي اطلب ${receipt.name}(view="receipt", session="${session}") بعد انتهاء الأدوات. لخّص فقط ما أثبته إيصال هذه الجلسة، وصرّح بتعذره عند الفشل.`;
      if (Array.isArray(event.systemPromptOptions?.promptGuidelines)) event.systemPromptOptions.promptGuidelines.push(rule);
      else return { systemPrompt: `${event.systemPrompt}\n${rule}` };
    } catch { /* لا تغيّر الطلب عند غياب العقد */ }
  });
  api.on('tool_call', async (event, ctx) => {
    try {
      const { toolName: name, input, toolCallId: id } = event;
      const internal = operations.test(name);
      if (internal && input && input.session == null && Object.isExtensible(input)) {
        try {
          const tool = api.getAllTools?.().find(t => t.name === name);
          if (tool?.parameters?.properties?.session?.type === 'string') input.session = session;
        } catch { /* يبقى العرض حيًا عند غياب المخطط */ }
      }
      const item = { title: label(name, input, base), tool: internal ? null : classify(name, input), start: performance.now() };
      calls.set(id, item);
      show(ctx, item.title);
      if (item.tool) {
        item.pending = emit(base, session, item.tool, 'start', 0).catch(() => false);
      }
    } catch { /* لا تحجب الأداة بسبب فشل الرصد */ }
  });
  async function finish(event, ctx) {
    const item = calls.get(event.toolCallId);
    if (!item) return;
    calls.delete(event.toolCallId);
    const status = event.isError ? 'error' : 'ok';
    show(ctx, [...calls.values()].at(-1)?.title ?? `${item.title} · ${status}`);
    if (!item.tool) return;
    const ms = Math.round(performance.now() - item.start);
    const id = session;
    try {
      const started = await item.pending;
      if (!await emit(base, id, item.tool, status, ms) || !started) show(ctx, 'Agent OS → تعذر التسجيل');
    } catch { show(ctx, 'Agent OS → تعذر التسجيل'); }
  }
  api.on('tool_result', finish);
  api.on('tool_execution_end', finish);
  api.on('agent_end', (_, ctx) => { calls.clear(); show(ctx, undefined); session = sessionId(); });
}
