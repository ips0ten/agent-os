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
  page.on('requestfailed', request => errors.push(request.url()));
  page.on('response', response => { if (response.status() >= 400) errors.push(`${response.status()} ${response.url()}`); });
  for (const width of [390,1280]) {
    await page.setViewportSize({width,height:860});
    for (const file of ['index','01','02','03','04','05','06','07']) {
      await page.goto(new URL(`${file}.html`, base).href);
      anchors.set(new URL(page.url()).pathname, new Set(await page.locator('[id]').evaluateAll(nodes=>nodes.map(n=>n.id))));
      assert.equal(await page.locator('aside nav:first-child a').count(),8);
      for (const lang of ['ar','en']) {
        if (await page.getAttribute('html','lang') !== lang) await page.click('#language');
        assert.equal(await page.getAttribute('html','dir'),lang === 'ar' ? 'rtl' : 'ltr');
        for (const theme of ['light','dark']) {
          if (await page.getAttribute('html','data-theme') !== theme) await page.click('#theme');
          assert.equal(await page.getAttribute('html','data-theme'),theme);
          assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),`${file}/${width}/${lang}/${theme}`);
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
          await page.keyboard.press('/');
          if (file==='index') assert.equal(await page.evaluate(()=>document.activeElement.id),'filter');
          else await page.keyboard.press('Escape');
          await page.fill('#filter','blender-production');
          assert.equal(await page.textContent('#count'),'1 / 51');
          await page.selectOption('#domain','ai');
          assert.equal(await page.textContent('#count'),'0 / 51');
          await page.fill('#filter','');
          assert.equal(await page.textContent('#count'),'1 / 51');
          await page.click('#clear');
          assert.equal(await page.locator('.catalog section:visible').count(),51);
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
        assert.equal(await page.locator('.layers a').count(),5);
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
