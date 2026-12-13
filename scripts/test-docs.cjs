// NODE_PATH: مجلد node_modules الذي يحتوي playwright. لا تحتاج الصفحات إلى خادم.
const { chromium } = require('playwright');
const assert = require('node:assert/strict');
const { pathToFileURL } = require('node:url');
const path = require('node:path');

(async () => {
  const browser = await chromium.launch({executablePath: process.env.CHROME || '/usr/bin/google-chrome'});
  try {
    const page = await browser.newPage();
    const errors = [];
    page.on('pageerror', e => errors.push(e.message));
    await page.route(/^https?:/, route => route.abort());
    for (const lang of ['en','ar','fr','es','pt','zh']) {
      const file = lang === 'en' ? 'index' : lang;
      for (const width of [390,768,850,851,1024,1440]) {
        await page.setViewportSize({width,height:850});
        await page.goto(pathToFileURL(path.resolve(__dirname, `../docs/${file}.html`)).href);
        assert.equal(await page.locator('html').getAttribute('lang'), lang);
        assert.equal(await page.locator('main h2').count(),10);
        assert.equal(await page.evaluate(() => document.documentElement.scrollWidth),width,`${file} ${width}`);
        assert(await page.evaluate(() => document.querySelector('.brand img').src === document.querySelector('link[rel=icon]').href && document.querySelectorAll('main img').length === 3 && [...document.images].every(i=>i.naturalWidth>0)));
        assert.equal(await page.locator('.brand img').getAttribute('src'), 'assets/ten.jpg');
        if (width<=850) await page.click('aside summary');
        await page.click('nav a[href="#install"]');
        await page.waitForSelector('nav a[href="#install"][aria-current]',{state:'attached',timeout:1500});
        const y = (await page.locator('#install').boundingBox()).y;
        assert(y>=65 && y<155,`${file} ${width}: ${y}`);
        // انقر في موضع العنصر الثابت كي لا يمرّر Playwright الصفحة لوسطنته.
        for (const selector of ['header summary', `header a[lang="${lang==='ar'?'fr':'ar'}"]`]) {
          const box = await page.locator(selector).boundingBox();
          await page.mouse.click(box.x + box.width/2, box.y + box.height/2);
        }
        await page.waitForURL('**/*.html#install', {timeout:2500});
        assert(page.url().endsWith('.html#install'));
        await page.waitForSelector('button.copy');
      }
      console.log(`${lang}: 6 widths, images, navigation, language change OK`);
    }
    assert.deepEqual(errors,[]);
  } finally {await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
