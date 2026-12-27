const { chromium } = require('playwright-core');
const path = require('path');
const fs = require('fs');
(async () => {
  const outDir = path.join(process.argv[2] || '.', 'qa', 'review-ui');
  fs.mkdirSync(outDir, { recursive: true });
  const browser = await chromium.launch({ headless: true, executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', args: ['--hide-scrollbars'] });
  const page = await browser.newPage({ viewport: { width: 1440, height: 1000 }, deviceScaleFactor: 1 });
  const errors = [];
  page.on('pageerror', e => errors.push('PAGEERROR: ' + e.message));
  page.on('console', m => { if (m.type() === 'error') errors.push('CONSOLE: ' + m.text()); });
  for (const v of ['overview','scene','music','preview','gates','research']) {
    await page.goto('http://127.0.0.1:5180/#' + v, { waitUntil: 'networkidle' });
    await page.waitForTimeout(1000);
    await page.screenshot({ path: path.join(outDir, v + '.jpg'), type: 'jpeg', quality: 88, fullPage: true });
    console.log(v, JSON.stringify(await page.evaluate(() => ({ h: document.documentElement.scrollHeight, w: document.documentElement.scrollWidth, cards: document.querySelectorAll('.card').length }))));
  }
  const m = await browser.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 1 });
  m.on('pageerror', e => errors.push('MOBILE PAGEERROR: ' + e.message));
  await m.goto('http://127.0.0.1:5180/#overview', { waitUntil: 'networkidle' });
  await m.waitForTimeout(1000);
  await m.screenshot({ path: path.join(outDir, 'mobile-overview.jpg'), type: 'jpeg', quality: 88, fullPage: true });
  console.log('mobile-overview', JSON.stringify(await m.evaluate(() => ({ w: document.documentElement.scrollWidth, h: document.documentElement.scrollHeight }))));
  await m.goto('http://127.0.0.1:5180/#scene', { waitUntil: 'networkidle' });
  await m.waitForTimeout(1000);
  await m.screenshot({ path: path.join(outDir, 'mobile-scene.jpg'), type: 'jpeg', quality: 88, fullPage: true });
  console.log('mobile-scene', JSON.stringify(await m.evaluate(() => ({ w: document.documentElement.scrollWidth, h: document.documentElement.scrollHeight }))));
  console.log('ERRORS:', errors.length ? errors.join('\n') : 'none');
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
