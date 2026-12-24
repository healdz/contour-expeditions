// Tests Code.gs and Confirmation.gs with made-up bookings. No Stripe, Google or email access needed.
// Run: node tools/booking-email/test.js [folder for HTML previews]
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
const { execFileSync } = require('child_process');

const DAY = 86400;
let now = Date.parse('2027-01-10T18:00:00Z') / 1000;
let n = 0, mails, store, sessions, failSend, stripeCode, sheet, forms, sheetFile;
class FakeDate extends Date { constructor(...a) { a.length ? super(...a) : super(now * 1000); } static now() { return now * 1000; } }
/** Reads a sent email back with Python's own mail parser. */
const readMail = raw => {
  const py = 'import sys,json,base64,email,email.policy as p;m=email.message_from_bytes(base64.urlsafe_b64decode(sys.stdin.read()),policy=p.default);a=[[x.get_filename(),x.get_content_type(),x.get_content().decode("latin1")] for x in m.iter_attachments()] if m.get_content_type()=="multipart/mixed" else [];b=lambda t:(lambda x:x and x.get_content())(m.get_body((t,)));print(json.dumps(dict(from_=m["From"],to=m["To"],bcc=m["Bcc"],replyTo=m["Reply-To"],subject=m["Subject"],text=b("plain"),htmlBody=b("html"),attach=a,defects=len(m.defects))))';
  const m = JSON.parse(execFileSync('python3', ['-c', py], { input: raw, encoding: 'utf8' }));
  assert.equal(m.defects, 0);
  return m;
};
/** A stand-in for a Google Sheet: rows of cells, with dates read back as dates like Google does. */
const fakeSheet = () => {
  const cells = [], any = new Proxy({}, { get: (_, k) => k === 'setValues' ? v => { cells[0] = v[0].slice(); return any; } : () => any });
  const s = { cells, getSheets: () => [s], getId: () => 'sheet1', getUrl: () => 'https://sheet', getParent: () => s, setSpreadsheetTimeZone() {}, setName: () => s, setFrozenRows() {}, setColumnWidth() {},
    getDataRange: () => ({ getValues: () => cells.map(r => r.map(v => /^\d{4}-\d\d-\d\d$/.test(v) ? new Date(v + 'T07:00:00Z') : v)) }),
    getRange: (row, col, h) => h ? any : { setValue: v => { cells[row - 1][col - 1] = v; } },
    appendRow: r => cells.push(r.slice()) };
  return s;
};
/** A stand-in for a Google Form that records its questions. */
const fakeForm = title => {
  const f = { title, items: [], responses: [], getId: () => title, getEditUrl: () => 'https://forms/' + title, getResponses: () => f.responses,
    createResponse: () => ({ withItemResponse: r => ({ toPrefilledUrl: () => 'https://docs.google.com/forms/d/e/' + encodeURIComponent(title) + '/viewform?entry.1=' + r }) }) };
  for (const k of ['setDescription', 'setConfirmationMessage', 'setProgressBar', 'setAllowResponseEdits', 'setShowLinkToRespondAgain', 'setRequireLogin', 'setPublished']) f[k] = v => { f[k.slice(3)] = v; return f; };
  for (const kind of ['PageBreak', 'SectionHeader', 'Date', 'ParagraphText', 'MultipleChoice', 'Checkbox', 'Text']) f['add' + kind + 'Item'] = () => {
    const it = { kind, createResponse: v => v, createChoice: (v, to) => ({ v, to }) };
    for (const k of ['Title', 'HelpText', 'Required', 'ChoiceValues', 'Choices', 'Validation']) it['set' + k] = v => { it[k] = v; return it; };
    f.items.push(it); return it;
  };
  f.answer = a => f.responses.push({ getItemResponses: () => Object.entries(a).map(([t, x]) => { assert(f.items.some(q => q.Title === t), 'no question: ' + t); return { getItem: () => ({ getTitle: () => t }), getResponse: () => x }; }) });
  return forms[title] = f;
};
const chain = new Proxy({}, { get: () => () => chain });
const env = {
  SpreadsheetApp: { create: () => sheet = fakeSheet(), openById: () => sheet, flush() {}, newDataValidation: () => chain },
  FormApp: { create: fakeForm, openById: id => forms[id], createTextValidation: () => chain, PageNavigationType: { SUBMIT: 'SUBMIT' } },
  Date: FakeDate, console: { log() {} },
  PropertiesService: { getScriptProperties: () => ({
    getProperty: k => store[k] ?? null, setProperty: (k, v) => { store[k] = v; }, deleteProperty: k => { delete store[k]; } }) },
  LockService: { getScriptLock: () => ({ tryLock: () => true, releaseLock() {} }) },
  ScriptApp: { getOAuthToken: () => 'token', getProjectTriggers: () => [], newTrigger: () => ({ timeBased: () => ({ everyMinutes: () => ({ create() {} }) }) }) },
  Utilities: { Charset: { UTF_8: 'utf8' }, getUuid: () => 'x' + ++n, base64Encode: s => Buffer.from(s).toString('base64'),
    base64EncodeWebSafe: s => Buffer.from(s, 'utf8').toString('base64').replace(/\+/g, '-').replace(/\//g, '_'),
    formatDate: d => new Intl.DateTimeFormat('en-CA', { timeZone: 'America/Denver' }).format(d) },
  Gmail: { Users: { Messages: { send: (m, me) => { assert.equal(me, 'me'); if (failSend) throw new Error('mail down'); mails.push(readMail(m.raw)); } } } },
  UrlFetchApp: { fetch: (url, o) => {
    if (url.startsWith('https://gmail.googleapis.com/upload/')) {
      if (failSend) return { getResponseCode: () => 500, getContentText: () => 'mail down' };
      mails.push(readMail(Buffer.from(o.payload).toString('base64').replace(/\+/g, '-').replace(/\//g, '_'))); return { getResponseCode: () => 200 };
    }
    if (url.startsWith(env.TRIP_SHEETS)) {
      const f = path.join(__dirname, '../trip-sheets/output', decodeURIComponent(url.slice(env.TRIP_SHEETS.length)));
      return { getResponseCode: () => sheetFile && fs.existsSync(f) ? 200 : 404, getContent: () => fs.readFileSync(f).subarray(0, 5000) };
    }
    const q = new URL(url).searchParams, since = +q.get('created[gte]'), after = q.get('starting_after');
    let list = sessions.filter(s => s.created >= since);
    if (after) list = list.slice(list.findIndex(s => s.id === after) + 1);
    return { getResponseCode: () => stripeCode, getContentText: () => JSON.stringify(stripeCode === 200
      ? { data: list.slice(0, 100), has_more: list.length > 100 } : { error: { message: 'bad key' } }) };
  } },
};
vm.createContext(env);
for (const f of ['Code.gs', 'Confirmation.gs']) vm.runInContext(fs.readFileSync(path.join(__dirname, f), 'utf8'), env);
const realSheet = env.BOOKINGS_SHEET; env.BOOKINGS_SHEET = ''; // most tests start from a fresh sheet

const reset = (key = 'rk_live_x') => { mails = []; forms = {}; sheet = null; sheetFile = true; sessions = []; failSend = false; stripeCode = 200; now = Date.parse('2027-01-10T18:00:00Z') / 1000; store = { STRIPE_KEY: key, START: String(now - 3600) }; };
const booking = (o = {}) => {
  const trip = o.trip || 'swiss-via-alpina', kind = o.kind || 'deposit', group = o.group || 2, start = o.start || '2027-07-12';
  const t = env.TRIPS[trip] || { price: 1, deposit: 1 };
  return { id: 'cs_' + ++n, created: now, currency: 'usd', payment_status: 'paid', payment_intent: 'pi_' + n,
    amount_total: 100 * group * (kind === 'full' ? t.price : t.deposit), metadata: { trip, kind, group: String(group) },
    client_reference_id: `${trip}_${start}_g${group}`, customer_details: { name: 'alex Morgan', email: 'guest@example.com' }, ...o.raw };
};
const run = () => env.checkBookings();
const cell = (col, v, row = 1) => { const c = env.COLUMNS.indexOf(col); if (v !== undefined) sheet.cells[row][c] = v; return sheet.cells[row][c]; };
/** Sets up the sheet and forms, with row 1 as a real guest's booking. */
const confirmReady = (o = {}, live = true) => {
  env.setUpConfirmations(); if (live) env.confirmationsLive();
  const v = { 'Guest name': 'Alex Morgan', 'Guest email': 'guest@example.com', 'Start date': '2027-07-12', ...o };
  for (const k in v) cell(k, v[k]);
};
const tests = {
  'confirmation: sent once, with the trip sheet, code, huts and all three forms'() {
    confirmReady(); cell('Email', 'Send to guest'); env.checkConfirmations(); env.checkConfirmations();
    assert.equal(mails.length, 1); const m = mails[0], code = cell('App code');
    assert.match(code, /^VA-[A-Z2-9]{6}$/); assert.equal(m.to, 'guest@example.com'); assert.equal(m.bcc, 'zane@contour-expeditions.com');
    assert.equal(m.subject, 'Your trip is confirmed: Via Alpina, July 12, 2027');
    assert.equal(m.attach.length, 1); assert.equal(m.attach[0][0], 'Via Alpina Trip Sheet.pdf'); assert(m.attach[0][2].startsWith('%PDF'));
    const link = encodeURIComponent('Via Alpina, July 12, 2027 (' + code + ')');
    for (const body of [m.text, m.htmlBody]) for (const x of ['Hi Alex,', 'book your flights', code, 'Rotstockhütte, July 12 (booking code SAMPLE-1)', 'Blüemlisalphütte, July 14', '$1,300, charged May 28, 2027', 'by May 13, 2027', 'Share your travel plans (optional)', 'One person can fill in each form', 'App Store (coming soon)', 'Google Play (coming soon)', link, 'mountain rescue']) assert(body.includes(x), x);
    assert.equal(cell('Email'), 'Sent'); assert(cell('What happened').includes(code));
  },
  'confirmation: test mode and test sends never reach the guest'() {
    confirmReady({}, false); cell('Email', 'Send to guest'); env.checkConfirmations();
    env.confirmationsLive(); cell('Email', 'Send test to Zane'); env.checkConfirmations(); env.checkConfirmations();
    assert.equal(mails.length, 2); assert(mails.every(m => m.to === 'zane@contour-expeditions.com' && !m.bcc && m.subject.startsWith('[TEST]')));
    assert.equal(cell('Email'), 'Not sent yet');
  },
  'confirmation: Vajolet, solo, paid in full, close to the start'() {
    confirmReady({ Trip: 'Vajolet Towers, Hut to Hut', Travelers: 1, Paid: 'In full', 'Start date': '2027-01-14', 'App code': '', 'Night 1 booking code': '' });
    cell('Email', 'Send to guest'); env.checkConfirmations(); const t = mails[0].text;
    for (const x of ['Night 1: Rifugio Roda di Vael, January 14\n', 'Paid in full', 'by January 13, 2027', 'Before you go, we', cell('App code')]) assert(t.includes(x), x);
    assert(!/Balance|whole group|Everyone/.test(t)); assert(cell('App code').startsWith('VT-')); assert(mails[0].attach[0][0].startsWith('Vajolet'));
  },
  'confirmation: anything wrong stops it and says why'() {
    for (const [k, v, why] of [['Trip', '', 'trip'], ['Start date', '', 'start date'], ['Start date', '2026-07-12', 'future'], ['Guest email', 'a@b.com, c@d.com', 'email'], ['Travelers', '', 'Travelers'], ['Paid', '', 'Paid'], ['App code', 'x', 'code']]) {
      reset(); confirmReady({ [k]: v }); cell('Email', 'Send to guest'); env.checkConfirmations(); env.checkConfirmations();
      assert.equal(mails.length, 0); assert.equal(cell('Email'), 'Not sent yet'); assert(cell('What happened').startsWith('NOT SENT') && cell('What happened').includes(why), why);
    }
    for (const f of [() => { sheetFile = false; }, () => { failSend = true; }]) {
      reset(); confirmReady(); f(); cell('Email', 'Send to guest'); env.checkConfirmations(); assert.equal(mails.length, 0); assert(cell('What happened').startsWith('NOT SENT'));
    }
  },
  'app badges: real links replace the placeholders, and a store without a link is left out'() {
    env.APP_LINKS.iphone = 'https://apps.apple.com/x'; try { confirmReady(); cell('Email', 'Send to guest'); env.checkConfirmations(); } finally { env.APP_LINKS.iphone = ''; }
    const h = mails[0].htmlBody; assert(h.includes('https://apps.apple.com/x') && h.includes('app-store-badge.png')); assert(!/google-play|coming soon|#app/.test(h));
    for (const f of ['app-store-badge.png', 'google-play-badge.png']) assert(fs.existsSync(path.join(__dirname, '../../assets/img', f)));
  },
  'forms: counted once per traveler, Zane told without the answers'() {
    confirmReady(); cell('Email', 'Send to guest'); env.checkConfirmations(); mails = [];
    const [f, ins, plans] = Object.values(forms), trip = 'Via Alpina, July 12, 2027 (' + cell('App code') + ')', one = 'Traveler 1: full name (as in the passport)', two = one.replace('1', '2');
    f.answer({ 'Your trip': trip, [one]: 'Alex Morgan', 'If you ticked any, please give details': 'secret' }); f.answer({ 'Your trip': trip, [one]: 'alex morgan ' }); f.answer({ 'Your trip': 'no code', [one]: 'X' });
    env.checkConfirmations(); env.checkConfirmations();
    assert.equal(cell('Traveler forms'), '1 of 2'); assert.equal(cell('Insurance'), '0 of 2'); assert.equal(cell('Travel plans'), 'None yet');
    assert.equal(mails.length, 1); assert.equal(mails[0].to, 'zane@contour-expeditions.com'); assert(!mails[0].text.includes('secret'));
    f.answer({ 'Your trip': trip, [one]: 'Alex Morgan', [two]: 'Sam Lee' }); ins.answer({ 'Your trip': trip, 'Who does this policy cover?': 'Alex Morgan\nSam Lee\n' }); plans.answer({ 'Your trip': trip }); env.checkConfirmations();
    assert.equal(cell('Traveler forms'), '2 of 2'); assert.equal(cell('Insurance'), '2 of 2'); assert.equal(cell('Travel plans'), 'Received'); assert.equal(mails.length, 4);
    plans.answer({ 'Your trip': trip }); env.checkConfirmations(); assert.equal(cell('Travel plans'), 'Received 2 times');
  },
  'setup uses the sheet that already exists instead of making another'() {
    env.setUpConfirmations(); const made = sheet; delete store.SHEET_ID; env.BOOKINGS_SHEET = realSheet;
    try { env.setUpConfirmations(); } finally { env.BOOKINGS_SHEET = ''; }
    assert(/^[\w-]{44}$/.test(realSheet)); assert.equal(store.SHEET_ID, realSheet); assert.equal(sheet, made);
  },
  'travel plans: nothing is required'() {
    env.setUpConfirmations(); const q = Object.values(forms)[2].items; assert(q.length > 10); assert(!q.some(x => x.Required));
  },
  'traveler form: every path through the pages asks each traveler to sign'() {
    env.setUpConfirmations(); const q = Object.values(forms)[0].items;
    const walk = (count, minor) => { // answers like a guest would, and lists the pages seen
      const seen = []; let i = 0, n = 1;
      while (i < q.length) {
        let to = null;
        if (q[i].kind === 'PageBreak') seen.push(q[i].Title);
        if (q[i].Choices) {
          const c = q[i].Choices, under = /under 18/.test(q[i].Title); to = (under ? c.find(x => x.v === (minor ? 'Yes' : 'No')) : c[n++ < count ? 0 : 1]).to;
          assert(q[i + 1] === undefined || q[i + 1].kind === 'PageBreak', 'a branching question must end its page'); assert(to, q[i].Title);
        }
        if (to === 'SUBMIT') return seen; i = to ? q.indexOf(to) : i + 1; assert(i >= 0);
      }
      return seen;
    };
    for (const count of [1, 2, 6]) for (const minor of [false, true]) {
      const seen = walk(count, minor);
      assert.equal(seen.filter(x => /signature/.test(x)).length, count); assert.equal(seen.filter(x => /guardian/.test(x)).length, minor ? count : 0); assert.equal(new Set(seen).size, seen.length);
    }
  },
  'a paid website booking is added to the sheet, once it has cleared'() {
    env.setUpConfirmations(); const b = booking({ raw: { payment_status: 'unpaid', customer_details: { name: '=HYPERLINK("x")', email: 'guest@example.com' } } }); sessions = [b]; run(); assert.equal(sheet.cells.length, 2);
    b.payment_status = 'paid'; run(); run(); assert.equal(sheet.cells.length, 3);
    assert.equal(cell('Trip', undefined, 2), 'Swiss Via Alpina, Hut to Hut'); assert.equal(cell('Start date', undefined, 2), '2027-07-12'); assert(cell('Guest name', undefined, 2).startsWith("'="));
  },
  'a problem with the sheet never stops the booking email'() {
    env.setUpConfirmations(); sheet.getDataRange = () => { throw new Error('gone'); }; sessions = [booking()]; run(); run();
    assert.equal(mails.length, 2); assert.equal(mails[0].to, 'guest@example.com'); assert(mails[1].text.includes('by hand'));
  },
  'setting up twice changes nothing; remaking the forms keeps the sheet'() {
    env.setUpConfirmations(); const s = sheet, before = { ...store }; env.setUpConfirmations(); assert.equal(sheet, s); assert.deepEqual(store, before); env.remakeForms(); assert.equal(sheet, s);
    sheet.cells.forEach(row => row.pop()); env.setUpConfirmations(); assert.equal(sheet.cells[0].at(-1), 'Travel plans');
  },
  'trip facts match the trip sheets'() {
    for (const [slug, app] of [['swiss-via-alpina', 'swiss-via-alpina'], ['dolomites-hut-to-hut-vajolet', 'vajolet-loop']]) {
      const trip = JSON.parse(fs.readFileSync(path.join(__dirname, '../../app/src/data/trips', app + '.json'), 'utf8')), c = env.CONFIRM[slug], g = Object.fromEntries(trip.glance);
      const over = trip.days.map(d => (Object.fromEntries(d.stats).Overnight || '').split(',')[0]).filter(Boolean);
      assert.deepEqual([...c.nights], over); assert(c.facts.find(f => f[0] === 'Walking')[1].startsWith(g.Distance), g.Distance);
      assert(fs.existsSync(path.join(__dirname, '../trip-sheets/output', c.sheet)));
    }
  },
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
    assert.equal(m.to, 'guest@example.com'); assert.equal(m.bcc, 'zane@contour-expeditions.com'); assert.equal(m.replyTo, 'bookings@contour-expeditions.com'); assert.equal(m.from_, 'Zane at Contour Expeditions <bookings@contour-expeditions.com>');
    assert.equal(m.subject, 'We\u2019ve received your deposit: Via Alpina, July 12, 2027');
    for (const body of [m.text, m.htmlBody]) for (const x of ['Hi Alex,', 'Thank you for booking the 4-Day Via Alpina Trek. We have your deposit', 'Swiss Via Alpina, Hut to Hut (4 days / 3 nights)', 'July 12, 2027 to July 15, 2027', '$400 paid', '$1,300, charged May 28, 2027', 'April 13, 2027', '3 business days', 'charged to your card. 45 days before', 'remaining $1,300 to the same method of payment used today']) assert(body.includes(x), x);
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
  sessions = [booking(), bank, booking({ trip: 'dolomites-hut-to-hut-vajolet' }), booking({ kind: 'full', start: '2027-02-12' })]; run();
  ['via-alpina-deposit', 'via-alpina-bank-clearing', 'vajolet-deposit', 'via-alpina-full'].forEach((f, i) => fs.writeFileSync(path.join(out, f + '.html'), mails[i].htmlBody));
}
if (out) {
  reset(); confirmReady({ 'App code': 'VA-7KQ4MX', 'Night 1 booking code': '', 'Night 2 booking code': '', 'Night 3 booking code': '' }); cell('Email', 'Send to guest'); env.checkConfirmations();
  fs.writeFileSync(path.join(out, 'confirmation-via-alpina.html'), mails[0].htmlBody);
  const e = x => env.esc(x || ''), box = '<div class="b"></div>';
  Object.values(forms).forEach((f, i) => fs.writeFileSync(path.join(out, ['form-traveler', 'form-insurance', 'form-plans'][i] + '.html'),
    '<meta charset="utf-8"><style>body{background:#eef0f1;font:15px/1.5 Arial;margin:0;padding:24px}.c{background:#fff;max-width:640px;margin:0 auto 12px;padding:18px 24px;border-radius:8px;white-space:pre-line}.p{border-top:8px solid #c8553d;margin-top:28px}.t{font-weight:600}.h{color:#5b6368;font-size:13px}.b{border-bottom:1px solid #aaa;height:24px;width:60%}i{color:#c8553d}</style>' +
    `<div class="c p"><div class="t" style="font-size:24px">${e(f.title)}</div>${e(f.Description)}</div>` + f.items.slice(0, f.items.findIndex(q => q.Title === 'Traveler 3: details') >>> 0).map((q, j) => `<div class="c${q.kind === 'PageBreak' ? ' p' : ''}"><div class="t">${e(q.Title)}${q.Required ? ' <i>*</i>' : ''}</div><div class="h">${e(q.HelpText)}</div>` +
    (q.kind === 'PageBreak' || q.kind === 'SectionHeader' ? '' : j === 0 ? 'Via Alpina, July 12, 2027 (VA-7KQ4MX)' : (q.ChoiceValues || (q.Choices || []).map(c => c.v)).map(c => (q.kind === 'Checkbox' ? '☐ ' : '○ ') + e(c)).join('<br>') || box) + '</div>').join('')));
}
process.exit(bad ? 1 : 0);
