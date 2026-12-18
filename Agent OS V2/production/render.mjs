// تشغيل محلي صريح لملف HTML موثوق، وليس أداة تنفيذ عبر MCP.
import {chromium} from 'playwright-core';
import {media,record} from './observed.mjs';
import {segments} from './segments.mjs';
import {access, mkdtemp, readFile, rm, link, writeFile} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import {dirname,join,resolve} from 'node:path';
import {fileURLToPath} from 'node:url';

const [input,output,w='1280',h='720',rate='30',length='90']=process.argv.slice(2);
const [width,height,fps,frames]=[w,h,rate,length].map(Number);
if(!input||!output?.endsWith('.webm')||![width,height,fps,frames].every(Number.isSafeInteger)||
   width<64||height<64||width%2||height%2||width>4096||height>4096||fps<1||fps>60||frames<2||frames>1800)
  throw Error('node render.mjs scene.html out.webm [width height fps frames]');
const parts=segments(width,height,frames,Number(process.env.AGENT_OS_PIXEL_LIMIT || 1.5e9));
const target=resolve(output);
try{await access(target);throw Error('ملف الإخراج موجود')}catch(e){if(e.code!=='ENOENT')throw e}
const base=dirname(fileURLToPath(import.meta.url));
const modules=new Map([['/gsap.js','gsap/dist/gsap.min.js'],['/three.module.min.js','three/build/three.module.min.js'],['/three.core.min.js','three/build/three.core.min.js'],...['SVGRenderer','Projector'].map(n=>[`/renderers/${n}.js`,`three/examples/jsm/renderers/${n}.js`])]);
const html=await readFile(input,'utf8');
// جرّب المرمّز على الدقة المطلوبة قبل التقاط الدفعة.
media('ffmpeg',['-nostdin','-v','error','-f','lavfi','-i', 'color=s='+width+'x'+height,
  '-frames:v','1','-c:v','libvpx-vp9','-f','null','-']);
const stage=await mkdtemp(join(dirname(target),'.agent-export-'));
let browser;
const started=performance.now();
let captured=false;
let encodingMs=0;
try{
  browser=await chromium.launch({executablePath:process.env.CHROME_BIN||'/usr/bin/google-chrome',chromiumSandbox:true});
  const page=await browser.newPage({viewport:{width,height},serviceWorkers:'block'});
  const errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  await page.route('**/*',async route=>{
    const url=new URL(route.request().url());
    if(url.origin!=='https://scene.invalid')return route.abort();
    if(url.pathname==='/')return route.fulfill({contentType:'text/html; charset=utf-8',headers:{'Content-Security-Policy':"default-src 'none'; script-src 'self' 'unsafe-inline'; img-src data:; style-src 'unsafe-inline'; font-src data:; connect-src 'none'"},body:html});
    const mod=modules.get(url.pathname);
    if(!mod)return route.abort();
    return route.fulfill({contentType:'application/javascript',path:join(base,'node_modules',mod)});
  });
  await page.goto('https://scene.invalid/');
  if(errors.length)throw Error(errors.join('; '));
  await page.waitForFunction(()=>typeof window.drawFrame==='function',null,{timeout:6000});
  await page.evaluate(()=>document.fonts.ready);
  const dest=join(stage,'master.webm');
  const playlist=[];
  for(const [start,end] of parts){
    const dir=await mkdtemp(join(tmpdir(),'agent-frames-'));
    try {
      for(let i=start;i<end;i++){
        await page.evaluate(args=>window.drawFrame(...args),[i,fps,frames]);
        if(errors.length)throw Error(errors.join('; '));
        await page.screenshot({path:join(dir,`${i-start}.png`),timeout:10000});
      }
      const part='part-'+start+'.webm';
      const encodeStart=performance.now();
      media('ffmpeg',['-nostdin','-v','error','-framerate',rate,'-i',join(dir,'%d.png'),
        '-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709',
        '-c:v','libvpx-vp9','-crf','18','-b:v','0','-row-mt','1','-threads','4','-cpu-used','2',
        parts.length===1?dest:join(stage,part)]);
      encodingMs+=performance.now()-encodeStart;
      playlist.push('file '+part,'duration '+((end-start)/fps).toFixed(9));
    } finally { await rm(dir,{recursive:true,force:true}); }
  }
  await browser.close();browser=null;
  record('playwright',started+encodingMs,true);
  captured=true;
  if(parts.length>1){
    await writeFile(join(stage,'parts.txt'),playlist.join('\n')+'\n');
    media('ffmpeg',['-nostdin','-v','error','-f','concat','-safe','1','-i','parts.txt',
      '-c','copy','-bsf:v','setts=pts=round(N/TB/'+fps+'):dts=round(N/TB/'+fps+')','master.webm'],{cwd:stage});
  }
  const info=JSON.parse(media('ffprobe',['-v','error','-count_frames','-show_streams','-show_entries',
    'frame=pts_time','-of','json',dest]));
  const [s]=info.streams;
  if(info.frames.length!==frames || info.frames.some((f,i)=>!(Math.abs(Number(f.pts_time)-i/fps)<=0.001)))
    throw Error('خلل في استمرارية الخط الزمني');
  if(s.width!==width||s.height!==height||Number(s.nb_read_frames)!==frames||s.r_frame_rate!==`${fps}/1`)throw Error('فشل فحص الملف بعد فك الترميز');
  await link(dest,target);
  console.log(JSON.stringify({target,width,height,fps,frames,parts,codec:s.codec_name,audio:false,visual_review:'pending'}));
}finally{
  if(!captured) record('playwright',started+encodingMs,false);
  await browser?.close();
  await rm(stage,{recursive:true,force:true});
}
