// The three round icons in Zane's Gmail signature (assets/img/email/icon-*.png). PNG, because Gmail doesn't show SVG.
// Same drawings as ICON_IG, ICON_FB and ICON_LI in build.py. Run from the repo root: node tools/social/signature_icons.js
const { chromium } = require('playwright');
const fs = require('fs');
const src = fs.readFileSync('tools/site-builder/build.py', 'utf8');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 24, height: 24 }, deviceScaleFactor: 4 });
  for (const [key, name] of [['IG', 'instagram'], ['FB', 'facebook'], ['LI', 'linkedin']]) {
    const svg = src.match(new RegExp(`^ICON_${key} = '(.*)'$`, 'm'))[1];
    await p.setContent(`<style>body{margin:0;background:#fff}div{width:24px;height:24px;box-sizing:border-box;border-radius:50%;background:#1f2326;color:#fff;display:grid;place-items:center}svg{width:14px;height:14px}</style><div>${svg}</div>`);
    await p.screenshot({ path: `assets/img/email/icon-${name}.png` });
  }
  await b.close();
})();
