// صفحة موثوقة مكتفية بذاتها. نحاكي تكبير سطح المكتب بتقليص CSS viewport وزيادة DPR معًا.
import {chromium} from 'playwright-core';
import {mkdir,readFile,writeFile} from 'node:fs/promises';
import {join} from 'node:path';
import {record} from './observed.mjs';

const [input,output]=process.argv.slice(2);
if (!input || !output) throw Error('node review-ui.mjs page.html new-directory');
const html=await readFile(input,'utf8');
await mkdir(output);
const start=performance.now();
let browser,completed=false;
try {
  browser=await chromium.launch({executablePath:process.env.CHROME_BIN||'/usr/bin/google-chrome',chromiumSandbox:true});
  const results=[];
  for(const width of [360,768,1440]) for(const zoom of [1,2]){
    const page=await browser.newPage({
      viewport:{width:width/zoom,height:900/zoom},deviceScaleFactor:zoom,serviceWorkers:'block'
    });
    const errors=[];
    page.on('pageerror',()=>errors.push('خطأ JavaScript'));
    await page.route('**/*',route=>{
      if(route.request().url()!=='https://review.invalid/') {
        errors.push('تبعية خارجية محجوبة');
        return route.abort();
      }
      return route.fulfill({contentType:'text/html; charset=utf-8',body:html,
        headers:{'Content-Security-Policy':"default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; font-src data:"}});
    });
    await page.goto('https://review.invalid/',{timeout:12000});
    await page.evaluate(()=>document.fonts.ready);
    const stats=await page.evaluate(()=>{
      const root=document.documentElement;
      const clipped=[...document.querySelectorAll('body *')].filter(el=>{
        const style=getComputedStyle(el);
        return el.clientWidth>0 && el.textContent.trim() && (
          (['hidden','clip'].includes(style.overflowX) && el.scrollWidth>el.clientWidth+1) ||
          (['hidden','clip'].includes(style.overflowY) && el.scrollHeight>el.clientHeight+1));
      }).map(el=>el.id||el.tagName);
      return {rtl:getComputedStyle(root).direction==='rtl',cssWidth:innerWidth,
        dpr:devicePixelRatio,overflow:root.scrollWidth>innerWidth+1,clipped,
        content:!!document.body.innerText.trim()};
    });
    const screenshot=width+'-'+zoom+'x.png';
    await page.screenshot({path:join(output,screenshot),fullPage:true,animations:'disabled',timeout:12000});
    const passed=stats.rtl && stats.content && !stats.overflow && !stats.clipped.length &&
      !errors.length && stats.cssWidth===width/zoom && stats.dpr===zoom;
    results.push({width,zoom,...stats,screenshot,errors,passed});
    await page.close();
  }
  const report={browser:browser.version(),zoom:'viewport+dpr',results,passed:results.every(r=>r.passed)};
  await writeFile(join(output,'ui.json'),JSON.stringify(report,null,2)+'\n');
  console.log(JSON.stringify(report));
  completed=report.passed;
  if(!report.passed) process.exitCode=1;
} finally {
  await browser?.close();
  record('playwright',start,completed);
}
