import { chromium } from '../Agent OS V2/production/node_modules/playwright-core/index.mjs';
import assert from 'node:assert/strict';
import { existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

const base = new URL(process.argv[2] || '../docs/', import.meta.url);
const browser = await chromium.launch({executablePath: process.env.CHROME || '/usr/bin/google-chrome'});
try {
  const page = await browser.newPage();
  page.setDefaultTimeout(6000);
  const errors = [], checked = new Set(), anchors = new Map(), fragments = new Set();
  page.on('pageerror', error => errors.push(error.message));
  page.on('console', message => { if (message.type()==='error') errors.push(message.text()); });
  page.on('requestfailed', request => errors.push(request.url()));
  page.on('response', response => { if (response.status() >= 400) errors.push(`${response.status()} ${response.url()}`); });
  for (const width of [390,1440]) {
    await page.setViewportSize({width,height:width===390 ? 844 : 900});
    for (const file of ['index','01','02','03','04','05','06','07']) {
      await page.goto(new URL(`${file}.html`, base).href);
      anchors.set(new URL(page.url()).pathname, new Set(await page.locator('[id]').evaluateAll(nodes=>nodes.map(n=>n.id))));
      if (file!=='index') assert.equal(await page.locator('aside nav:first-child a').count(),8);
      else if (width===390) assert.equal(await page.getAttribute('html','data-theme'),'dark');
      for (const lang of ['ar','en']) {
        if (await page.getAttribute('html','lang') !== lang) await page.click('#language');
        assert.equal(await page.getAttribute('html','dir'),lang === 'ar' ? 'rtl' : 'ltr');
        for (const theme of ['light','dark']) {
          if (await page.getAttribute('html','data-theme') !== theme) await page.click('#theme');
          assert.equal(await page.getAttribute('html','data-theme'),theme);
          await page.evaluate(()=>document.fonts.ready);
          assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),`${file}/${width}/${lang}/${theme}`);
          if (process.env.SHOTS && ['index','03'].includes(file)) {
            await page.evaluate(()=>window.scrollTo(0,0));
            await page.screenshot({path:`${process.env.SHOTS}/${file}-${width}-${lang}-${theme}.png`,animations:'disabled'});
          }
        }
        const links = await page.locator('a,script[src],link:not([rel=canonical])').evaluateAll(nodes => nodes.map(n=>n.href || n.src));
        for (const link of links) {
          const url = new URL(link);
          if (url.hostname === 'github.com') {
            const path = url.pathname.match(/^\/ips0ten\/agent-os\/(?:tree|blob)\/main\/(.*)/);
            assert.ok(path && existsSync(new URL('../'+path[1],import.meta.url)),link);
            continue;
          }
          if (url.protocol==='file:' && !link.startsWith(base.href)) {
            assert.ok(existsSync(fileURLToPath(url)),link);
            continue;
          }
          assert.ok(link.startsWith(base.href),link);
          if (url.hash) fragments.add(url.pathname + url.hash);
          if (checked.has(url.pathname)) continue;
          if (url.protocol==='file:') assert.ok(existsSync(fileURLToPath(url)),link);
          else assert.ok((await page.request.get(link)).ok(),link);
          checked.add(url.pathname);
        }
        if (file==='index' || file==='03') {
          const total = await page.locator('.catalog section').count();
          assert.ok(total>0);
          assert.equal(await page.locator('.meta').count(),total);
          await page.keyboard.press(lang==='ar' ? '/' : 'Control+k');
          assert.equal(await page.evaluate(()=>document.activeElement.id),'query');
          await page.keyboard.press('Escape');
          await page.fill('#filter','blender-production');
          assert.equal(await page.textContent('#count'),`1 / ${total}`);
          await page.selectOption('#domain','ai');
          assert.equal(await page.textContent('#count'),`0 / ${total}`);
          assert.ok(await page.isVisible('#empty'));
          await page.fill('#filter','');
          assert.ok(await page.isVisible('#skill-prompt-engineering'));
          await page.click('#clear');
          assert.equal(await page.locator('.catalog section:visible').count(),total);
          await page.click('#find');
          await page.fill('#query','telemetry');
          assert.ok(await page.locator('#results a').count()>0);
          await page.keyboard.press('Escape');
        }
      }
      if (file==='index') {
        await page.click('#replay');
        assert.ok(await page.locator('#proof.pending').count());
        await page.waitForSelector('#proof:not(.pending)');
        await page.emulateMedia({reducedMotion:'reduce'});
        for (const scenario of await page.locator('[data-owner]').all()) {
          await scenario.click();
          assert.ok((await page.textContent('#proof')).includes(await scenario.getAttribute('data-owner')));
        }
        assert.equal(await page.locator('.layers button').count(),5);
        for (const button of await page.locator('.layers button').all()) {
          await button.click();
          assert.ok(await page.isVisible('#'+await button.getAttribute('aria-controls')+' a'));
        }
        await page.emulateMedia({reducedMotion:'no-preference'});
      }
    }
  }
  for (const fragment of fragments) {
    const [path,id] = fragment.split('#');
    assert.ok(anchors.get(path)?.has(decodeURIComponent(id)),fragment);
  }
  assert.deepEqual(errors,[]);
  console.log(`Chrome ${browser.version()} · ${base.protocol} · 8 × 2 × 2 × 2 · ${checked.size} موارد محلية · البحث والتصفية والإيصال سليمة`);
} finally { await browser.close(); }
