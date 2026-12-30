// Full-page pictures of each page now and in both drafts, down to the black closing bar. node shots.js LIVE_BASE DRAFT_BASE OUT
const { chromium } = require('playwright'); const [, , live, draft, out] = process.argv;
(async () => {
  const b = await chromium.launch(); const jobs = [];
  for (const [k, src] of [['unguided', 'unguided-trips'], ['guided', 'guided-trips'], ['customize', 'customize']])
    for (const [v, url] of [['now', live + src], ['d1', `${draft}d1-${k}.html`], ['d2', `${draft}d2-${k}.html`]]) for (const w of [1280, 390]) jobs.push([k, v, url, w]);
  const run = async () => { let j; while ((j = jobs.shift())) {
    const [k, v, url, w] = j, p = await b.newPage({ viewport: { width: w, height: 850 }, deviceScaleFactor: w === 390 ? 1.5 : 1 });
    await p.goto(url); await p.addStyleTag({ content: '.review-bar{display:none!important}.site-header{position:relative!important}' });
    await p.evaluate(() => document.querySelectorAll('img[loading]').forEach(i => i.loading = 'eager')); await p.waitForLoadState('networkidle').catch(() => {});
    await p.evaluate(() => scrollTo(0, 0)); await p.waitForTimeout(600);
    const h = await p.evaluate(() => { const e = document.querySelector('.cta-band').getBoundingClientRect(); return Math.round(e.bottom + scrollY); });
    await p.screenshot({ path: `${out}/${k}-${v}-${w}.jpg`, type: 'jpeg', quality: 72, fullPage: true, clip: { x: 0, y: 0, width: w, height: h } });
    console.log(k, v, w, h); await p.close(); } };
  await Promise.all([run(), run(), run(), run()]); await b.close();
})();
