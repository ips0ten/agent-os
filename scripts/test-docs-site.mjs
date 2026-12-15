import { chromium } from '../Agent OS V2/production/node_modules/playwright-core/index.mjs';
import assert from 'node:assert/strict';
import { existsSync } from 'node:fs';

const browser = await chromium.launch({executablePath: process.env.CHROME || '/usr/bin/google-chrome', headless:true});
try {
  const page = await browser.newPage();
  page.setDefaultTimeout(4000);
  const errors=[];
  page.on('pageerror', error => errors.push(error.message));
  for (const width of [390,1280]) {
    await page.setViewportSize({width,height:860});
    for (const file of ['index','01','02','03','04','05','06','07']) {
      await page.goto(new URL(`../docs-site/${file}.html`,import.meta.url).href);
      for (const lang of ['ar','en']) {
        if (await page.evaluate(()=>document.documentElement.lang)!==lang) await page.click('#language');
        assert.equal(await page.evaluate(()=>document.documentElement.lang),lang);
        assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),`${file}/${width}/${lang}`);
        for (const url of await page.locator('a').evaluateAll(links=>links.map(a=>a.href))) {
          if (url.startsWith('file:')) assert.ok(existsSync(new URL(url)),url);
        }
      }
      if (file==='03') {
        await page.fill('#filter','blender-production');
        assert.equal(await page.textContent('#count'),'1 / 51');
        await page.click('#find');
        await page.fill('#query','telemetry');
        assert.ok(await page.locator('#results a').count()>0);
        await page.keyboard.press('Escape');
        const old=await page.getAttribute('#theme','aria-pressed');
        await page.click('#theme');
        assert.notEqual(await page.getAttribute('#theme','aria-pressed'),old);
      }
    }
  }
  assert.deepEqual(errors,[]);
  console.log('Chrome: 8 صفحات × عرضين × لغتين، الروابط والبحث والتصفية والإغلاق والمظهر سليمة');
} finally { await browser.close(); }
