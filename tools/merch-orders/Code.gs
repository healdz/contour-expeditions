/**
 * Contour Expeditions: merchandise orders.
 *
 * Runs in Zane's Contour Google account (script.google.com). Two jobs:
 *   1. The shop's payment button sends the cart here (doPost). Prices are looked up here, never taken from the visitor's browser,
 *      and the answer is the address of a Stripe payment page.
 *   2. Every 5 minutes (checkOrders) it looks for paid orders, puts each one into Printful as a DRAFT and emails Zane.
 *      Nothing is made or charged at Printful until Zane presses Confirm there.
 *
 * Keys live in Project Settings > Script Properties, never in this file, because this file is in a public repo:
 *   STRIPE_KEY    needs "Checkout Sessions: Write" and nothing else
 *   PRINTFUL_KEY  optional. Without it, Zane gets the whole order by email and enters it at Printful by hand
 *   AUTO_CONFIRM  optional. "yes" sends paid live orders straight to production, once the first ones have gone well
 * Setup steps: README.md in this folder.
 */

var OWNER = 'zane@contour-expeditions.com';
var SENDER = 'info@contour-expeditions.com';
var SHOP_PAGE = 'https://contour-expeditions.com/merchandise';
var THANKS_PAGE = 'https://contour-expeditions.com/trip-catalog'; // shows the thank-you message and the order number (owner, 2026-12-31)
// Items, prices and shipping: the same file the shop page is built from.
var SHOP_LIST = 'https://raw.githubusercontent.com/healdz/contour-expeditions/main/tools/site-builder/shop/shop.json';
var STRIPE_VERSION = '2026-09-30.endive'; // fixed, so a change at Stripe doesn't break the shop
var COUNTRIES = ['US'];
var MAX_LINES = 20, MAX_EACH = 20;
var LOOK_BACK_DAYS = 21;    // long enough for a slow bank payment to clear

/* ---------- Run these from the editor ---------- */

/** Run once to start checking for paid orders. */
function turnOn() {
  var props = PropertiesService.getScriptProperties(), key = props.getProperty('STRIPE_KEY');
  if (!key) throw new Error('Add STRIPE_KEY in Project Settings > Script Properties first.');
  paidOrders(key, nowSeconds() - 3600); // stops here with Stripe's message if the key doesn't work
  loadShop();
  if (!props.getProperty('START')) props.setProperty('START', String(nowSeconds()));
  turnOff();
  ScriptApp.newTrigger('checkOrders').timeBased().everyMinutes(5).create();
  console.log('Orders are on, with a ' + (isTestKey(key) ? 'TEST' : 'LIVE') + ' Stripe key. Printful: ' + (props.getProperty('PRINTFUL_KEY') ? 'connected.' : 'not connected, orders come by email only.'));
}

/** Run to stop checking for paid orders. */
function turnOff() {
  ScriptApp.getProjectTriggers().forEach(function (t) { if (t.getHandlerFunction() === 'checkOrders') ScriptApp.deleteTrigger(t); });
}

/* ---------- 1. From the cart to the payment page ---------- */

function doPost(e) {
  var out;
  try {
    var cart = readCart(JSON.parse(e.postData.contents), loadShop());
    out = cart.error ? { error: cart.error } : { url: startPayment(cart, PropertiesService.getScriptProperties().getProperty('STRIPE_KEY')) };
  } catch (err) {
    console.error(err); // the visitor sees the page's own "please try again" message
    out = { error: '' };
  }
  return ContentService.createTextOutput(JSON.stringify(out)).setMimeType(ContentService.MimeType.JSON);
}

/** Checks every line against the shop's own list. Returns {lines, shipping}, or {error} with a message for the visitor. */
function readCart(body, shop) {
  var items = body && body.items, stale = { error: 'Something in your cart is no longer for sale. Please take it out and add it again.' };
  if (!Array.isArray(items) || !items.length) return { error: 'Your cart is empty.' };
  if (items.length > MAX_LINES) return { error: 'That\'s a lot of different items. Please contact us and we\'ll take care of your order.' };
  var lines = [], seen = {};
  for (var i = 0; i < items.length; i++) {
    var it = items[i] || {}, p = find(shop.products, it.id), t = null;
    if (!p || p.later || p.amounts) return stale;
    if (p.map && !(t = find(shop.trips, it.trip))) return stale;
    if (p.fits && ['men', 'women'].indexOf(it.fit) < 0) return stale;
    if (p.colors && (p.colors[it.fit] || p.colors).indexOf(it.color) < 0) return stale;
    var few = p.colorSizes && (p.colorSizes[it.fit] || p.colorSizes)[it.color]; // some colors come in fewer sizes
    if (p.sizes && (few || p.sizes[it.fit] || p.sizes).indexOf(it.size) < 0) return { error: 'Please pick a size for the ' + p.name + '.' };
    if (typeof it.qty !== 'number' || it.qty % 1 || it.qty < 1) return stale;
    if (it.qty > MAX_EACH) return { error: 'For more than ' + MAX_EACH + ' of one item, please contact us.' };
    var parts = [t && t.id, p.fits && it.fit, p.sizes && it.size, p.colors && it.color.toLowerCase().replace(/ /g, '-')].filter(Boolean);
    var sku = [p.id].concat(parts).join('.');
    if (seen[sku]) return stale;
    seen[sku] = true;
    lines.push({
      sku: sku, qty: it.qty, price: p.price, sticker: !!p.sticker, fabric: p.fabric ? (p.fabric[it.fit] || p.fabric)[it.color] : '',
      name: p.name, note: [t && t.name, p.fits && (it.fit === 'men' ? 'Men\'s' : 'Women\'s'), p.sizes && it.size, p.colors && it.color].filter(Boolean).join(', ')
    });
  }
  var total = lines.reduce(function (n, l) { return n + l.price * l.qty; }, 0);
  return { lines: lines, shipping: total >= shop.shipping.freeFrom ? 0 : lines.every(function (l) { return l.sticker; }) ? shop.shipping.stickersOnly : shop.shipping.items };
}

/** Opens a Stripe payment page and returns its address. The order is kept in its metadata, one line per item. */
function startPayment(cart, key) {
  var number = orderNumber(), f = {
    mode: 'payment', success_url: THANKS_PAGE + '?order=' + number, cancel_url: SHOP_PAGE,
    'allowed_payment_method_types[0]': 'card', 'allowed_payment_method_types[1]': 'us_bank_account',
    'metadata[kind]': 'merch', 'metadata[order]': number, 'payment_intent_data[description]': 'Contour Expeditions order ' + number,
    'shipping_options[0][shipping_rate_data][type]': 'fixed_amount',
    'shipping_options[0][shipping_rate_data][display_name]': cart.shipping ? 'Standard shipping' : 'Free shipping',
    'shipping_options[0][shipping_rate_data][fixed_amount][amount]': Math.round(cart.shipping * 100),
    'shipping_options[0][shipping_rate_data][fixed_amount][currency]': 'usd'
  };
  COUNTRIES.forEach(function (c, i) { f['shipping_address_collection[allowed_countries][' + i + ']'] = c; });
  cart.lines.forEach(function (l, i) {
    var at = 'line_items[' + i + ']';
    f[at + '[quantity]'] = l.qty;
    f[at + '[price_data][currency]'] = 'usd';
    f[at + '[price_data][unit_amount]'] = Math.round(l.price * 100);
    f[at + '[price_data][product_data][name]'] = l.name;
    if (l.note) f[at + '[price_data][product_data][description]'] = l.note;
    f['metadata[item_' + (i + 1) + ']'] = JSON.stringify([l.sku, l.qty, l.price, l.name + (l.note ? ' (' + l.note + ')' : '')].concat(l.fabric || []));
  });
  // Google sends the number 1 as "1.0", which Stripe refuses, so everything goes as text.
  Object.keys(f).forEach(function (k) { f[k] = String(f[k]); });
  var s = stripe('https://api.stripe.com/v1/checkout/sessions', key, { method: 'post', payload: f });
  return s.url;
}

/** The number the customer sees, such as CE-7KQ4XM. No 0, O, 1, I or L, so it's easy to read out. */
function orderNumber() {
  for (var s = 'CE-', abc = '23456789ABCDEFGHJKMNPQRSTUVWXYZ'; s.length < 9;) s += abc.charAt(Math.floor(Math.random() * abc.length));
  return s;
}

/* ---------- 2. From a paid order to a Printful draft ---------- */

function checkOrders() {
  var lock = LockService.getScriptLock();
  if (!lock.tryLock(1000)) return; // the last check is still running
  try {
    var props = PropertiesService.getScriptProperties(), key = props.getProperty('STRIPE_KEY'), failed = null;
    paidOrders(key, Math.max(Number(props.getProperty('START')), nowSeconds() - LOOK_BACK_DAYS * 86400)).forEach(function (s) {
      try { handleOrder(s, props, isTestKey(key)); } catch (e) { failed = e; } // carry on with the other orders; Google emails Zane about the error
    });
    if (failed) throw failed;
  } finally {
    lock.releaseLock();
  }
}

/** One paid order: a Printful draft (when connected) and one email to Zane. Never done twice. */
function handleOrder(s, props, test) {
  var id = 'order_' + s.id;
  if (props.getProperty(id)) return;
  var o = readOrder(s), pf = props.getProperty('PRINTFUL_KEY'), next, title = 'New shop order';
  if (o.problem) {
    title = 'Check this shop order';
    next = o.problem + ' It has NOT been sent to Printful, so please sort it out by hand.';
  } else if (!pf) {
    next = 'Printful isn\'t connected yet, so please enter this order there by hand.';
  } else {
    var auto = !test && props.getProperty('AUTO_CONFIRM') === 'yes', r = sendToPrintful(o, pf, auto);
    if (r.problem) {
      title = 'Check this shop order';
      next = 'Printful didn\'t accept this order: ' + r.problem + '\nPlease enter it at Printful by hand.';
    } else if (test) {
      next = 'This is a TEST order. It\'s saved as a draft at Printful. Delete the draft there and don\'t confirm it.';
    } else {
      next = auto ? 'It has been sent to Printful and will be made and shipped.' : 'It\'s saved as a draft at Printful. Check it, then press Confirm there to have it made: https://www.printful.com/dashboard/default/orders';
    }
  }
  props.setProperty(id, 'done');
  try {
    send(OWNER, (test ? '[TEST] ' : '') + title + (s.metadata.order ? ' ' + s.metadata.order : '') + ': ' + (o.name || 'no name'), next + '\n\n' + describe(s, o));
  } catch (e) {
    props.deleteProperty(id); // tried again at the next check; the Printful draft isn't made twice, because its number is the same
    throw e;
  }
}

/** The order as Stripe has it: items, address, or a problem. */
function readOrder(s) {
  var m = s.metadata, items = [], total = 0, i, l;
  var ship = (s.collected_information || {}).shipping_details || s.shipping_details || {}, a = ship.address || {}, who = s.customer_details || {};
  for (i = 1; m['item_' + i]; i++) {
    l = JSON.parse(m['item_' + i]);
    items.push({ sku: l[0], qty: l[1], price: l[2], text: l[3], fabric: l[4] });
    total += Math.round(l[1] * l[2] * 100);
  }
  var o = { number: String(s.payment_intent || '').replace(/[^\w-]/g, ''), items: items, name: ship.name || who.name || '', email: who.email || '', phone: who.phone || '', address: a };
  if (!items.length) o.problem = 'The items are missing from this order.';
  else if (s.currency !== 'usd' || s.amount_subtotal !== total) o.problem = 'The amount paid doesn\'t match the items.';
  else if (!o.name || !a.line1 || !a.city || !a.postal_code || !a.country) o.problem = 'The shipping address isn\'t complete.';
  else if (!o.number || o.number.length > 32) o.problem = 'The payment number is missing.';
  return o;
}

/** Saves the order at Printful. The product options there carry our item codes, so nothing has to be matched by hand. */
function sendToPrintful(o, key, confirm) {
  var a = o.address, api = 'https://api.printful.com/orders';
  var old = UrlFetchApp.fetch(api + '/@' + o.number, { headers: { Authorization: 'Bearer ' + key }, muteHttpExceptions: true }).getResponseCode();
  if (old === 200) return {}; // already there from an earlier try
  if (old !== 404) throw new Error('Printful answered with error ' + old + '. The next check tries again.');
  var res = UrlFetchApp.fetch(api + (confirm ? '?confirm=true' : ''), {
    method: 'post', contentType: 'application/json', headers: { Authorization: 'Bearer ' + key }, muteHttpExceptions: true,
    payload: JSON.stringify({
      external_id: o.number,
      recipient: { name: o.name, address1: a.line1, address2: a.line2 || '', city: a.city, state_code: a.state || '', country_code: a.country, zip: a.postal_code, email: o.email, phone: o.phone },
      items: o.items.map(function (i) { return { external_variant_id: i.sku, quantity: i.qty, retail_price: i.price.toFixed(2) }; })
    })
  });
  var code = res.getResponseCode();
  if (code === 200) return {};
  if (code === 429 || code >= 500) throw new Error('Printful answered with error ' + code + '. The next check tries again.');
  var body = {};
  try { body = JSON.parse(res.getContentText()); } catch (e) { /* not JSON */ }
  return { problem: (body.error || {}).message || 'error ' + code };
}

function describe(s, o) {
  var a = o.address;
  return ['Order number: ' + (s.metadata.order || 'none'), '', 'ITEMS'].concat(o.items.map(function (i) { return i.qty + ' x ' + i.text + ', $' + i.price + ' each   [' + i.sku + ']' + (i.fabric ? '   Color at Printful: ' + i.fabric : ''); }), [
    '', 'SHIP TO', o.name, a.line1, a.line2, [a.city, a.state, a.postal_code].filter(Boolean).join(', '), a.country, '',
    'Email: ' + o.email, 'Paid: $' + (s.amount_total / 100).toFixed(2) + ((s.shipping_cost || {}).amount_total === 0 ? ', with free shipping' : ' including shipping'), 'Stripe: ' + (s.payment_intent || s.id)
  ].filter(function (x) { return x !== undefined && x !== null; })).join('\n');
}

/* ---------- Helpers ---------- */

function loadShop() {
  var res = UrlFetchApp.fetch(SHOP_LIST, { muteHttpExceptions: true });
  if (res.getResponseCode() !== 200) throw new Error('The shop\'s item list couldn\'t be read (error ' + res.getResponseCode() + ').');
  var shop = JSON.parse(res.getContentText()), ok = function (n) { return typeof n === 'number' && n > 0; };
  if (!shop.products.length || !shop.products.every(function (p) { return p.id && p.name && ok(p.price); }) || !ok(shop.shipping.items) || !ok(shop.shipping.stickersOnly) || !ok(shop.shipping.freeFrom)) throw new Error('The shop\'s item list has a mistake in it.');
  return shop;
}

/** Paid shop orders since a time. A bank payment that is still clearing isn't in here yet. */
function paidOrders(key, since) {
  var out = [], after = '', page;
  do {
    page = stripe('https://api.stripe.com/v1/checkout/sessions?status=complete&limit=100&created%5Bgte%5D=' + Math.floor(since) + after, key, {});
    out = out.concat(page.data);
    if (page.has_more) after = '&starting_after=' + page.data[page.data.length - 1].id;
  } while (page.has_more);
  return out.filter(function (s) { return (s.metadata || {}).kind === 'merch' && s.payment_status === 'paid'; });
}

function stripe(url, key, options) {
  options.headers = { Authorization: 'Bearer ' + key, 'Stripe-Version': STRIPE_VERSION };
  options.muteHttpExceptions = true;
  var res = UrlFetchApp.fetch(url, options), body = JSON.parse(res.getContentText());
  if (res.getResponseCode() !== 200) throw new Error('Stripe: ' + ((body.error || {}).message || res.getResponseCode()));
  return body;
}

function send(to, subject, text) {
  var b64 = function (x) { return Utilities.base64Encode(x, Utilities.Charset.UTF_8); };
  var raw = ['From: Contour shop <' + SENDER + '>', 'To: ' + to, 'Subject: =?UTF-8?B?' + b64(subject) + '?=', 'MIME-Version: 1.0',
    'Content-Type: text/plain; charset=UTF-8', 'Content-Transfer-Encoding: base64', '', b64(text).replace(/.{76}/g, '$&\r\n')].join('\r\n');
  Gmail.Users.Messages.send({ raw: Utilities.base64EncodeWebSafe(raw, Utilities.Charset.UTF_8) }, 'me');
}

function find(list, id) { return list.filter(function (x) { return x.id === id; })[0] || null; }
function isTestKey(key) { return !/^(rk|sk)_live_/.test(key); }
function nowSeconds() { return Math.floor(Date.now() / 1000); }
