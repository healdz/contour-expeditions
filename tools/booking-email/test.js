// Tests Code.gs with made-up bookings. No Stripe, Google or email access needed.
// Run: node tools/booking-email/test.js [folder for HTML previews]
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
const { execFileSync } = require('child_process');

const DAY = 86400;
let now = Date.parse('2027-01-10T18:00:00Z') / 1000;
let mails, store, sessions, failSend, stripeCode;
class FakeDate extends Date { constructor(...a) { a.length ? super(...a) : super(now * 1000); } static now() { return now * 1000; } }
const env = {
  Date: FakeDate, console: { log() {} },
  PropertiesService: { getScriptProperties: () => ({
    getProperty: k => store[k] ?? null, setProperty: (k, v) => { store[k] = v; }, deleteProperty: k => { delete store[k]; } }) },
  LockService: { getScriptLock: () => ({ tryLock: () => true, releaseLock() {} }) },
  ScriptApp: { getProjectTriggers: () => [], newTrigger: () => ({ timeBased: () => ({ everyMinutes: () => ({ create() {} }) }) }) },
  Utilities: { formatDate: d => new Intl.DateTimeFormat('en-CA', { timeZone: 'America/Denver' }).format(d) },
  MailApp: { sendEmail: (to, subject, text, o = {}) => { if (failSend) throw new Error('mail down'); mails.push({ to, subject, text, ...o }); } },
  UrlFetchApp: { fetch: url => {
    const q = new URL(url).searchParams, since = +q.get('created[gte]'), after = q.get('starting_after');
    let list = sessions.filter(s => s.created >= since);
    if (after) list = list.slice(list.findIndex(s => s.id === after) + 1);
    return { getResponseCode: () => stripeCode, getContentText: () => JSON.stringify(stripeCode === 200
      ? { data: list.slice(0, 100), has_more: list.length > 100 } : { error: { message: 'bad key' } }) };
  } },
};
vm.createContext(env);
vm.runInContext(fs.readFileSync(path.join(__dirname, 'Code.gs'), 'utf8'), env);

const reset = (key = 'rk_live_x') => { mails = []; sessions = []; failSend = false; stripeCode = 200; now = Date.parse('2027-01-10T18:00:00Z') / 1000; store = { STRIPE_KEY: key, START: String(now - 3600) }; };
let n = 0;
const booking = (o = {}) => {
  const trip = o.trip || 'swiss-via-alpina', kind = o.kind || 'deposit', group = o.group || 2, start = o.start || '2027-07-12';
  const t = env.TRIPS[trip] || { price: 1, deposit: 1 };
  return { id: 'cs_' + ++n, created: now, currency: 'usd', payment_status: 'paid', payment_intent: 'pi_' + n,
    amount_total: 100 * group * (kind === 'full' ? t.price : t.deposit), metadata: { trip, kind, group: String(group) },
    client_reference_id: `${trip}_${start}_g${group}`, customer_details: { name: 'alex Morgan', email: 'guest@example.com' }, ...o.raw };
};
const run = () => env.checkBookings();
const tests = {
  'prices match the website'() {
    const py = 'import sys,json;sys.path.insert(0,sys.argv[1]);from payments import PAYMENTS;print(json.dumps({k:[v["price"],v["deposit"],v["balance"],v["balance_days"]] for k,v in PAYMENTS.items()}))';
    const site = JSON.parse(execFileSync('python3', ['-c', py, path.join(__dirname, '../site-builder')], { encoding: 'utf8' }));
    const here = Object.fromEntries(Object.entries(env.TRIPS).map(([k, t]) => [k, [t.price, t.deposit, t.price - t.deposit, env.BALANCE_DAYS]]));
    assert.deepStrictEqual(JSON.parse(JSON.stringify(here)), site);
  },
  'card deposit: one email, right figures, never repeated'() {
    sessions = [booking()]; run(); run(); run();
    assert.equal(mails.length, 1);
    const m = mails[0];
    assert.equal(m.to, 'guest@example.com'); assert.equal(m.bcc, 'info@contour-expeditions.com'); assert.equal(m.replyTo, 'info@contour-expeditions.com');
    assert.equal(m.subject, 'We have your deposit: Via Alpina, July 12, 2027');
    for (const body of [m.text, m.htmlBody]) for (const x of ['Hi Alex,', 'Swiss Via Alpina, Hut to Hut (4 days / 3 nights)', 'July 12, 2027 to July 15, 2027', '$400 paid', '$1,300, charged May 28, 2027', 'April 13, 2027', '3 business days', 'charged to your card. 45 days before', 'remaining $1,300 to the same method of payment used today']) assert(body.includes(x), x);
  },
  'Vajolet, 3 people'() {
    sessions = [booking({ trip: 'dolomites-hut-to-hut-vajolet', group: 3 })]; run();
    for (const x of ['Vajolet Towers', '$600 paid', '$1,767, charged', 'rifugios']) assert(mails[0].text.includes(x), x);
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
    assert.equal(mails.length, 2); assert.equal(mails[1].to, 'info@contour-expeditions.com'); assert(mails[1].text.includes('hasn\'t cleared'));
  },
  'test key: nothing reaches the guest'() {
    reset('rk_test_x'); sessions = [booking()]; run();
    assert.equal(mails[0].to, 'info@contour-expeditions.com'); assert(mails[0].subject.startsWith('[TEST]')); assert(!mails[0].bcc);
  },
  'anything odd goes to Zane, not the guest'() {
    sessions = [booking({ raw: { client_reference_id: null } }), booking({ start: '2027-02-30' }), booking({ raw: { amount_total: 100 } }),
      booking({ trip: 'other' }), booking({ start: '2026-07-12' }), booking({ raw: { client_reference_id: 'swiss-via-alpina_2027-07-12_g5' } }), booking({ raw: { currency: 'eur' } })];
    run(); run();
    assert.equal(mails.length, 7); assert(mails.every(m => m.to === 'info@contour-expeditions.com' && m.text.includes('NOT been emailed')));
  },
  'other Stripe payments and bookings from before it was switched on are ignored'() {
    sessions = [booking({ raw: { metadata: {} } }), booking({ raw: { created: now - 2 * DAY } })]; run(); assert.equal(mails.length, 0);
  },
  'if sending fails, it is tried again'() {
    sessions = [booking()]; failSend = true; assert.throws(run, /mail down/); failSend = false; run(); run(); assert.equal(mails.length, 1);
  },
  'a rejected Stripe key stops with the reason'() { stripeCode = 401; assert.throws(run, /bad key/); assert.throws(() => env.turnOn(), /bad key/); },
  'more than 100 bookings'() { sessions = Array.from({ length: 230 }, () => booking()); run(); assert.equal(mails.length, 230); },
  'names'() {
    const f = env.firstName;
    assert.deepEqual([f('zoë Li'), f("O'Neil X"), f('<b>x</b>'), f('evil.com hi'), f(''), f(null)], ['Zoë', "O'Neil", '', '', '', '']);
  },
  'samples go to Zane only'() { env.sendSamples(); assert.equal(mails.length, 6); assert(mails.every(m => m.to === 'info@contour-expeditions.com')); },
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
  sessions = [booking(), bank, booking({ trip: 'dolomites-hut-to-hut-vajolet' }), booking({ kind: 'full', start: '2027-02-12' })]; run();
  ['via-alpina-deposit', 'via-alpina-bank-clearing', 'vajolet-deposit', 'via-alpina-full'].forEach((f, i) => fs.writeFileSync(path.join(out, f + '.html'), mails[i].htmlBody));
}
process.exit(bad ? 1 : 0);
