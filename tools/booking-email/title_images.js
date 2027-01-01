// Draws the email titles in the logo's font (Oswald), because mail apps don't load it. Used by both guest emails and the shop's emails (tools/merch-orders/Emails.gs).
// Run: node tools/booking-email/title_images.js <Oswald SemiBold .ttf>   (npm package @expo-google-fonts/oswald)
// Prints the TITLES table (width and height as shown in the email) to paste into both Code.gs files.
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
const BIG = ['Let the Adventures Begin', 'Your Payment Is on Its Way', 'Your Trip Is Confirmed', 'Thank You for Your Order', 'Your Order Is on Its Way'];
const SMALL = ['Reservation Details', 'What Happens Next', 'What We Need From You', 'Your Trip Sheet', 'Your Trip in the Contour App', 'What You Ordered', 'In This Package'];
const out = path.join(__dirname, '../../assets/img/email');
(async () => {
  fs.mkdirSync(out, { recursive: true });
  const font = fs.readFileSync(process.argv[2]).toString('base64');
  const browser = await chromium.launch(), page = await browser.newPage({ deviceScaleFactor: 3 });
  // White background, like the logo image, so the titles stay readable in dark mode.
  await page.setContent(`<style>@font-face{font-family:O;src:url(data:font/ttf;base64,${font})}body{margin:0;background:#fff}
    div{font:600 24px/34px O;letter-spacing:.1em;text-transform:uppercase;color:#1f2326;background:#fff;width:max-content;margin-bottom:20px}.s{font-size:17px;line-height:26px}</style>` +
    BIG.map(t => `<div>${t}</div>`).join('') + SMALL.map(t => `<div class="s">${t}</div>`).join(''));
  await page.evaluate(() => document.fonts.ready);
  const table = [];
  for (const [i, el] of (await page.$$('div')).entries()) {
    const title = [...BIG, ...SMALL][i], file = 'title-' + title.toLowerCase().replace(/ /g, '-') + '.png';
    await el.evaluate(d => { d.style.width = Math.ceil(d.getBoundingClientRect().width) + 'px'; });
    const box = await el.boundingBox();
    await el.screenshot({ path: path.join(out, file) });
    table.push(`  '${title}': [${box.width}, ${box.height}]`);
  }
  console.log('var TITLES = {\n' + table.join(',\n') + '\n};');
  await browser.close();
})();
