// Pictures for the company's social media accounts. Run from the repo root:
//   node tools/social/make_images.js            (needs Playwright)
const { chromium } = require('playwright');
const fs = require('fs');
const OUT = 'tools/social/images/';
const photo = f => 'data:image/jpeg;base64,' + fs.readFileSync(`assets/img/photos/${f}.jpg`).toString('base64');
const logo = 'data:image/svg+xml;base64,' + fs.readFileSync('assets/img/favicon.svg').toString('base64');
// name, width, height, photo, crop position
const CROPS = [
  ['facebook-cover', 1702, 630, 'swiss-via-alpina-ridges', '50% 22%'],
  ['linkedin-cover', 1512, 256, 'swiss-via-alpina-ridges', '50% 14%'],
  ['post-1-zane', 1080, 1350, 'about-zane', '50% 50%'],
  ['post-2-via-alpina', 1080, 1350, 'swiss-via-alpina-ridges', '72% 50%'],
  ['post-3-dolomites-hut', 1080, 1350, 'dolomites-hut-to-hut-cirque', '62% 50%'],
];
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage();
  const shot = async (name, w, h, html, type) => {
    await p.setViewportSize({ width: w, height: h });
    await p.setContent(`<body style="margin:0;background:#fff">${html}</body>`);
    await p.waitForFunction(() => [...document.images].every(i => i.complete && i.naturalWidth));
    await p.screenshot({ path: OUT + name + '.' + (type === 'jpeg' ? 'jpg' : 'png'), type, ...(type === 'jpeg' ? { quality: 90 } : {}) });
  };
  // The hexagon stays well inside the circle that every platform cuts.
  await shot('profile-picture', 1080, 1080, `<img src="${logo}" style="position:absolute;left:90px;top:90px;width:900px;height:900px">`, 'png');
  for (const [n, w, h, f, pos] of CROPS)
    await shot(n, w, h, `<img src="${photo(f)}" style="display:block;width:${w}px;height:${h}px;object-fit:cover;object-position:${pos}">`, 'jpeg');
  await b.close();
})();
