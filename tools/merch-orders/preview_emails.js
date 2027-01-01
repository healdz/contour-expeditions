// Draws the two customer emails with a made-up order, from this folder's own code and the pictures in this repo.
// Run: node tools/merch-orders/preview_emails.js OUT_DIR
const fs = require('fs'), path = require('path'), vm = require('vm'), { chromium } = require('playwright'), root = path.join(__dirname, '../..'), out = process.argv[2];
const env = {}; vm.createContext(env); for (const f of ['Code.gs', 'Emails.gs']) vm.runInContext(fs.readFileSync(path.join(__dirname, f), 'utf8'), env);
const shop = JSON.parse(fs.readFileSync(path.join(root, 'tools/site-builder/shop/shop.json'), 'utf8')), number = 'CE-7KQ4XM';
const cart = env.readCart({ items: [{ id: 'hoodie-hex', trip: 'via-alpina', fit: 'men', size: 'L', color: 'Navy', qty: 1 }, { id: 'mug-logo', qty: 1 }, { id: 'sticker', trip: 'vajolet', qty: 2 }] }, shop);
const o = { name: 'Alex Morgan', address: { line1: '123 Sample Street', city: 'Denver', state: 'CO', postal_code: '80202', country: 'US' }, items: cart.lines.map(l => ({ sku: l.sku, qty: l.qty, price: l.price, text: l.name + (l.note ? ` (${l.note})` : '') })) };
const total = cart.lines.reduce((n, l) => n + l.price * l.qty, 0) + cart.shipping;
const mails = { 'order-confirmation': env.orderEmail(number, o, { shipping: cart.shipping, total }, shop), 'on-its-way': env.shippedEmail(number, o, { carrier: 'USPS', tracking: '9400 0000 0000 0000 0000 00', url: 'https://example.com/track', kind: 'part', items: o.items.slice(0, 1).concat(o.items.slice(2)) }, shop) };
(async () => {
  fs.mkdirSync(out, { recursive: true }); const b = await chromium.launch();
  for (const [name, m] of Object.entries(mails)) {
    fs.writeFileSync(path.join(out, name + '.html'), m.html); console.log('\n=== ' + m.subject + '\n' + m.text);
    for (const [w, tag] of [[640, ''], [390, '-phone']]) {
      const p = await b.newPage({ viewport: { width: w, height: 800 }, deviceScaleFactor: 2 });
      await p.route('https://contour-expeditions.com/**', r => { const f = path.join(root, new URL(r.request().url()).pathname); if (!fs.existsSync(f)) console.log('MISSING', f); return fs.existsSync(f) ? r.fulfill({ path: f }) : r.abort(); });
      await p.setContent(m.html, { waitUntil: 'networkidle' }); await p.screenshot({ path: path.join(out, name + tag + '.png'), fullPage: true });
    }
  }
  await b.close();
})();
