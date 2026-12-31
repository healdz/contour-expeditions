// Tests Code.gs with made-up carts and orders. No Stripe, Printful, Google or email access needed.
// Run: node tools/merch-orders/test.js
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
const SHOP = fs.readFileSync(path.join(__dirname, '../site-builder/shop/shop.json'), 'utf8');
let store, mails, sent, sessions, pfOrders, pfReply, mailDown, n = 0;
const reply = (code, body) => ({ getResponseCode: () => code, getContentText: () => typeof body === 'string' ? body : JSON.stringify(body) });
const env = {
  console: { log() {}, error() {} }, Date, JSON,
  PropertiesService: { getScriptProperties: () => ({ getProperty: k => store[k] ?? null, setProperty: (k, v) => { store[k] = v; }, deleteProperty: k => { delete store[k]; } }) },
  LockService: { getScriptLock: () => ({ tryLock: () => true, releaseLock() {} }) },
  ScriptApp: { getProjectTriggers: () => [], newTrigger: () => ({ timeBased: () => ({ everyMinutes: () => ({ create() {} }) }) }) },
  ContentService: { MimeType: { JSON: 'json' }, createTextOutput: t => ({ setMimeType: () => JSON.parse(t) }) },
  Utilities: { Charset: { UTF_8: 'utf8' }, base64Encode: s => Buffer.from(s).toString('base64'), base64EncodeWebSafe: s => Buffer.from(s).toString('base64url') },
  Gmail: { Users: { Messages: { send: m => { if (mailDown) throw new Error('mail down'); const [h, b] = Buffer.from(m.raw, 'base64url').toString().split('\r\n\r\n');
    mails.push({ subject: Buffer.from(/Subject: =\?UTF-8\?B\?(.*?)\?=/.exec(h)[1], 'base64').toString(), text: Buffer.from(b, 'base64').toString(), to: /To: (.*)/.exec(h)[1].trim() }); } } } },
  UrlFetchApp: { fetch: (url, o = {}) => {
    if (url === env.SHOP_LIST) return reply(200, SHOP);
    if (url.startsWith('https://api.stripe.com/')) {
      if (o.method === 'post') { for (const k in o.payload) assert.equal(typeof o.payload[k], 'string', k + ' must be text: Google sends the number 1 as 1.0, which Stripe refuses'); sent.push(o.payload); return reply(200, { url: 'https://checkout.stripe.com/c/pay/x' }); }
      return reply(200, { data: sessions, has_more: false });
    }
    if (url.includes('api.printful.com/orders/@')) return reply(pfOrders.some(x => x.external_id === url.split('@')[1]) ? 200 : 404, {});
    if (url.includes('api.printful.com/orders')) { if (pfReply) return pfReply; pfOrders.push({ ...JSON.parse(o.payload), confirm: url.includes('confirm=true') }); return reply(200, {}); }
    throw new Error('unexpected address ' + url);
  } },
};
vm.createContext(env); vm.runInContext(fs.readFileSync(path.join(__dirname, 'Code.gs'), 'utf8'), env);
const reset = (o = {}) => { store = { STRIPE_KEY: 'rk_live_x', PRINTFUL_KEY: 'pf', START: '1', ...o }; mails = []; sent = []; sessions = []; pfOrders = []; pfReply = null; mailDown = false; };
const post = items => env.doPost({ postData: { contents: JSON.stringify({ items }) } });
const hoodie = { id: 'hoodie-hex', trip: 'vajolet', fit: 'women', size: 'M', color: 'Black', qty: 2 }, hat = { id: 'fivepanel', color: 'Khaki', qty: 1 }, sticker = { id: 'sticker', trip: 'triglav', qty: 3 };
/** What Stripe hands back once the cart that was just sent is paid. */
const paid = (o = {}) => {
  const f = sent.at(-1), metadata = {}; let sub = 0;
  for (const k in f) { const m = /^metadata\[(.*)\]$/.exec(k); if (m) metadata[m[1]] = f[k]; const q = /^line_items\[(\d+)\]\[quantity\]$/.exec(k); if (q) sub += f[k] * f[`line_items[${q[1]}][price_data][unit_amount]`]; }
  return { id: 'cs_' + ++n, payment_intent: 'pi_3Abc' + n, currency: 'usd', payment_status: 'paid', amount_subtotal: sub, amount_total: sub + 900, metadata,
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
};
for (const [name, t] of Object.entries(tests)) { reset(); t(); console.log('ok  ' + name); }
