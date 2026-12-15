import assert from 'node:assert/strict';
import { chromium } from '../Agent OS V2/production/node_modules/playwright-core/index.mjs';

const uncapped = process.argv.includes('--uncapped');
const browser = await chromium.launch({
  executablePath:process.env.CHROME || '/usr/bin/google-chrome',
  args:uncapped ? ['--disable-frame-rate-limit','--disable-gpu-vsync'] : [],
});
console.log(`Chrome ${browser.version()} · requestAnimationFrame · ${uncapped ? 'uncapped' : 'default'}`);
try {
  for (const [width,height,deviceScaleFactor] of [[1440,900,1],[390,844,2]]) {
    const page = await browser.newPage({viewport:{width,height},deviceScaleFactor});
    const baseline = await page.evaluate(async () => {
      const start = await new Promise(requestAnimationFrame);
      let end;
      for (let i=0; i<60; i++) end = await new Promise(requestAnimationFrame);
      return 60000/(end-start);
    });
    console.log(`about:blank: ${baseline.toFixed(1)} fps`);
    await page.goto(new URL('../docs/index.html',import.meta.url).href);
    await page.evaluate(()=>document.fonts.ready);
    await page.evaluate(()=>Promise.all(document.getAnimations().filter(a=>a.effect.getTiming().iterations!==Infinity).map(a=>a.finished)));
    const canvas = page.locator('canvas');
    const transform = () => canvas.evaluate(el=>el.style.transform);
    const before = await transform();
    const timing = await page.evaluate(async () => {
      const frames = [];
      const hero = document.querySelector('.hero');
      for (let i=0; i<151; i++) {
        const time = await new Promise(requestAnimationFrame);
        if (i>=30) frames.push(time);
        hero.dispatchEvent(new PointerEvent('pointermove',{clientX:innerWidth*i/150,clientY:200}));
      }
      const deltas = frames.slice(1).map((time,i)=>time-frames[i]).sort((a,b)=>a-b);
      return {fps:120000/(frames.at(-1)-frames[0]),p95:deltas[113]};
    });
    assert.notEqual(await transform(),before);
    console.log(`${width} DPR ${deviceScaleFactor}: ${timing.fps.toFixed(1)} fps · frame P95 ${timing.p95.toFixed(2)} ms`);
    await page.locator('#catalog').scrollIntoViewIfNeeded();
    const settle = () => page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve()))));
    await settle();
    const paused = await transform();
    await settle();
    assert.equal(await transform(),paused);
    await page.emulateMedia({reducedMotion:'reduce'});
    await page.evaluate(()=>scrollTo(0,0));
    await settle();
    assert.equal(await transform(),'none');
    for (const theme of ['dark','light']) {
      if (theme==='light') await page.click('#theme');
      const ratios = await page.evaluate(()=>{
        const style = getComputedStyle(document.documentElement);
        function luminance(token) {
          const hex = style.getPropertyValue('--'+token).trim();
          const [r,g,b] = hex.slice(1).match(/../g).map(pair=>{
            const c=parseInt(pair,16)/255;
            return c<=.04045 ? c/12.92 : ((c+.055)/1.055)**2.4;
          });
          return .2126*r+.7152*g+.0722*b;
        }
        function ratio(a,b) {
          const [low,high] = [a,b].map(luminance).sort((a,b)=>a-b);
          return (high+.05)/(low+.05);
        }
        const text = ['ink','muted','signal'].flatMap(token=>['base','deep'].map(bg=>ratio(token,bg)));
        return {text:Math.min(...text,ratio('action','on-action')),field:Math.min(ratio('field','base'),ratio('field','deep'))};
      });
      console.log(theme,ratios);
      assert.ok(ratios.text>=4.5 && ratios.field>=3);
    }
    await page.close();
  }
} finally { await browser.close(); }
