// Tests Code.gs with made-up bookings. No Stripe, Google or email access needed.
// Run: node tools/booking-email/test.js [folder for HTML previews]
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
const { execFileSync } = require('child_process');

const DAY = 86400;
const SITE_LIST = JSON.parse(fs.readFileSync(path.join(__dirname, '../../assets/data/trips.json'), 'utf8')).trips; // what the website publishes
let list, listDown; // the website's list in the test being run, and an error code or 'offline'
let now = Date.parse('2027-01-10T18:00:00Z') / 1000;
let n = 0, mails, store, sessions, failSend, stripeCode;
class FakeDate extends Date { constructor(...a) { a.length ? super(...a) : super(now * 1000); } static now() { return now * 1000; } }
/** Reads a sent email back with Python's own mail parser. */
const readMail = raw => {
  const py = 'import sys,json,base64,email,email.policy as p;m=email.message_from_bytes(base64.urlsafe_b64decode(sys.stdin.read()),policy=p.default);b=lambda t:(lambda x:x and x.get_content())(m.get_body((t,)));print(json.dumps(dict(from_=m["From"],to=m["To"],bcc=m["Bcc"],replyTo=m["Reply-To"],subject=m["Subject"],text=b("plain"),htmlBody=b("html"),defects=len(m.defects))))';
  const m = JSON.parse(execFileSync('python3', ['-c', py], { input: raw, encoding: 'utf8' }));
  assert.equal(m.defects, 0);
  return m;
};
const env = {
  Date: FakeDate, console: { log() {} },
  PropertiesService: { getScriptProperties: () => ({
    getProperties: () => ({ ...store }), getProperty: k => store[k] ?? null, setProperty: (k, v) => { store[k] = v; }, deleteProperty: k => { delete store[k]; } }) },
  LockService: { getScriptLock: () => ({ tryLock: () => true, releaseLock() {} }) },
  ScriptApp: { getProjectTriggers: () => [], newTrigger: () => ({ timeBased: () => ({ everyMinutes: () => ({ create() {} }) }) }) },
  Utilities: { Charset: { UTF_8: 'utf8' }, getUuid: () => 'x' + ++n, base64Encode: s => Buffer.from(s, 'utf8').toString('base64'),
    base64EncodeWebSafe: s => Buffer.from(s, 'utf8').toString('base64').replace(/\+/g, '-').replace(/\//g, '_'),
    formatDate: d => new Intl.DateTimeFormat('en-CA', { timeZone: 'America/Denver' }).format(d) },
  Gmail: { Users: { Messages: { send: (m, me) => { assert.equal(me, 'me'); if (failSend) throw new Error('mail down'); mails.push(readMail(m.raw)); } } } },
  UrlFetchApp: { fetch: url => {
    if (url === env.TRIP_LIST) {
      if (listDown === 'offline') throw new Error('DNS error');
      return { getResponseCode: () => listDown || 200, getContentText: () => typeof list === 'string' ? list : JSON.stringify({ trips: list }) };
    }
    const one = /\/checkout\/sessions\/(cs_\d+)\?/.exec(url);
    if (one) return { getResponseCode: () => codeStatus, getContentText: () => JSON.stringify({ discounts: [{ promotion_code: { promotion: { coupon: { percent_off: sessions.find(s => s.id === one[1]).percent } } } }] }) };
    const q = new URL(url).searchParams, since = +q.get('created[gte]'), after = q.get('starting_after');
    let found = sessions.filter(s => s.created >= since);
    if (after) found = found.slice(found.findIndex(s => s.id === after) + 1);
    return { getResponseCode: () => stripeCode, getContentText: () => JSON.stringify(stripeCode === 200
      ? { data: found.slice(0, 100), has_more: found.length > 100 } : { error: { message: 'bad key' } }) };
  } },
};
vm.createContext(env);
vm.runInContext(fs.readFileSync(path.join(__dirname, 'Code.gs'), 'utf8'), env);

let codeStatus = 200; // Stripe's answer when a discount code is looked up
const withCode = (b, percent) => ({ ...b, percent, discounts: [{ promotion_code: 'promo_1' }] });
const reset = (key = 'rk_live_x') => { mails = []; sessions = []; failSend = false; stripeCode = 200; now = Date.parse('2027-01-10T18:00:00Z') / 1000; store = { STRIPE_KEY: key, START: String(now - 3600) }; list = JSON.parse(JSON.stringify(SITE_LIST)); listDown = 0; env.TRIPS = list; };
const booking = (o = {}) => {
  const trip = o.trip || 'swiss-via-alpina', kind = o.kind || 'deposit', group = o.group || 2, start = o.start || '2027-07-12';
  const t = env.TRIPS[trip] || { price: 1, deposit: 1 };
  return { id: 'cs_' + ++n, created: now, currency: 'usd', payment_status: 'paid', payment_intent: 'pi_' + n,
    amount_total: 100 * group * (kind === 'full' ? t.price : t.deposit), amount_subtotal: 100 * group * (kind === 'full' ? t.price : t.deposit), metadata: { trip, kind, group: String(group) },
    client_reference_id: `${trip}_${start}_g${group}`, customer_details: { name: 'alex Morgan', email: 'guest@example.com' }, ...o.raw };
};
const run = () => env.checkBookings();
const tests = {
  'prices match the website'() {
    const py = 'import sys,json;sys.path.insert(0,sys.argv[1]);from payments import PAYMENTS;print(json.dumps({k:[v["price"],v["deposit"],v["balance"],v["balance_days"]] for k,v in PAYMENTS.items()}))';
    const site = JSON.parse(execFileSync('python3', ['-c', py, path.join(__dirname, '../site-builder')], { encoding: 'utf8' }));
    const here = Object.fromEntries(Object.entries(env.TRIPS).filter(([k]) => site[k]).map(([k, t]) => [k, [t.price, t.deposit, t.price - t.deposit, env.BALANCE_DAYS]]));
    assert.deepStrictEqual(JSON.parse(JSON.stringify(here)), site);
  },
  'card deposit: one email, right figures, never repeated'() {
    sessions = [booking()]; run(); run(); run();
    assert.equal(mails.length, 1);
    const m = mails[0];
    assert.equal(m.to, 'guest@example.com'); assert.equal(m.bcc, 'zane@contour-expeditions.com'); assert.equal(m.replyTo, 'bookings@contour-expeditions.com'); assert.equal(m.from_, 'Zane at Contour Expeditions <bookings@contour-expeditions.com>');
    assert.equal(m.subject, 'We\u2019ve received your deposit: Via Alpina, July 12, 2027');
    for (const body of [m.text, m.htmlBody]) for (const x of ['Hi Alex,', 'Thank you for booking the 4-Day Via Alpina Trek. We have your deposit', 'Swiss Via Alpina, Best of the Bernese Oberland (4 days / 3 nights)', 'July 12, 2027 to July 15, 2027', '$400 paid', '$1,300, charged May 28, 2027', 'April 13, 2027', '3 business days', 'charged to your card. 45 days before', 'remaining $1,300 to the same method of payment used today']) assert(body.includes(x), x);
  },
  'discount code: off the balance, never the deposit'() {
    const full = booking({ trip: 'dolomites-hut-to-hut-vajolet', group: 1, kind: 'full' });
    sessions = [withCode(booking(), 10), withCode(booking({ trip: 'dolomites-hut-to-hut-vajolet', group: 3 }), 10), withCode({ ...full, amount_total: 71010 }, 10)]; run();
    assert(mails.every(m => m.to === 'guest@example.com'));
    for (const x of ['$400 paid', '$1,130, charged May 28, 2027', 'remaining $1,130 to', 'Discount: 10% off the trip price, already taken off the balance above']) assert(mails[0].text.includes(x), x);
    for (const x of ['$600 paid', '$1,530.30, charged']) assert(mails[1].text.includes(x), x);
    for (const x of ['Paid in full: $710.10', 'already taken off the amount above']) assert(mails[2].text.includes(x), x);
  },
  'a discount that isn\'t a percentage we give, or that changed the deposit, goes to Zane'() {
    sessions = [withCode(booking(), 80), withCode(booking(), 7.5), withCode(booking(), null), { ...booking(), amount_total: 36000 }, withCode({ ...booking(), amount_total: 36000 }, 10), withCode(booking({ kind: 'full' }), 10)]; run();
    assert.equal(mails.length, 6); assert(mails.every(m => m.to === 'zane@contour-expeditions.com' && m.text.includes('NOT been emailed')));
  },
  'a code the key may not read goes to Zane; Stripe being down is tried again'() {
    sessions = [withCode(booking(), 10)]; codeStatus = 500; try { run(); } catch (e) {} assert.equal(mails.filter(m => m.to === 'guest@example.com').length, 0);
    codeStatus = 200; run(); assert.equal(mails.filter(m => m.to === 'guest@example.com').length, 1);
    reset(); sessions = [withCode(booking(), 10)]; codeStatus = 403; run(); codeStatus = 200; assert.equal(mails.length, 1); assert.equal(mails[0].to, 'zane@contour-expeditions.com');
  },
  'Vajolet, 3 people'() {
    sessions = [booking({ trip: 'dolomites-hut-to-hut-vajolet', group: 3 })]; run();
    for (const x of ['the 4-Day Vajolet Towers Trek', '$600 paid', '$1,767, charged', 'rifugios']) assert(mails[0].text.includes(x), x);
  },
  'full payment close to the start: no balance, no free-cancel date'() {
    sessions = [booking({ kind: 'full', start: '2027-02-12' })]; run();
    assert(mails[0].text.includes('Paid in full: $1,700')); assert(!/Balance|charged|full refund up to|8 weeks/.test(mails[0].text));
  },
  'free-cancel date is kept on the last day and dropped the day after'() {
    sessions = [booking({ start: '2027-04-10' }), booking({ start: '2027-04-09' })]; run();
    assert(mails[0].text.includes('including January 10, 2027')); assert(!mails[1].text.includes('full refund up to'));
  },
  'bank payment: clearing note, then the deposit email once it clears'() {
    const b = booking({ raw: { payment_status: 'unpaid' } }); sessions = [b]; run(); run();
    assert.equal(mails.length, 1); assert(mails[0].text.includes('clearing from your bank')); assert(!mails[0].text.includes('$400 paid'));
    now += 3 * DAY; b.payment_status = 'paid'; run(); run();
    assert.equal(mails.length, 2); assert(mails[1].text.includes('has cleared')); assert(mails[1].text.includes('to the same bank account') && !mails[1].text.includes('to your card')); assert.equal(mails[1].to, 'guest@example.com');
  },
  'bank payment that never clears: Zane is told once'() {
    sessions = [booking({ raw: { payment_status: 'unpaid' } })]; run(); now += 9 * DAY; run(); run();
    assert.equal(mails.length, 2); assert.equal(mails[1].to, 'zane@contour-expeditions.com'); assert(mails[1].text.includes('hasn\'t cleared'));
  },
  'test key: nothing reaches the guest'() {
    reset('rk_test_x'); sessions = [booking()]; run();
    assert.equal(mails[0].to, 'zane@contour-expeditions.com'); assert(mails[0].subject.startsWith('[TEST]')); assert(!mails[0].bcc);
  },
  'anything odd goes to Zane, not the guest'() {
    sessions = [booking({ raw: { client_reference_id: null } }), booking({ start: '2027-02-30' }), booking({ raw: { amount_total: 100 } }),
      booking({ trip: 'other' }), booking({ start: '2026-07-12' }), booking({ raw: { client_reference_id: 'swiss-via-alpina_2027-07-12_g5' } }), booking({ raw: { currency: 'eur' } }),
      booking({ raw: { customer_details: { name: 'Zoë\r\nBcc: x@evil.com', email: 'a@b.com, c@d.com' } } })];
    run(); run();
    assert.equal(mails.length, 8); assert(mails.every(m => !m.bcc && m.to === 'zane@contour-expeditions.com' && m.text.includes('NOT been emailed')));
  },
  'other Stripe payments and bookings from before it was switched on are ignored'() {
    sessions = [booking({ raw: { metadata: {} } }), booking({ raw: { created: now - 2 * DAY } })]; run(); assert.equal(mails.length, 0);
  },
  'if sending fails, it is tried again'() {
    sessions = [booking()]; failSend = true; assert.throws(run, /mail down/); failSend = false; run(); run(); assert.equal(mails.length, 1);
  },
  'a rejected Stripe key stops with the reason'() { stripeCode = 401; assert.throws(run, /bad key/); assert.throws(() => env.turnOn(), /bad key/); },
  'more than 100 bookings'() { sessions = Array.from({ length: 230 }, () => booking()); run(); assert.equal(mails.length, 230); },
  'every title in the emails has its image'() {
    env.sendSamples(); for (const m of mails) { const titles = m.htmlBody.match(/<h[12][^>]*>.*?<\/h[12]>/g); assert(titles.length >= 2);
      for (const t of titles) assert(fs.existsSync(path.join(__dirname, '../..', /assets\/img\/email\/[a-z-]+\.png/.exec(t)[0])), t); }
  },
  'a new name, price or trip on the website reaches the emails by itself'() {
    list['swiss-via-alpina'].name = 'Swiss Via Alpina, New Name'; list['swiss-via-alpina'].price = 900; list.other = { ...list['swiss-via-alpina'], name: 'Other', short: 'Other Trek', code: 'OT' }; env.TRIPS = list;
    sessions = [booking(), booking({ trip: 'other' })]; run();
    assert(mails[0].text.includes('Swiss Via Alpina, New Name (4 days') && mails[0].text.includes('$1,400, charged')); assert(mails[1].text.includes('4-Day Other Trek'));
  },
  'website down or its list broken: the last good copy is used, and Zane is told once after a day'() {
    run(); const bad = [['down', 500], ['offline', 'offline']], broken = f => { const l = JSON.parse(JSON.stringify(SITE_LIST)); f(l); return l; };
    for (const l of ['<html>oops', '{}', '{"trips":{}}', ...['name', 'short', 'huts', 'meals', 'sheet', 'code', 'price', 'deposit', 'nights', 'facts', 'days'].map(k => broken(x => { delete x['swiss-via-alpina'][k]; })), broken(x => { x['swiss-via-alpina'].nights.pop(); })]) bad.push([l, 0]);
    for (const [l, down] of bad) { mails = []; list = l; listDown = down; const b = booking(); sessions = [b]; run(); assert.equal(mails.length, 1, String(l)); assert.equal(mails[0].to, 'guest@example.com'); assert(mails[0].text.includes('Best of the Bernese Oberland (4 days / 3 nights)')); }
    mails = []; sessions = []; now += 2 * DAY; run(); run(); assert.equal(mails.length, 1); assert.equal(mails[0].to, 'zane@contour-expeditions.com'); assert(mails[0].text.includes('trip list'));
    list = SITE_LIST; listDown = 0; run(); assert(!store.LIST_DOWN); assert.equal(mails.length, 1);
  },
  'no list and no copy yet: nothing is sent, and the guest gets the email once the list is back'() {
    sessions = [booking()]; listDown = 'offline'; assert.throws(run, /no emails were sent.*DNS error/); assert.equal(mails.length, 0);
    listDown = 0; run(); run(); assert.equal(mails.length, 1); assert.equal(mails[0].to, 'guest@example.com');
  },
  'names'() {
    const f = env.firstName;
    assert.deepEqual([f('zoë Li'), f("O'Neil X"), f('<b>x</b>'), f('evil.com hi'), f(''), f(null)], ['Zoë', "O'Neil", '', '', '', '']);
  },
  'samples go to Zane only'() { env.sendSamples(); assert.equal(mails.length, 6); assert(mails.every(m => m.to === 'zane@contour-expeditions.com')); },
};
let bad = 0;
for (const [name, fn] of Object.entries(tests)) {
  reset();
  try { fn(); console.log('pass  ' + name); } catch (e) { bad++; console.log('FAIL  ' + name + '\n      ' + e.message); }
}
const out = process.argv[2];
if (out) {
  reset(); fs.mkdirSync(out, { recursive: true });
  const bank = booking({ raw: { payment_status: 'unpaid' } });
  sessions = [booking(), bank, booking({ trip: 'dolomites-hut-to-hut-vajolet' }), booking({ kind: 'full', start: '2027-02-12' }), withCode(booking(), 10)]; run();
  ['via-alpina-deposit', 'via-alpina-bank-clearing', 'vajolet-deposit', 'via-alpina-full', 'via-alpina-discount'].forEach((f, i) => fs.writeFileSync(path.join(out, f + '.html'), mails[i].htmlBody));
}
process.exit(bad ? 1 : 0);
