/**
 * Contour Expeditions: merchandise orders.
 *
 * Runs in Zane's Contour Google account (script.google.com). Three jobs:
 *   1. The shop's payment button sends the cart here (doPost). Prices are looked up here, never taken from the visitor's browser,
 *      and the answer is the address of a Stripe payment page.
 *   2. Every 5 minutes (checkOrders) it looks for paid orders, puts each one into Printful as a DRAFT and emails Zane.
 *      Nothing is made or charged at Printful until Zane presses Confirm there. The customer gets an order confirmation.
 *   3. Once an hour it asks Printful about shipments and emails the customer a tracking link for each package. The order page on the
 *      website (/order#<number>) asks doPost for the same details. The emails are in Emails.gs. With a test key they all go to Zane.
 *
 * Keys live in Project Settings > Script Properties, never in this file, because this file is in a public repo:
 *   STRIPE_KEY    needs "Checkout Sessions: Write" and nothing else
 *   PRINTFUL_KEY  optional. Without it, Zane gets the whole order by email and enters it at Printful by hand
 *   AUTO_CONFIRM  optional. "yes" sends paid live orders straight to production, once the first ones have gone well
 *   OPEN          "yes" once anyone may order. Until then a live shop only takes orders with a discount code, such as Zane's own
 * Discount codes and what each item costs us are in a private Google Sheet (CODES_SHEET), never in this file.
 * Setup steps: README.md in this folder.
 */

var OWNER = 'zane@contour-expeditions.com';
var SENDER = 'info@contour-expeditions.com';
var SHOP_PAGE = 'https://contour-expeditions.com/merchandise';
var THANKS_PAGE = 'https://contour-expeditions.com/trip-catalog'; // shows the thank-you message and the order number (owner, 2026-12-31)
// Items, prices and shipping: the same file the shop page is built from.
var SHOP_LIST = 'https://raw.githubusercontent.com/healdz/contour-expeditions/main/tools/site-builder/shop/shop.json';
// Discount codes for merchandise. Trips have their own codes, at Stripe; those don't work here, and these don't work on trips.
var CODES_SHEET = '167teojWHHn9226wNic7Ftt41tJUjtFp4FAooSs9fMTI';
var STRIPE_VERSION = '2026-09-30.endive'; // fixed, so a change at Stripe doesn't break the shop
var COUNTRIES = ['US'];
var MAX_LINES = 20, MAX_EACH = 20;
var LOOK_BACK_DAYS = 21;    // long enough for a slow bank payment to clear
var SHIP_DAYS = 60;         // stop asking Printful about an order after this many days

/* ---------- Run these from the editor ---------- */

/** Run once to start checking for paid orders. */
function turnOn() {
  var props = PropertiesService.getScriptProperties(), key = props.getProperty('STRIPE_KEY');
  if (!key) throw new Error('Add STRIPE_KEY in Project Settings > Script Properties first.');
  paidOrders(key, nowSeconds() - 3600); // stops here with Stripe's message if the key doesn't work
  loadShop();
  loadCodes(); // asks for access to the Sheet the first time, and stops here if something in it is wrong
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
    var body = JSON.parse(e.postData.contents), props = PropertiesService.getScriptProperties(), key = props.getProperty('STRIPE_KEY');
    if (body.track) return answer(orderStatus(String(body.track), props, key));
    var cart = readCart(body, loadShop());
    if (!cart.error && body.code) cart = useCode(cart, String(body.code), loadCodes());
    if (!cart.error && !cart.code && !isTestKey(key) && props.getProperty('OPEN') !== 'yes') cart = { error: 'You can\'t order online yet. Please contact us and we\'ll help you.' };
    out = cart.error ? { error: cart.error } : body.check ? { price: summary(cart) } : { url: startPayment(cart, key) };
  } catch (err) {
    console.error(err); // the visitor sees the page's own "please try again" message
    out = { error: '' };
  }
  return answer(out);
}

function answer(out) { return ContentService.createTextOutput(JSON.stringify(out)).setMimeType(ContentService.MimeType.JSON); }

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
      sku: sku, id: p.id, fit: p.fits ? it.fit : '', size: p.sizes ? it.size : '', qty: it.qty, price: p.price, sticker: !!p.sticker, notForFree: !!p.notForFree, fabric: p.fabric ? (p.fabric[it.fit] || p.fabric)[it.color] : '',
      name: p.name, note: [t && t.name, p.fits && (it.fit === 'men' ? 'Men\'s' : 'Women\'s'), p.sizes && it.size, p.colors && it.color].filter(Boolean).join(', ')
    });
  }
  // steel bottles cost a lot to ship, so they don't count toward free shipping (owner, 2026-12-31)
  var total = lines.reduce(function (n, l) { return n + (l.notForFree ? 0 : l.price * l.qty); }, 0);
  return { lines: lines, shipping: total >= shop.shipping.freeFrom ? 0 : lines.every(function (l) { return l.sticker; }) ? shop.shipping.stickersOnly : shop.shipping.items };
}

/* ---------- Discount codes ---------- */

/**
 * Takes a code off the cart. The total never goes below what the order costs us: making it, shipping it, Printful's sales tax and
 * the card fee (owner, 2026-12-31). Shipping is decided on the full prices first, so a code never takes free shipping away.
 */
function useCode(cart, typed, book) {
  var name = typed.trim().toUpperCase(), c = book.codes.filter(function (x) { return x.code === name; })[0];
  if (!c || !c.on) return { error: 'We don\'t know this code. Codes for trips don\'t work in the shop.' };
  if (c.last && c.last < book.today) return { error: 'This code has expired.' };
  if (c.uses !== null && c.used >= c.uses) return { error: 'This code has already been used.' };
  var cents = function (l) { return Math.round(l.price * 100); }, sum = function (f) { return cart.lines.reduce(function (n, l) { return n + f(l) * l.qty; }, 0); };
  var floor = lowestTotal(cart, book), ship = Math.round(cart.shipping * 100), full = sum(cents), unit, line = '';
  if (c.atCost) {
    unit = function (l) { return Math.ceil(costOf(l, book) * 100); };
    if (floor < full + ship) { ship = floor - sum(unit); line = 'Shipping, tax and card fee, at cost'; }
    else { unit = cents; cart.capped = true; } // the regular price is already at or below our cost
  } else {
    unit = function (l) { return Math.ceil(cents(l) * (1 - c.percent / 100) - 1e-6); };
    if (sum(unit) + ship < floor) {
      var part = (floor - ship) / full; cart.capped = true;
      if (part >= 1) return { error: 'We can\'t take anything more off this order, because it\'s already close to what it costs us.' };
      unit = function (l) { return Math.min(cents(l), Math.ceil(cents(l) * part - 1e-6)); };
    }
    if (sum(unit) + ship < floor) throw new Error('A discount went below cost.'); // can't happen; stops the order if it ever does
  }
  return {
    code: c.code, email: c.email, off: c.atCost ? 'at cost' : c.percent + '%', capped: !!cart.capped, full: full / 100, shipping: ship / 100, shippingName: line,
    lines: cart.lines.map(function (l) { var x = {}; Object.keys(l).forEach(function (k) { x[k] = l[k]; }); x.was = l.price; x.price = unit(l) / 100; return x; })
  };
}

/** The least this order can cost the customer, in cents, before we'd lose money on it. */
function lowestTotal(cart, book) {
  var s = book.settings, make = cart.lines.reduce(function (n, l) { return n + costOf(l, book) * l.qty; }, 0);
  return Math.ceil(((make + shippingCost(cart, book)) * (1 + s.tax) + s.cardFixed) / (1 - s.cardShare) * 100);
}

function costOf(l, book) {
  var c = book.costs[[l.id, l.fit, l.size].join('|')];
  if (!c) throw new Error('The Costs tab has no row for ' + [l.id, l.fit, l.size].join(' ') + '.'); // no cost, no discount
  return c.make;
}

/** What Printful charges us to ship: the dearest first item in each parcel, then a little for each extra one. Stickers go in with clothes or hats. */
function shippingCost(cart, book) {
  var parcels = {}, total = book.settings.orderFee;
  cart.lines.forEach(function (l) {
    var kind = book.costs[[l.id, l.fit, l.size].join('|')].ships, k = book.shipping[kind];
    if (!k) throw new Error('The Shipping tab has no row for ' + kind + '.');
    (parcels[k.parcel] = parcels[k.parcel] || []).push({ first: k.first, extra: k.extra, qty: l.qty, sticker: !!l.sticker });
  });
  var home = Object.keys(parcels).filter(function (n) { return (n === 'Clothing' || n === 'Hats') && !parcels[n].every(function (x) { return x.sticker; }); });
  Object.keys(parcels).forEach(function (n) {
    var all = parcels[n], top = all.reduce(function (a, b) { return b.first - b.extra > a.first - a.extra ? b : a; });
    if (!(home.length && all.every(function (x) { return x.sticker; }))) total += top.first - top.extra;
    all.forEach(function (x) { total += x.extra * x.qty; });
  });
  return total;
}

/** Reads the private Sheet. Tabs: Codes, Costs, Shipping, Settings. */
function loadCodes() {
  var file = SpreadsheetApp.openById(CODES_SHEET), rows = function (tab) { return file.getSheetByName(tab).getDataRange().getValues().slice(1).filter(function (r) { return r[0] !== ''; }); };
  var num = function (x, what) { if (typeof x !== 'number' || !(x >= 0)) throw new Error('A number is missing in the Sheet: ' + what); return x; }, text = function (x) { return String(x).trim(); };
  var book = { codes: [], costs: {}, shipping: {}, settings: {}, today: Utilities.formatDate(new Date(), 'America/Denver', 'yyyy-MM-dd') };
  rows('Codes').forEach(function (r) {
    var atCost = /^at cost$/i.test(text(r[1])), n = typeof r[1] === 'number' ? (r[1] <= 1 ? r[1] * 100 : r[1]) : parseFloat(r[1]);
    n = Math.round(n * 100) / 100;
    var day = r[4] instanceof Date ? Utilities.formatDate(r[4], file.getSpreadsheetTimeZone(), 'yyyy-MM-dd') : text(r[4]), good = (atCost || (n > 0 && n <= 100)) && (r[3] === '' || typeof r[3] === 'number') && (!day || /^\d{4}-\d\d-\d\d$/.test(day));
    book.codes.push({ code: text(r[0]).toUpperCase(), atCost: atCost, percent: n, on: good && /^on$/i.test(text(r[2])), uses: r[3] === '' ? null : r[3], last: day, email: text(r[5]), used: Number(r[7]) || 0 });
  });
  rows('Costs').forEach(function (r) { book.costs[[r[0], r[1], r[2]].map(text).join('|')] = { make: num(r[4], 'cost of ' + r[0]), ships: text(r[5]) }; });
  rows('Shipping').forEach(function (r) { book.shipping[text(r[0])] = { parcel: text(r[1]), first: num(r[2], r[0]), extra: num(r[3], r[0]) }; });
  var all = {}; rows('Settings').forEach(function (r) { all[text(r[0])] = r[1]; });
  book.settings = { tax: num(all['Sales tax Printful charges us'], 'sales tax'), cardShare: num(all['Card fee, share'], 'card fee'), cardFixed: num(all['Card fee, fixed'], 'card fee'), orderFee: num(all['Printful fee per order'], 'fee per order') };
  return book;
}

/** Counts a paid order in the Sheet's "Times used" column. */
function countCode(code) {
  var tab = SpreadsheetApp.openById(CODES_SHEET).getSheetByName('Codes'), rows = tab.getDataRange().getValues();
  for (var i = 1; i < rows.length; i++) if (String(rows[i][0]).trim().toUpperCase() === code) return tab.getRange(i + 1, 8).setValue((Number(rows[i][7]) || 0) + 1);
}

/** What the cart shows after a code: the new prices, in the order the items were sent. */
function summary(cart) {
  var items = cart.lines.reduce(function (n, l) { return n + Math.round(l.price * 100) * l.qty; }, 0);
  return { code: cart.code || '', off: cart.off || '', capped: !!cart.capped, items: items / 100, shipping: cart.shipping, total: Math.round(items + cart.shipping * 100) / 100 };
}

/** Opens a Stripe payment page and returns its address. The order is kept in its metadata, one line per item. */
function startPayment(cart, key) {
  var number = orderNumber(), f = {
    mode: 'payment', success_url: THANKS_PAGE + '?order=' + number, cancel_url: SHOP_PAGE,
    'allowed_payment_method_types[0]': 'card', 'allowed_payment_method_types[1]': 'us_bank_account',
    'metadata[kind]': 'merch', 'metadata[order]': number, 'payment_intent_data[description]': 'Contour Expeditions order ' + number,
    'shipping_options[0][shipping_rate_data][type]': 'fixed_amount',
    'shipping_options[0][shipping_rate_data][display_name]': cart.shippingName ? cart.shippingName : cart.shipping ? 'Standard shipping' : 'Free shipping',
    'shipping_options[0][shipping_rate_data][fixed_amount][amount]': Math.round(cart.shipping * 100),
    'shipping_options[0][shipping_rate_data][fixed_amount][currency]': 'usd'
  };
  if (cart.code) { f['metadata[code]'] = cart.code; f['metadata[discount]'] = cart.off + (cart.capped ? ', limited so the order isn\'t sold below cost' : ''); }
  if (cart.email) f.customer_email = cart.email; // Stripe locks it, so nobody else can check out with this code under their own email
  COUNTRIES.forEach(function (c, i) { f['shipping_address_collection[allowed_countries][' + i + ']'] = c; });
  cart.lines.forEach(function (l, i) {
    var at = 'line_items[' + i + ']';
    f[at + '[quantity]'] = l.qty;
    f[at + '[price_data][currency]'] = 'usd';
    f[at + '[price_data][unit_amount]'] = Math.round(l.price * 100);
    f[at + '[price_data][product_data][name]'] = l.name;
    var note = [l.note, l.was > l.price && 'Regular price $' + l.was].filter(Boolean).join('. ');
    if (note) f[at + '[price_data][product_data][description]'] = note;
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
      try { handleOrder(s, props, isTestKey(key)); confirmOrder(s, props, isTestKey(key)); } catch (e) { failed = e; } // carry on with the other orders; Google emails Zane about the error
    });
    try { checkShipments(props, key); } catch (e) { failed = e; }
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
    next = o.problem + ' It has NOT been sent to Printful, and the customer hasn\'t had a confirmation email, so please sort it out by hand.';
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
  if (s.metadata.code && !props.getProperty('counted_' + s.id)) { countCode(s.metadata.code); props.setProperty('counted_' + s.id, 'yes'); }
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

/* ---------- 3. What the customer hears ---------- */

/** The order confirmation, once per order. Also remembers the order number, for the tracking emails and the order page. */
function confirmOrder(s, props, test) {
  var number = s.metadata.order, o;
  if (!number || props.getProperty('o_' + number)) return;
  o = readOrder(s);
  if (!o.problem && o.email) toCustomer(o, orderEmail(number, o, { shipping: ((s.shipping_cost || {}).amount_total || 0) / 100, total: s.amount_total / 100 }, loadShop()), test);
  props.setProperty('o_' + number, JSON.stringify({ s: s.id, p: o.number, t: nowSeconds(), sent: [] }));
}

/** Once an hour: a tracking email for every package that hasn't had one. Orders older than SHIP_DAYS are left alone. */
function checkShipments(props, key) {
  var pf = props.getProperty('PRINTFUL_KEY'), all, failed = null;
  if (!pf || nowSeconds() - Number(props.getProperty('SHIP_CHECK')) < 3500) return;
  props.setProperty('SHIP_CHECK', String(nowSeconds()));
  all = props.getProperties();
  Object.keys(all).filter(function (k) { return k.indexOf('o_CE-') === 0; }).forEach(function (k) {
    var kept = JSON.parse(all[k]), order, o, shop;
    if (nowSeconds() - kept.t > SHIP_DAYS * 86400) return;
    try {
      order = printfulOrder(kept.p, pf);
      if (!order || !(order.shipments || []).some(function (x) { return kept.sent.indexOf(String(x.id)) < 0; })) return;
      o = readOrder(session(kept.s, key));
      parcelsOf(order, o).forEach(function (x) {
        if (kept.sent.indexOf(x.id) >= 0) return;
        toCustomer(o, shippedEmail(k.slice(2), o, x, shop = shop || loadShop()), isTestKey(key));
        kept.sent.push(x.id);
        props.setProperty(k, JSON.stringify(kept)); // saved after each email, so none is sent twice
      });
    } catch (e) { failed = e; } // the other orders still get their emails
  });
  if (failed) throw failed;
}

/** What the order page shows. No name, address or prices, because anyone with the order number can open it. */
function orderStatus(number, props, key) {
  number = number.trim().toUpperCase();
  var kept = /^CE-[2-9A-Z]{6}$/.test(number) && props.getProperty('o_' + number);
  if (!kept) return { error: 'unknown' };
  kept = JSON.parse(kept);
  var s = session(kept.s, key), o = readOrder(s), pf = props.getProperty('PRINTFUL_KEY'), order = pf ? printfulOrder(kept.p, pf) : null, parcels = order ? parcelsOf(order, o) : [];
  var last = parcels[parcels.length - 1], row = function (i) { return { img: i.img, name: i.name, note: i.note, qty: i.qty }; }, shop = loadShop();
  return { order: {
    number: number, date: Utilities.formatDate(new Date(s.created * 1000), 'America/Denver', 'MMMM d, yyyy'),
    state: order && order.status === 'canceled' ? 'stopped' : !last ? 'making' : parcels.some(function (x) { return x.kind === 'all' || x.kind === 'rest'; }) ? 'shipped' : 'part',
    items: itemRows(o.items, shop).map(row), parcels: parcels.map(function (x) { return { carrier: x.carrier, tracking: x.tracking, url: x.url, items: x.items.map(function (i) { return i.qty + ' x ' + i.text; }) }; })
  } };
}

/** Printful's packages that have a tracking link, oldest first, with our own item names. */
function parcelsOf(order, o) {
  var count = function (list) { return list.reduce(function (n, i) { return n + i.qty; }, 0); }, left = count(o.items), full = left;
  return (order.shipments || []).filter(function (x) { return /^https?:\/\//.test(x.tracking_url || ''); }).sort(function (a, b) { return (a.created || 0) - (b.created || 0); }).map(function (x) {
    var items = (x.items || []).map(function (i) {
      var p = find(order.items || [], i.item_id) || {}, ours = o.items.filter(function (y) { return y.sku === p.external_variant_id; })[0];
      return { sku: ours ? ours.sku : '', text: ours ? ours.text : p.name || 'Item', qty: i.quantity, price: 0 };
    }), n = count(items);
    if (!x.reshipment) left -= n;
    return { id: String(x.id), carrier: String(x.carrier || ''), tracking: String(x.tracking_number || ''), url: x.tracking_url, items: items, kind: x.reshipment ? 'again' : n >= full ? 'all' : left <= 0 ? 'rest' : 'part' };
  });
}

/** The order at Printful, or null if it isn't there (for example, entered by hand). */
function printfulOrder(number, key) {
  var res = UrlFetchApp.fetch('https://api.printful.com/orders/@' + number, { headers: { Authorization: 'Bearer ' + key }, muteHttpExceptions: true }), code = res.getResponseCode();
  if (code === 404) return null;
  if (code !== 200) throw new Error('Printful answered with error ' + code + '. The next check tries again.');
  return JSON.parse(res.getContentText()).result;
}

function session(id, key) { return stripe('https://api.stripe.com/v1/checkout/sessions/' + id, key, {}); }

function toCustomer(o, mail, test) { send(test ? OWNER : o.email, (test ? '[TEST] ' : '') + mail.subject, mail.text, mail.html); }

function describe(s, o) {
  var a = o.address;
  return ['Order number: ' + (s.metadata.order || 'none'), '', 'ITEMS'].concat(o.items.map(function (i) { return i.qty + ' x ' + i.text + ', $' + i.price + ' each   [' + i.sku + ']' + (i.fabric ? '   Color at Printful: ' + i.fabric : ''); }), [
    s.metadata.code ? 'Discount code: ' + s.metadata.code + ' (' + s.metadata.discount + ')' : null, '', 'SHIP TO', o.name, a.line1, a.line2, [a.city, a.state, a.postal_code].filter(Boolean).join(', '), a.country, '',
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

/** Plain text to Zane, or text and HTML to a customer. */
function send(to, subject, text, html) {
  var b64 = function (x) { return Utilities.base64Encode(x, Utilities.Charset.UTF_8); }, edge = 'contour-shop-' + nowSeconds();
  var part = function (type, body) { return ['Content-Type: ' + type + '; charset=UTF-8', 'Content-Transfer-Encoding: base64', '', b64(body).replace(/.{76}/g, '$&\r\n')].join('\r\n'); };
  var raw = ['From: ' + (html ? 'Contour Expeditions' : 'Contour shop') + ' <' + SENDER + '>', 'To: ' + to, 'Reply-To: ' + SENDER, 'Subject: =?UTF-8?B?' + b64(subject) + '?=', 'MIME-Version: 1.0'].join('\r\n') + '\r\n' +
    (html ? 'Content-Type: multipart/alternative; boundary="' + edge + '"\r\n\r\n--' + edge + '\r\n' + part('text/plain', text) + '\r\n--' + edge + '\r\n' + part('text/html', html) + '\r\n--' + edge + '--' : part('text/plain', text));
  Gmail.Users.Messages.send({ raw: Utilities.base64EncodeWebSafe(raw, Utilities.Charset.UTF_8) }, 'me');
}

function find(list, id) { return list.filter(function (x) { return x.id === id; })[0] || null; }
function isTestKey(key) { return !/^(rk|sk)_live_/.test(key); }
function nowSeconds() { return Math.floor(Date.now() / 1000); }
