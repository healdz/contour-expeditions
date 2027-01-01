// Tests Code.gs with made-up carts and orders. No Stripe, Printful, Google or email access needed.
// Run: node tools/merch-orders/test.js
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
const SHOP = fs.readFileSync(path.join(__dirname, '../site-builder/shop/shop.json'), 'utf8');
let store, mails, customer, ships, sent, sessions, pfOrders, pfReply, mailDown, tabs, n = 0;
const reply = (code, body) => ({ getResponseCode: () => code, getContentText: () => typeof body === 'string' ? body : JSON.stringify(body) });
const env = {
  console: { log() {}, error() {} }, Date, JSON,
  PropertiesService: { getScriptProperties: () => ({ getProperty: k => store[k] ?? null, setProperty: (k, v) => { store[k] = v; }, deleteProperty: k => { delete store[k]; }, getProperties: () => ({ ...store }) }) },
  LockService: { getScriptLock: () => ({ tryLock: () => true, releaseLock() {} }) },
  ScriptApp: { getProjectTriggers: () => [], newTrigger: () => ({ timeBased: () => ({ everyMinutes: () => ({ create() {} }) }) }) },
  ContentService: { MimeType: { JSON: 'json' }, createTextOutput: t => ({ setMimeType: () => JSON.parse(t) }) },
  SpreadsheetApp: { openById: () => ({ getSpreadsheetTimeZone: () => 'America/Denver', getSheetByName: t => ({ getDataRange: () => ({ getValues: () => tabs[t] }), getRange: (r, c) => ({ setValue: v => { tabs[t][r - 1][c - 1] = v; } }) }) }) },
  Utilities: { formatDate: d => d.toISOString().slice(0, 10), Charset: { UTF_8: 'utf8' }, base64Encode: s => Buffer.from(s).toString('base64'), base64EncodeWebSafe: s => Buffer.from(s).toString('base64url') },
  Gmail: { Users: { Messages: { send: m => { if (mailDown) throw new Error('mail down'); const all = Buffer.from(m.raw, 'base64url').toString(), [h, b] = all.split('\r\n\r\n');
    if (/multipart/.test(h)) { const body = t => Buffer.from(all.split('Content-Type: ' + t)[1].split('\r\n\r\n')[1].split('\r\n--')[0], 'base64').toString(); return customer.push({ subject: Buffer.from(/Subject: =\?UTF-8\?B\?(.*?)\?=/.exec(h)[1], 'base64').toString(), text: body('text/plain'), html: body('text/html'), to: /To: (.*)/.exec(h)[1].trim() }); }
    mails.push({ subject: Buffer.from(/Subject: =\?UTF-8\?B\?(.*?)\?=/.exec(h)[1], 'base64').toString(), text: Buffer.from(b, 'base64').toString(), to: /To: (.*)/.exec(h)[1].trim() }); } } } },
  UrlFetchApp: { fetch: (url, o = {}) => {
    if (url === env.SHOP_LIST) return reply(200, SHOP);
    if (url.startsWith('https://api.stripe.com/')) {
      if (o.method === 'post') { for (const k in o.payload) assert.equal(typeof o.payload[k], 'string', k + ' must be text: Google sends the number 1 as 1.0, which Stripe refuses'); sent.push(o.payload); return reply(200, { url: 'https://checkout.stripe.com/c/pay/x' }); }
      const one = /sessions\/(.+)$/.exec(url); if (one) return reply(200, sessions.find(s => s.id === one[1]));
      return reply(200, { data: sessions, has_more: false });
    }
    if (url.includes('api.printful.com/orders/@')) { const x = pfOrders.find(x => x.external_id === url.split('@')[1]); return x ? reply(200, { result: { status: 'inprocess', items: x.items.map((i, n) => ({ id: n + 1, ...i })), shipments: ships } }) : reply(404, {}); }
    if (url.includes('api.printful.com/orders')) { if (pfReply) return pfReply; pfOrders.push({ ...JSON.parse(o.payload), confirm: url.includes('confirm=true') }); return reply(200, {}); }
    throw new Error('unexpected address ' + url);
  } },
};
vm.createContext(env); for (const f of ['Code.gs', 'Emails.gs']) vm.runInContext(fs.readFileSync(path.join(__dirname, f), 'utf8'), env);
// Made-up costs: the real ones are only in the private Sheet.
const KIND = p => p.sticker ? 'Sticker' : /^tee/.test(p.id) ? 'T-shirt' : /hoodie|crew|quarterzip/.test(p.id) ? 'Hoodie' : /fivepanel|trucker/.test(p.id) ? 'Hat' : /beanie/.test(p.id) ? 'Beanie' : /mug/.test(p.id) ? 'Mug' : p.id === 'bottle-wide' ? 'Straw bottle' : 'Bottle';
const makeTabs = () => ({
  Codes: [['Code'], ['ZANE-TEST', 'At cost', 'On', '', '', 'owner@example.com', '', ''], ['FRIENDS20', 0.2, 'On', 2, '', '', '', ''], ['HALF', '50%', 'On', '', '', '', '', 0], ['OFF10', 0.1, 'Off', '', '', '', '', ''], ['OLD10', 0.1, 'On', '', '2020-01-01', '', '', ''], ['ALL', 100, 'On', '', '', '', '', ''], ['BAD', 'lots', 'On', '', '', '', '', ''], ['MINUS', -0.5, 'On', '', '', '', '', '']],
  Costs: [['Item ID'], ...JSON.parse(SHOP).products.filter(p => !p.later).flatMap(p => (p.fits ? ['men', 'women'] : ['']).flatMap(f => (p.sizes ? p.sizes[f] || p.sizes : ['']).map(z => [p.id, f, z, p.name, Math.round(p.price * 55 + (z === '4XL' ? 600 : 0)) / 100, KIND(p)])))],
  Shipping: [['Kind'], ['Hoodie', 'Clothing', 9, 2.5], ['T-shirt', 'Clothing', 5, 2], ['Beanie', 'Clothing', 4.5, 2], ['Sticker', 'Clothing', 4.4, 0.05], ['Hat', 'Hats', 4.5, 2], ['Mug', 'Mugs', 4.5, 2], ['Bottle', 'Bottles', 11, 4.5], ['Straw bottle', 'Straw bottles', 10, 1]],
  Settings: [['Setting'], ['Sales tax Printful charges us', 0.12], ['Card fee, share', 0.029], ['Card fee, fixed', 0.3], ['Printful fee per order', 0.4]],
});
const withCode = (items, code, more) => env.doPost({ postData: { contents: JSON.stringify({ items, code, ...more }) } });
/** What the customer pays for the last payment page, in cents. */
const total = () => { const f = sent.at(-1); let t = +f['shipping_options[0][shipping_rate_data][fixed_amount][amount]']; for (const k in f) { const q = /^line_items\[(\d+)\]\[quantity\]$/.exec(k); if (q) t += f[k] * f[`line_items[${q[1]}][price_data][unit_amount]`]; } return t; };
/** What an order costs us, worked out here separately from the script. */
const costs = items => { let make = 0, ship = 0.4, clothes = [], hats = [], alone = 0; const add = (l, first, extra) => l.length && (ship += Math.max(...l.map(x => first(x) - extra(x))) + l.reduce((n, x) => n + extra(x) * x.qty, 0));
  const s = JSON.parse(SHOP), rows = tabs.Costs, rate = Object.fromEntries(tabs.Shipping.slice(1).map(r => [r[0], r])), groups = {};
  for (const i of items) { const p = s.products.find(p => p.id === i.id), c = rows.find(r => r[0] === p.id && r[1] === (p.fits ? i.fit : '') && r[2] === (p.sizes ? i.size : '')); make += c[4] * i.qty; (groups[c[5]] ??= []).push({ ...i, k: c[5] }); }
  const F = x => rate[x.k][2], E = x => rate[x.k][3], G = (...k) => k.flatMap(k => groups[k] || []), st = G('Sticker'), wear = G('Hoodie', 'T-shirt', 'Beanie');
  add(wear, F, E); add(G('Hat'), F, E); add(G('Mug'), F, E); add(G('Bottle'), F, E); add(G('Straw bottle'), F, E); if (wear.length || G('Hat').length) st.forEach(x => ship += 0.05 * x.qty); else add(st, F, E);
  return ((make + ship) * 1.12); };
const reset = (o = {}) => { tabs = makeTabs(); store = { OPEN: 'yes', STRIPE_KEY: 'rk_live_x', PRINTFUL_KEY: 'pf', START: '1', ...o }; mails = []; customer = []; ships = []; sent = []; sessions = []; pfOrders = []; pfReply = null; mailDown = false; };
const post = items => env.doPost({ postData: { contents: JSON.stringify({ items }) } });
const hoodie = { id: 'hoodie-hex', trip: 'vajolet', fit: 'women', size: 'M', color: 'Black', qty: 2 }, hat = { id: 'fivepanel', color: 'Khaki', qty: 1 }, sticker = { id: 'sticker', trip: 'triglav', qty: 3 };
/** What Stripe hands back once the cart that was just sent is paid. */
const paid = (o = {}) => {
  const f = sent.at(-1), metadata = {}; let sub = 0;
  for (const k in f) { const m = /^metadata\[(.*)\]$/.exec(k); if (m) metadata[m[1]] = f[k]; const q = /^line_items\[(\d+)\]\[quantity\]$/.exec(k); if (q) sub += f[k] * f[`line_items[${q[1]}][price_data][unit_amount]`]; }
  return { id: 'cs_' + ++n, created: 1798700000, shipping_cost: { amount_total: 900 }, payment_intent: 'pi_3Abc' + n, currency: 'usd', payment_status: 'paid', amount_subtotal: sub, amount_total: sub + 900, metadata,
    customer_details: { name: 'Alex Morgan', email: 'guest@example.com' }, collected_information: { shipping_details: { name: 'Alex Morgan', address: { line1: '1 Main St', line2: null, city: 'Denver', state: 'CO', postal_code: '80202', country: 'US' } } }, ...o };
};
const tests = {
  'cart becomes a payment page with our prices'() {
    assert.deepEqual(post([{ ...hoodie, price: 1 }, hat]), { url: 'https://checkout.stripe.com/c/pay/x' });
    const f = sent[0]; assert.equal(f['line_items[0][price_data][unit_amount]'], '7800'); assert.equal(f['line_items[0][quantity]'], '2'); assert.equal(f['line_items[1][price_data][unit_amount]'], '3600');
    assert.equal(f['shipping_options[0][shipping_rate_data][fixed_amount][amount]'], '0'); assert.equal(f['metadata[kind]'], 'merch');
  },
  'only stickers: cheaper shipping'() { post([sticker]); assert.equal(sent[0]['shipping_options[0][shipping_rate_data][fixed_amount][amount]'], '500'); },
  'free shipping from $100, on the items alone'() {
    const ship = c => { post(c); const f = sent.at(-1); return f['shipping_options[0][shipping_rate_data][fixed_amount][amount]'] + ' ' + f['shipping_options[0][shipping_rate_data][display_name]']; };
    const mug = { id: 'mug-logo', qty: 5 };
    assert.equal(ship([{ ...mug, qty: 4 }]), '900 Standard shipping'); assert.equal(ship([{ ...sticker, qty: 19 }]), '500 Standard shipping');
    assert.equal(ship([{ ...mug, qty: 4 }, { ...sticker, qty: 3 }]), '900 Standard shipping'); // $95 of items
    assert.equal(ship([mug]), '0 Free shipping'); assert.equal(ship([{ ...sticker, qty: 20 }]), '0 Free shipping'); assert.equal(ship([hoodie]), '0 Free shipping');
  },
  'steel bottles don\'t count toward free shipping'() {
    const ship = c => { post(c); return sent.at(-1)['shipping_options[0][shipping_rate_data][fixed_amount][amount]']; }, b = { id: 'bottle-logo', qty: 4 }, t = { id: 'bottle', trip: 'vajolet', qty: 4 }, mug = { id: 'mug-logo', qty: 5 };
    assert.equal(ship([b]), '900'); assert.equal(ship([t, b]), '900'); assert.equal(ship([b, { ...mug, qty: 4 }]), '900'); assert.equal(ship([b, mug]), '0'); assert.equal(ship([{ id: 'bottle-wide', qty: 4 }]), '0');
  },
  'order number: on the thank-you page, in Stripe and in the email'() {
    post([hat]); const f = sent[0], num = f['metadata[order]']; assert.match(num, /^CE-[2-9A-Z]{6}$/);
    assert.equal(f.success_url, 'https://contour-expeditions.com/trip-catalog?order=' + num); assert.equal(f.cancel_url, env.SHOP_PAGE); assert.ok(f['payment_intent_data[description]'].endsWith(num));
    sessions = [paid()]; env.checkOrders(); assert.ok(mails[0].subject.includes(num)); assert.ok(mails[0].text.includes('Order number: ' + num)); assert.equal(pfOrders[0].external_id, sessions[0].payment_intent);
    post([hat]); assert.notEqual(sent[1]['metadata[order]'], num);
  },
  'colors: the email says what Printful calls them'() {
    post([{ ...hoodie, fit: 'men', color: 'Dark Green', size: '3XL' }, { id: 'tee-logo', size: 'M', color: 'Grey', qty: 1 }, hat]); sessions = [paid()]; env.checkOrders();
    assert.match(mails[0].text, /Dark Green.*Color at Printful: Forest Green/); assert.match(mails[0].text, /Grey.*Color at Printful: Pepper/); assert.equal(mails[0].text.match(/Color at Printful/g).length, 2);
  },
  'bad carts never reach Stripe'() {
    for (const c of [[], [{ id: 'nope', qty: 1 }], [{ ...hoodie, trip: 'everest' }], [{ ...hoodie, size: '' }], [{ ...hoodie, size: '3XL' }], [{ ...hoodie, fit: 'x' }], [{ ...hoodie, color: 'Navy' }], [{ ...hoodie, color: '' }], [{ ...hoodie, fit: 'men', color: 'Dark Green', size: '4XL' }], [{ ...hat, color: 'Pink' }], [{ ...hat, qty: 0 }], [{ ...hat, qty: -1 }], [{ ...hat, qty: 1.5 }], [{ ...hat, qty: '2' }], [{ ...hat, qty: 21 }], [hat, hat], [{ id: 'giftcard', qty: 1 }], Array(21).fill(hat)])
      assert.ok(post(c).error, JSON.stringify(c));
    assert.deepEqual(env.doPost({ postData: { contents: 'junk' } }), { error: '' }); assert.equal(sent.length, 0);
  },
  'every item in the shop can be ordered, within Stripe\'s and Printful\'s limits'() {
    const s = JSON.parse(SHOP); let count = 0;
    for (const p of s.products.filter(p => !p.later)) for (const trip of p.map ? s.trips.map(t => t.id) : ['']) for (const fit of p.fits ? ['men', 'women'] : ['']) for (const color of (p.colors || {})[fit] || p.colors || ['']) {
      assert.ok(post([{ id: p.id, trip, fit, size: p.sizes ? '2XL' : '', color, qty: 20 }]).url, p.id); count++;
      if (p.fabric) assert.ok(JSON.parse(sent.at(-1)['metadata[item_1]'])[4], p.id + ' ' + color); if (color) assert.ok(s.swatches[color], color);
      assert.ok(sent.at(-1)['metadata[item_1]'].length <= 500);
    }
    assert.ok(count > 100);
  },
  'paid order: one draft, one email, never twice'() {
    post([hoodie, hat]); sessions = [paid()]; env.checkOrders(); env.checkOrders();
    assert.equal(pfOrders.length, 1); assert.equal(pfOrders[0].confirm, false); assert.equal(mails.length, 1);
    assert.deepEqual(pfOrders[0].items, [{ external_variant_id: 'hoodie-hex.vajolet.women.M.black', quantity: 2, retail_price: '78.00' }, { external_variant_id: 'fivepanel.khaki', quantity: 1, retail_price: '36.00' }]);
    assert.equal(pfOrders[0].recipient.zip, '80202'); assert.match(mails[0].text, /press Confirm/); assert.match(mails[0].text, /2 x Trip Map Hoodie \(Vajolet Towers, Women's, M, Black\)/); assert.equal(mails[0].to, env.OWNER);
  },
  'unpaid orders and trip bookings are left alone'() { post([hat]); sessions = [paid({ payment_status: 'unpaid' }), paid({ metadata: { kind: 'deposit' } })]; env.checkOrders(); assert.equal(pfOrders.length + mails.length, 0); },
  'test key: draft only, even with AUTO_CONFIRM'() { store.STRIPE_KEY = 'rk_test_x'; store.AUTO_CONFIRM = 'yes'; post([hat]); sessions = [paid()]; env.checkOrders(); assert.equal(pfOrders[0].confirm, false); assert.match(mails[0].subject, /^\[TEST\]/); },
  'AUTO_CONFIRM on a live order'() { store.AUTO_CONFIRM = 'yes'; post([hat]); sessions = [paid()]; env.checkOrders(); assert.equal(pfOrders[0].confirm, true); },
  'no Printful key: the order comes by email'() { delete store.PRINTFUL_KEY; post([hat]); sessions = [paid()]; env.checkOrders(); assert.equal(pfOrders.length, 0); assert.match(mails[0].text, /by hand/); },
  'Printful refuses: Zane is told'() { pfReply = reply(400, { error: { message: 'Unknown item' } }); post([hat]); sessions = [paid()]; env.checkOrders(); assert.match(mails[0].text, /Unknown item/); },
  'Printful is down: tried again'() { pfReply = reply(503, 'x'); post([hat]); sessions = [paid()]; assert.throws(() => env.checkOrders()); assert.equal(mails.length, 0); pfReply = null; env.checkOrders(); assert.equal(pfOrders.length, 1); assert.equal(mails.length, 1); },
  'email is down: tried again without a second draft'() { mailDown = true; post([hat]); sessions = [paid()]; assert.throws(() => env.checkOrders()); mailDown = false; env.checkOrders(); assert.equal(pfOrders.length, 1); assert.equal(mails.length, 1); },
  'wrong amount or no address: not sent to Printful'() { post([hat]); sessions = [paid({ amount_subtotal: 100 }), paid({ collected_information: null })]; env.checkOrders(); assert.equal(pfOrders.length, 0); assert.equal(mails.length, 2); mails.forEach(m => assert.match(m.subject, /^Check this/)); },
  'one bad order doesn\'t stop the next'() { post([hat]); sessions = [paid({ metadata: { kind: 'merch', item_1: '{' } }), paid()]; assert.throws(() => env.checkOrders()); assert.equal(pfOrders.length, 1); },
  'a code: lower prices, shipping as before, shown in the email and counted once'() {
    assert.ok(withCode([hoodie, hat], ' friends20 ').url); const f = sent[0]; assert.equal(f['line_items[0][price_data][unit_amount]'], '6240'); assert.match(f['line_items[0][price_data][product_data][description]'], /Regular price \$78/);
    assert.equal(f['shipping_options[0][shipping_rate_data][fixed_amount][amount]'], '0'); assert.equal(f.customer_email, undefined); assert.equal(f.allow_promotion_codes, undefined);
    sessions = [paid()]; env.checkOrders(); env.checkOrders(); assert.equal(pfOrders.length, 1); assert.match(mails[0].text, /Discount code: FRIENDS20 \(20%\)/); assert.equal(tabs.Codes[2][7], 1);
    withCode([hat], 'FRIENDS20'); sessions.push(paid()); env.checkOrders(); assert.equal(tabs.Codes[2][7], 2); assert.match(withCode([hat], 'FRIENDS20').error, /already been used/);
  },
  'free shipping is decided on the full prices'() { const mugs = [{ id: 'mug-logo', qty: 5 }]; assert.equal(withCode(mugs, 'FRIENDS20', { check: true }).price.shipping, 0); assert.equal(withCode([{ id: 'mug-logo', qty: 4 }], 'FRIENDS20', { check: true }).price.shipping, 9); },
  'codes that are off, expired, wrong or badly written do nothing'() {
    for (const c of ['OFF10', 'OLD10', 'BAD', 'MINUS', 'TRIP10', 'CODE', '<b>']) assert.ok(withCode([hat], c).error, c); assert.equal(sent.length, 0);
  },
  'checking a code opens no payment page'() { const a = withCode([hoodie], 'FRIENDS20', { check: true }).price; assert.deepEqual(a, { code: 'FRIENDS20', off: '20%', capped: false, items: 124.8, shipping: 0, total: 124.8 }); assert.equal(sent.length, 0); },
  'Zane\'s code: exactly our cost, locked to one email'() {
    const cart = [hoodie, hat, { id: 'bottle-logo', qty: 1 }, sticker]; assert.ok(withCode(cart, 'zane-test').url); const c = costs(cart), t = total() / 100; assert.equal(sent[0].customer_email, 'owner@example.com');
    const left = t - t * 0.029 - 0.3 - c; assert.ok(left >= 0 && left < 0.02, 'left over: ' + left); sessions = [paid()]; env.checkOrders(); assert.match(mails[0].text, /ZANE-TEST \(at cost\)/); assert.equal(pfOrders.length, 1);
  },
  'no code ever goes below cost, on 3,000 random carts'() {
    const s = JSON.parse(SHOP), ps = s.products.filter(p => !p.later); let seed = 7, capped = 0, free = 0; const pick = a => a[(seed = seed * 48271 % 2147483647) % a.length];
    for (let i = 0; i < 3000; i++) {
      const cart = [], ids = new Set();
      for (let k = pick([1, 1, 2, 3, 5]); k--;) { const p = pick(ps); if (ids.has(p.id)) continue; ids.add(p.id); const fit = p.fits ? pick(['men', 'women']) : '', color = p.colors ? pick(p.colors[fit] || p.colors) : '', few = p.colorSizes && (p.colorSizes[fit] || p.colorSizes)[color];
        cart.push({ id: p.id, trip: p.map ? pick(s.trips).id : '', fit, color, size: p.sizes ? pick(few || p.sizes[fit] || p.sizes) : '', qty: pick([1, 1, 2, 4, 9]) }); }
      const code = pick(['HALF', 'ALL', 'ZANE-TEST']); const before = sent.length, r = withCode(cart, code); assert.ok(r.url || /close to what it costs/.test(r.error), JSON.stringify(r)); if (sent.length === before) continue;
      const t = total() / 100, c = costs(cart), list = cart.reduce((n, l) => n + ps.find(p => p.id === l.id).price * l.qty, 0); if (/limited/.test(sent.at(-1)['metadata[discount]'])) capped++; if (list >= 100) free++;
      const regular = list + (list >= 100 ? 0 : cart.every(l => ps.find(p => p.id === l.id).sticker) ? 5 : 9); assert.ok(t <= regular + 0.001);
      assert.ok(t - t * 0.029 - 0.3 - c >= -0.0001 || Math.abs(t - regular) < 0.001, JSON.stringify([cart, code, t, c]));
    }
    assert.ok(capped > 500 && free > 500);
  },
  'an item without a cost can\'t be discounted'() { tabs.Costs = tabs.Costs.filter(r => r[0] !== 'fivepanel'); assert.deepEqual(withCode([hat], 'HALF'), { error: '' }); assert.ok(post([hat]).url); },
  'live but not open yet: only with a code'() { delete store.OPEN; assert.match(post([hat]).error, /can't order online yet/); assert.ok(withCode([hat], 'ZANE-TEST').url); store.STRIPE_KEY = 'rk_test_x'; assert.ok(post([hat]).url); },
  'Sheet is down after a paid order: tried again, nothing lost'() { withCode([hat], 'HALF'); sessions = [paid()]; const keep = tabs; tabs = {}; assert.throws(() => env.checkOrders()); assert.equal(mails.length, 0); tabs = keep; env.checkOrders(); assert.equal(mails.length, 1); assert.equal(pfOrders.length, 1); assert.equal(tabs.Codes[3][7], 1); },
  'customer: one confirmation, with items, total and the order page'() {
    post([hoodie, hat]); sessions = [paid()]; env.checkOrders(); env.checkOrders(); const c = customer[0], num = sent[0]['metadata[order]'];
    assert.equal(customer.length, 1); assert.equal(c.to, 'guest@example.com'); assert.equal(c.subject, 'Your Contour order ' + num); assert.ok(c.html.includes('/order#' + num)); assert.match(c.text, /Shipping: \$9\nTotal paid: \$201/); assert.ok(!/279|tel:/.test(c.html + c.text)); assert.ok(c.html.includes('/contact"'));
    for (const m of c.html.matchAll(/https:\/\/contour-expeditions\.com(\/assets\/[^"]+)/g)) assert.ok(fs.existsSync(path.join(__dirname, '../..', m[1])), m[1]);
  },
  'every item in every color has a picture for the email'() {
    const shop = JSON.parse(SHOP); let seen = 0;
    for (const p of shop.products.filter(p => !p.later)) for (const t of p.map ? shop.trips : [{}]) for (const fit of p.fits ? ['men', 'women'] : ['']) for (const color of p.colors ? p.colors[fit] || p.colors : ['']) {
      const few = p.colorSizes && (p.colorSizes[fit] || p.colorSizes)[color], size = p.sizes ? (few || p.sizes[fit] || p.sizes)[0] : '', cart = env.readCart({ items: [{ id: p.id, trip: t.id, fit, color, size, qty: 1 }] }, shop); assert.ok(cart.lines, p.id);
      const l = cart.lines[0], [r] = env.itemRows([{ sku: l.sku, qty: 1, price: l.price, text: l.name + (l.note ? ' (' + l.note + ')' : '') }], shop); assert.ok(fs.existsSync(path.join(__dirname, '../..', new URL(r.img).pathname)), r.img); assert.equal(r.name, p.name); seen++;
    }
    assert.ok(seen > 200);
  },
  'customer: with a test key everything goes to Zane'() { store.STRIPE_KEY = 'rk_test_x'; post([hat]); sessions = [paid()]; env.checkOrders(); assert.equal(customer[0].to, 'zane@contour-expeditions.com'); assert.match(customer[0].subject, /^\[TEST\]/); },
  'customer: nothing when the order has a problem'() { post([hat]); sessions = [paid({ amount_subtotal: 100 })]; env.checkOrders(); assert.equal(customer.length, 0); assert.match(mails[0].text, /hasn't had a confirmation/); },
  'customer: email down, tried again, Zane told once'() { post([hat]); sessions = [paid()]; const real = env.toCustomer; env.toCustomer = () => { throw new Error('down'); }; assert.throws(() => env.checkOrders()); env.toCustomer = real; env.checkOrders(); env.checkOrders(); assert.equal(customer.length, 1); assert.equal(mails.length, 1); },
  'tracking: one email per package, never twice'() {
    post([hoodie, hat]); sessions = [paid()]; env.checkOrders(); const num = sent[0]['metadata[order]'], hour = () => { delete store.SHIP_CHECK; env.checkOrders(); }, track = () => env.doPost({ postData: { contents: JSON.stringify({ track: num }) } }).order;
    hour(); assert.equal(customer.length, 1); assert.equal(track().state, 'making');
    ships = [{ id: 7, carrier: 'USPS', tracking_number: 111, tracking_url: 'https://t.example/111', created: 1, items: [{ item_id: 2, quantity: 1 }] }, { id: 8, carrier: 'UPS', tracking_number: '', tracking_url: '', created: 2, items: [{ item_id: 1, quantity: 2 }] }];
    env.checkOrders(); assert.equal(customer.length, 1, 'asked Printful too soon'); hour(); hour(); assert.equal(customer.length, 2); assert.match(customer[1].text, /Part of your order[^]*t\.example\/111[^]*Five-Panel/i); assert.ok(!customer[1].text.includes('Hoodie')); assert.equal(track().state, 'part');
    ships[1].tracking_url = 'https://t.example/222'; hour(); hour(); assert.equal(customer.length, 3); assert.match(customer[2].text, /The rest of your order/); const t = track(); assert.equal(t.state, 'shipped'); assert.equal(t.parcels.length, 2);
    assert.ok(!/Alex|Main St|guest@|\$/.test(JSON.stringify(t)), 'the order page must not show who ordered');
    ships.push({ id: 9, carrier: 'USPS', tracking_number: 3, tracking_url: 'https://t.example/333', created: 3, reshipment: true, items: [{ item_id: 2, quantity: 1 }] }); hour(); assert.match(customer[3].text, /a new package/); assert.equal(mails.length, 1);
  },
  'tracking: whole order in one package, and old orders are left alone'() {
    post([hat]); sessions = [paid()]; env.checkOrders(); ships = [{ id: 1, carrier: 'USPS', tracking_number: 1, tracking_url: 'https://t.example/1', items: [{ item_id: 1, quantity: 1 }] }]; const k = Object.keys(store).find(x => x.startsWith('o_')), v = JSON.parse(store[k]);
    store[k] = JSON.stringify({ ...v, t: 1 }); delete store.SHIP_CHECK; env.checkOrders(); assert.equal(customer.length, 1); store[k] = JSON.stringify(v); delete store.SHIP_CHECK; env.checkOrders(); assert.match(customer[1].text, /Your order CE-\w+ has shipped/);
  },
  'order page: unknown numbers, and no Printful yet'() {
    const track = t => env.doPost({ postData: { contents: JSON.stringify({ track: t }) } }); assert.deepEqual(track('CE-AAAAAA'), { error: 'unknown' }); assert.deepEqual(track('START'), { error: 'unknown' });
    delete store.PRINTFUL_KEY; post([hat]); sessions = [paid()]; env.checkOrders(); assert.equal(track(sent[0]['metadata[order]'].toLowerCase()).order.state, 'making');
  },
};
for (const [name, t] of Object.entries(tests)) { reset(); t(); console.log('ok  ' + name); }
