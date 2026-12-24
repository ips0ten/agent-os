import { chromium } from '../Agent OS V2/production/node_modules/playwright-core/index.mjs';
import assert from 'node:assert/strict';

const base = new URL(process.argv[2] || '../docs/', import.meta.url);
const browser = await chromium.launch({executablePath: process.env.CHROME || '/usr/bin/google-chrome'});
let passed = 0, failed = 0;

async function state(page, lang, theme) {
  assert.equal(await page.locator('html').getAttribute('lang'), lang);
  assert.equal(await page.locator('html').getAttribute('dir'), lang === 'ar' ? 'rtl' : 'ltr');
  assert.equal(await page.locator('html').getAttribute('data-theme'), theme);
  assert.equal(await page.locator('#theme').getAttribute('aria-pressed'), String(theme === 'dark'));
}
async function check(name, fn, denyStorage=false) {
  const context = await browser.newContext();
  if (denyStorage) await context.addInitScript(() => {
    Object.defineProperty(window, 'localStorage', {
      get() { throw new DOMException('Storage blocked for regression test', 'SecurityError'); }
    });
  });
  const page = await context.newPage();
  try {
    await fn(page);
    passed++;
    console.log('PASS',name);
  } catch (err) {
    failed++;
    console.error('FAIL',name,err.message);
  } finally { await context.close(); }
}

try {
  for (const file of ['index','01','02','03','04','05','06','07']) {
    await check(file + ' explicit URL reload and sharing', async page => {
      await page.goto(new URL(file + '.html?lang=ar&theme=dark&extra=a%20b#main', base).href);
      await state(page,'ar','dark');
      await page.locator('#language').click();
      await page.locator('#theme').click();
      await state(page,'en','light');
      const url = new URL(page.url());
      assert.equal(url.searchParams.get('lang'),'en');
      assert.equal(url.searchParams.get('theme'),'light');
      assert.equal(url.searchParams.get('extra'),'a b');
      assert.equal(url.hash,'#main');
      await page.reload();
      await state(page,'en','light');
      await page.locator('header a.brand').click();
      await state(page,'en','light');
    });
  }
  await check('storage denied, no initial prefs, reload', async page => {
    await page.goto(new URL('01.html?extra=keep#main',base).href);
    await state(page,'ar','dark');
    await page.locator('#theme').click();
    await page.locator('#language').click();
    await state(page,'en','light');
    const url = new URL(page.url());
    assert.equal(url.searchParams.get('extra'),'keep');
    assert.equal(url.searchParams.get('lang'),'en');
    assert.equal(url.searchParams.get('theme'),'light');
    await page.reload();
    await state(page,'en','light');
  }, true);
  await check('theme preserves a localized anchor; language resets to main', async page => {
    await page.goto(new URL('01.html?lang=ar&theme=dark',base).href);
    const link = page.locator('aside .toc a[lang="ar"]').first();
    const hash = await link.getAttribute('href');
    assert.ok(hash?.startsWith('#ar-'));
    await link.click();
    assert.equal(decodeURIComponent(new URL(page.url()).hash),decodeURIComponent(hash));
    await page.locator('#theme').click();
    assert.equal(decodeURIComponent(new URL(page.url()).hash),decodeURIComponent(hash));
    await page.locator('#language').click();
    assert.equal(new URL(page.url()).hash,'#main');
    await page.reload();
    await state(page,'en','light');
  });
  console.log('Chromium', browser.version(), base.protocol, passed + '/' + (passed+failed), 'cases passed');
  if (failed) process.exitCode=1;
} finally { await browser.close(); }
