// لا تُرسل أسماء الملفات أو محتواها إلى سجل القياس.
import {spawnSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';

const script = name => fileURLToPath(new URL('../scripts/'+name+'.py',import.meta.url));
const python = process.env.PYTHON || 'python3';

export function record(tool, start, ok) {
  const session = process.env.AGENT_OS_SESSION;
  if (!session) return;
  const r = spawnSync(python,['-IB',script('telemetry'),'event','--session',session,
    '--tool',tool,'--status',ok?'ok':'error','--ms',String(performance.now()-start)],
    {timeout:3000,stdio:'ignore'});
  if (r.status !== 0) console.error(tool+' unobserved');
}

export function media(name, args, options={}) {
  if (!['ffmpeg','ffprobe'].includes(name)) throw Error('أداة غير معتمدة');
  const path = spawnSync(python,['-B',script('local_tools'),name],{encoding:'utf8',timeout:5000});
  if (path.status !== 0) throw Error('تعذر اكتشاف '+name);
  const start = performance.now();
  const p = spawnSync(path.stdout.trim(),args,{encoding:'utf8',timeout:240000,...options});
  record(name,start,p.status===0);
  if(p.status!==0) throw Error(p.stderr||p.error||name);
  return p.stdout;
}
