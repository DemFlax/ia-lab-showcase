#!/usr/bin/env node
// Renders the two hand-laid 1200x627 LinkedIn images from assets/src/*.html.
// The third one (metrics) is drawn by scripts/metricas.py from the data.
//
//   node scripts/render_linkedin.js
//
// Needs Playwright with a Chromium build (npm i playwright && npx playwright install chromium).
const path = require('path');
const { chromium } = require('playwright');

const root = path.resolve(__dirname, '..');
const pages = [
  ['linkedin-architecture.html', 'architecture-1200x627.png'],
  ['linkedin-flow.html', 'flow-1200x627.png'],
];

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1200, height: 627 }, deviceScaleFactor: 1 });
  for (const [source, target] of pages) {
    await page.goto('file://' + path.join(root, 'assets', 'src', source));
    await page.evaluate(() => document.fonts.ready);
    const overflow = await page.evaluate(() =>
      [...document.querySelectorAll('.box, .col, .loop, h1')].filter(
        (e) => e.scrollWidth > e.clientWidth + 1 || e.scrollHeight > e.clientHeight + 1
          || e.getBoundingClientRect().bottom > 627).length);
    if (overflow) console.warn(`${source}: ${overflow} element(s) overflow`);
    await page.screenshot({ path: path.join(root, 'assets', 'linkedin', target) });
    console.log('wrote assets/linkedin/' + target);
  }
  await browser.close();
})();
