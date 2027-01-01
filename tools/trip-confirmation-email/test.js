// Tests Code.gs with made-up bookings. No Stripe, Google or email access needed.
// Run: node tools/trip-confirmation-email/test.js [folder for HTML previews]
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
const { execFileSync } = require('child_process');

const DAY = 86400;
const SITE_LIST = JSON.parse(fs.readFileSync(path.join(__dirname, '../../assets/data/trips.json'), 'utf8')).trips; // what the website publishes
let list, listDown; // the website's list in the test being run, and an error code or 'offline'
let now = Date.parse('2027-01-10T18:00:00Z') / 1000;
let n = 0, mails, store, sessions, failSend, stripeCode, sheet, forms, sheetFile, drafts;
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
  const s = { cells, getMaxRows: () => 500, cols: 16, getMaxColumns: () => s.cols, insertColumnAfter: () => { s.cols++; }, getSheets: () => [s], getId: () => 'sheet1', getUrl: () => 'https://sheet', getParent: () => s, setSpreadsheetTimeZone() {}, setName: () => s, setFrozenRows() {}, setColumnWidth() {}, setConditionalFormatRules() {},
    getDataRange: () => ({ getValues: () => cells.map(r => r.map(v => /^\d{4}-\d\d-\d\d$/.test(v) ? new Date(v + 'T07:00:00Z') : v)) }),
    getRange: (row, col, h) => { assert(col <= s.getMaxColumns(), 'outside the sheet'); return h ? any : { setValue: v => { 
      if (row > 1 && cells[0][col - 1] === 'Trip' && s.menu) assert(s.menu.includes(v), 'the sheet refuses a name not in its list: ' + v); // like Google does
      cells[row - 1][col - 1] = v; } }; },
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
    it.getTitle = () => it.Title; it.getHelpText = () => it.HelpText; it.asSectionHeaderItem = () => it;
    f.items.push(it); return it;
  };
  f.getItems = kind => f.items.filter(q => q.kind === kind);
  f.answer = a => f.responses.push({ getItemResponses: () => Object.entries(a).map(([t, x]) => { assert(f.items.some(q => q.Title === t), 'no question: ' + t); return { getItem: () => ({ getTitle: () => t }), getResponse: () => x }; }) });
  return forms[title] = f;
};
const chain = new Proxy({}, { get: () => () => chain });
const env = {
  SpreadsheetApp: { create: (name, rows, cols) => { sheet = fakeSheet(); sheet.cols = cols; return sheet; }, openById: () => sheet, flush() {}, newDataValidation: () => ({ requireValueInList: v => { if (sheet && !v.includes('Sent') && !v.includes('Deposit')) sheet.menu = [...v]; return chain; } }), newConditionalFormatRule: () => chain },
  FormApp: { create: fakeForm, openById: id => forms[id], createTextValidation: () => chain, PageNavigationType: { SUBMIT: 'SUBMIT' }, ItemType: { SECTION_HEADER: 'SectionHeader' } },
  Date: FakeDate, console: { log() {} },
  PropertiesService: { getScriptProperties: () => ({
    getProperties: () => ({ ...store }), getProperty: k => store[k] ?? null, setProperty: (k, v) => { store[k] = v; }, deleteProperty: k => { delete store[k]; } }) },
  LockService: { getScriptLock: () => ({ tryLock: () => true, releaseLock() {} }) },
  ScriptApp: { getOAuthToken: () => 'token', getProjectTriggers: () => [], newTrigger: () => ({ timeBased: () => ({ everyMinutes: () => ({ create() {} }) }) }) },
  Utilities: { Charset: { UTF_8: 'utf8' }, DigestAlgorithm: { SHA_256: 'sha256' }, computeDigest: (a, s) => require('crypto').createHash(a).update(s, 'utf8').digest(), getUuid: () => 'x' + ++n, base64Encode: s => Buffer.from(s).toString('base64'),
    base64EncodeWebSafe: s => Buffer.from(s, 'utf8').toString('base64').replace(/\+/g, '-').replace(/\//g, '_'),
    formatDate: d => new Intl.DateTimeFormat('en-CA', { timeZone: 'America/Denver' }).format(d) },
  Gmail: { Users: { Drafts: { get: (me, id) => { if (failSend) throw new Error('Gmail is down'); if (!drafts[id]) throw new Error('Requested entity was not found.'); return drafts[id]; } }, Messages: { send: (m, me) => { assert.equal(me, 'me'); if (failSend) throw new Error('mail down'); mails.push(readMail(m.raw)); } } } },
  UrlFetchApp: { fetch: (url, o) => {
    if (url.startsWith('https://gmail.googleapis.com/upload/')) {
      if (failSend) return { getResponseCode: () => 500, getContentText: () => 'mail down' };
      const m = readMail(Buffer.from(o.payload).toString('base64').replace(/\+/g, '-').replace(/\//g, '_')), id = 'r-' + ++n;
      if (url.includes('/me/drafts?')) drafts[id] = m; else mails.push(m);
      return { getResponseCode: () => 200, getContentText: () => JSON.stringify({ id }) };
    }
    if (url.startsWith(env.TRIP_SHEETS)) {
      const f = path.join(__dirname, '../trip-sheets/output', decodeURIComponent(url.slice(env.TRIP_SHEETS.length)));
      return { getResponseCode: () => sheetFile && fs.existsSync(f) ? 200 : 404, getContent: () => fs.readFileSync(f).subarray(0, 5000) };
    }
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
const realSheet = env.BOOKINGS_SHEET; env.BOOKINGS_SHEET = ''; // most tests start from a fresh sheet

let codeStatus = 200; // Stripe's answer when a discount code is looked up
const withCode = (b, percent) => ({ ...b, percent, discounts: [{ promotion_code: 'promo_1' }] });
const reset = (key = 'rk_live_x') => { mails = []; drafts = {}; forms = {}; sheet = null; sheetFile = true; sessions = []; failSend = false; stripeCode = 200; now = Date.parse('2027-01-10T18:00:00Z') / 1000; store = { STRIPE_KEY: key, START: String(now - 3600) }; list = JSON.parse(JSON.stringify(SITE_LIST)); listDown = 0; env.TRIPS = list; };
const booking = (o = {}) => {
  const trip = o.trip || 'swiss-via-alpina', kind = o.kind || 'deposit', group = o.group || 2, start = o.start || '2027-07-12';
  const t = env.TRIPS[trip] || { price: 1, deposit: 1 };
  return { id: 'cs_' + ++n, created: now, currency: 'usd', payment_status: 'paid', payment_intent: 'pi_' + n,
    amount_total: 100 * group * (kind === 'full' ? t.price : t.deposit), amount_subtotal: 100 * group * (kind === 'full' ? t.price : t.deposit), metadata: { trip, kind, group: String(group) },
    client_reference_id: `${trip}_${start}_g${group}`, customer_details: { name: 'alex Morgan', email: 'guest@example.com' }, ...o.raw };
};
const run = () => env.checkConfirmations();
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
    assert.equal(cell('Email'), 'Test sent');
  },
  'confirmation: Vajolet, solo, paid in full, close to the start'() {
    confirmReady({ Trip: 'Vajolet Towers, Hut to Hut', 'Trip ID': '', Travelers: 1, Paid: 'In full', 'Start date': '2027-01-14', 'App code': '', 'Night 1 booking code': '' });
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
  'a guest who has the email stays marked as sent after a test or a failed resend'() {
    confirmReady(); cell('Email', 'Send to guest'); run(); const first = cell('What happened');
    for (let i = 0; i < 2; i++) { cell('Email', 'Send test to Zane'); run(); assert.equal(cell('Email'), 'Sent'); assert(cell('What happened').startsWith(first + '\nLatest: Test sent')); }
    failSend = true; cell('Email', 'Send to guest'); run(); assert.equal(cell('Email'), 'Sent'); assert(cell('What happened').startsWith(first + '\nLatest: NOT SENT')); assert.equal(mails.length, 3);
  },
  'waiver: new wording goes into the same form, once; a changed heading is left for remakeForms'() {
    env.setUpConfirmations(); run(); assert.equal(mails.length, 0); // a new form already has the latest wording
    const f = Object.values(forms)[0], part = t => f.items.find(q => q.Title.startsWith(t)), link = store.FORM_TRAVELER_URL, count = f.items.length;
    const latest = part('1. ').HelpText; assert(latest.includes('on self-guided trips')); assert(!JSON.stringify(f.items).match(/unguided/i));
    part('1. ').HelpText = latest.replace('self-guided', 'unguided'); delete store.WAIVER_VERSION; // the form as it was installed on 2026-12-29
    run(); run(); assert.equal(part('1. ').HelpText, latest); assert.equal(mails.length, 1); assert.equal(mails[0].to, env.OWNER);
    assert.equal(store.FORM_TRAVELER_URL, link); assert.equal(Object.keys(forms).length, 3); assert.equal(f.items.length, count);
    part('1. ').HelpText = 'old'; part('2. ').Title = 'Something else'; delete store.WAIVER_VERSION; run(); run();
    assert.equal(part('1. ').HelpText, 'old'); assert.equal(mails.length, 2); assert(mails[1].subject.includes('by hand'));
  },
  'every status has one color'() {
    const all = env.COLORS.flatMap(c => [...c[1]]); assert.equal(new Set(all).size, all.length);
    for (const s of ['WAITING', 'SEND_TEST', 'SEND_GUEST', 'MAKE_DRAFT', 'DRAFT', 'SENDING', 'TESTED', 'SENT']) assert(all.includes(env[s]), s);
  },
  'draft: waits in Gmail for Zane, who edits and sends it'() {
    confirmReady(); cell('Email', 'Make a Gmail draft'); run(); run();
    assert.equal(mails.length, 0); assert.equal(Object.keys(drafts).length, 1); const [id, m] = Object.entries(drafts)[0];
    assert.equal(m.to, 'guest@example.com'); assert.equal(m.bcc, 'zane@contour-expeditions.com'); assert.equal(m.from_, 'Zane at Contour Expeditions <bookings@contour-expeditions.com>'); assert(!m.subject.includes('TEST')); assert.equal(m.attach.length, 1); assert(m.htmlBody.includes(cell('App code')));
    assert.equal(cell('Email'), 'Draft ready'); failSend = true; run(); assert.equal(cell('Email'), 'Draft ready'); failSend = false;
    for (const again of ['Send to guest', 'Make a Gmail draft']) { cell('Email', again); run(); assert.equal(mails.length, 0); assert.equal(Object.keys(drafts).length, 1); assert(cell('What happened').includes('already a draft')); assert.equal(cell('Email'), 'Draft ready'); }
    delete drafts[id]; run(); assert.equal(cell('Email'), 'Sent'); assert(cell('What happened').includes('If you deleted it'));
    run(); assert.equal(cell('Traveler forms'), '0 of 2'); assert.equal(mails.length, 0);
  },
  'draft: in test mode it is addressed to Zane'() {
    confirmReady({}, false); cell('Email', 'Make a Gmail draft'); run(); const [id, m] = Object.entries(drafts)[0];
    assert.equal(m.to, 'zane@contour-expeditions.com'); assert(!m.bcc); assert(m.subject.startsWith('[TEST]')); assert(cell('What happened').includes('test mode'));
    delete drafts[id]; run(); assert.equal(cell('Email'), 'Test sent'); assert(cell('What happened').includes('NOT emailed')); assert.equal(mails.length, 0);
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
  'a paid website booking is added to the sheet once it has cleared, and only once'() {
    env.setUpConfirmations(); const b = booking({ raw: { payment_status: 'unpaid', customer_details: { name: '=HYPERLINK("x")', email: 'guest@example.com' } } }); sessions = [b]; run(); assert.equal(sheet.cells.length, 2);
    b.payment_status = 'paid'; run(); run(); assert.equal(sheet.cells.length, 3); assert.equal(mails.length, 0);
    assert.equal(cell('Trip', undefined, 2), 'Swiss Via Alpina, Best of the Bernese Oberland'); assert.equal(cell('Start date', undefined, 2), '2027-07-12'); assert.equal(cell('Paid', undefined, 2), 'Deposit');
    assert.equal(cell('Email', undefined, 2), 'Not sent yet'); assert(cell('Guest name', undefined, 2).startsWith("'=")); assert.match(cell('App code', undefined, 2), /^VA-/); assert(!cell('What happened', undefined, 2).includes('TEST'));
    sessions = [booking({ trip: 'dolomites-hut-to-hut-vajolet', kind: 'full', group: 3 }), ...sessions]; run();
    assert.equal(sheet.cells.length, 4); assert.equal(cell('Paid', undefined, 3), 'In full'); assert.equal(cell('Travelers', undefined, 3), '3'); assert.match(cell('App code', undefined, 3), /^VT-/);
  },
  'discount code: noted in the sheet, and the confirmation has the lower balance'() {
    env.setUpConfirmations(); sessions = [withCode(booking(), 10), withCode(booking(), 80)]; run();
    assert.equal(cell('Discount', undefined, 2), '10%'); assert.equal(sheet.cells.length, 3);
    for (const v of ['10%', '10', 10, 0.1]) {
      reset(); confirmReady({ Discount: v }); cell('Email', 'Send to guest'); run();
      for (const x of ['$1,130, charged May 28, 2027', '10% off the trip price, already taken off the balance above']) assert(mails[0].text.includes(x), x + ' for ' + v);
    }
    reset(); confirmReady({ Discount: 0.1, Paid: 'In full' }); cell('Email', 'Send to guest'); run(); assert(mails[0].text.includes('Discount: 10% off the trip price\n'));
    for (const v of ['ten', '80%', '$100', 1.5]) { reset(); confirmReady({ Discount: v }); cell('Email', 'Send to guest'); run(); assert.equal(mails.length, 0); assert(cell('What happened').includes('Discount must be'), v); }
  },
  'website bookings that are odd, old or not trips are left out; test payments are marked'() {
    env.setUpConfirmations(); store.STRIPE_KEY = 'rk_test_x';
    sessions = [booking({ raw: { client_reference_id: null } }), booking({ raw: { amount_total: 100 } }), booking({ trip: 'other' }), booking({ raw: { metadata: {} } }), booking({ raw: { created: now - 2 * DAY } }), booking()]; run();
    assert.equal(sheet.cells.length, 3); assert(cell('What happened', undefined, 2).startsWith('From a TEST payment'));
  },
  'without a Stripe key, or when Stripe is down, confirmations still go out'() {
    confirmReady(); delete store.STRIPE_KEY; sessions = [booking()]; cell('Email', 'Send to guest'); run(); assert.equal(mails.length, 1); assert.equal(sheet.cells.length, 2);
    reset(); confirmReady(); stripeCode = 401; cell('Email', 'Send to guest'); assert.throws(run, /bad key/); assert.equal(mails.length, 1); assert.equal(cell('Email'), 'Sent');
    stripeCode = 200; const add = sheet.appendRow; sheet.appendRow = () => { throw new Error('gone'); }; sessions = [booking()]; assert.throws(run, /gone/); sheet.appendRow = add; run(); run(); assert.equal(sheet.cells.length, 3);
  },
  'setting up twice changes nothing; remaking the forms keeps the sheet'() {
    env.setUpConfirmations(); const s = sheet, before = { ...store }; env.setUpConfirmations(); assert.equal(sheet, s); assert.deepEqual(store, before); env.remakeForms(); assert.equal(sheet, s);
    sheet.cells.forEach(row => row.pop()); env.setUpConfirmations(); assert.equal(sheet.cells[0].at(-1), 'Discount');
  },
  'every title in the email has its image'() {
    confirmReady(); cell('Email', 'Send to guest'); run(); const h = mails[0].htmlBody, titles = h.match(/<h[12][^>]*>.*?<\/h[12]>/g); assert.equal(titles.length, 5);
    for (const t of titles) assert(fs.existsSync(path.join(__dirname, '../..', /assets\/img\/email\/[a-z-]+\.png/.exec(t)[0])), t);
  },
  'trip facts match the trip sheets'() {
    for (const [slug, app] of [['swiss-via-alpina', 'swiss-via-alpina'], ['dolomites-hut-to-hut-vajolet', 'vajolet-loop']]) {
      const trip = JSON.parse(fs.readFileSync(path.join(__dirname, '../../app/src/data/trips', app + '.json'), 'utf8')), c = SITE_LIST[slug], g = Object.fromEntries(trip.glance);
      const over = trip.days.map(d => (Object.fromEntries(d.stats).Overnight || '').split(',')[0]).filter(Boolean);
      assert.deepEqual([...c.nights], over); assert(c.facts.find(f => f[0] === 'Walking')[1].startsWith(g.Distance), g.Distance);
      assert(fs.existsSync(path.join(__dirname, '../trip-sheets/output', c.sheet)));
    }
  },
  'prices match the website'() {
    const py = 'import sys,json;sys.path.insert(0,sys.argv[1]);from payments import PAYMENTS;print(json.dumps({k:[v["price"],v["deposit"],v["balance"],v["balance_days"]] for k,v in PAYMENTS.items()}))';
    const site = JSON.parse(execFileSync('python3', ['-c', py, path.join(__dirname, '../site-builder')], { encoding: 'utf8' }));
    const here = Object.fromEntries(Object.entries(env.TRIPS).filter(([k]) => site[k]).map(([k, t]) => [k, [t.price, t.deposit, t.price - t.deposit, env.BALANCE_DAYS]]));
    assert.deepStrictEqual(JSON.parse(JSON.stringify(here)), site);
  },
  'shared code and trip details match the booking email script'() {
    const booking = {}; vm.createContext(booking); vm.runInContext(fs.readFileSync(path.join(__dirname, '../booking-email/Code.gs'), 'utf8'), booking);
    for (const f of ['loadTrips', 'checkTrips', 'signature', 'titleImage', 'readBooking', 'stripeSessions', 'isTestKey', 'money', 'esc', 'firstName', 'isDate', 'addDays', 'longDate']) assert.equal(String(env[f]), String(booking[f]), f);
    for (const v of ['SENDER', 'OWNER', 'PHONE', 'SITE', 'BALANCE_DAYS', 'TRIP_LIST', 'TITLES']) assert.equal(JSON.stringify(env[v]), JSON.stringify(booking[v]), v);
  },
  'a renamed trip: rows, the Trip list and the email all get the new name'() {
    confirmReady(); run(); assert.equal(cell('Trip ID'), 'swiss-via-alpina');
    list['swiss-via-alpina'].name = 'New Name'; cell('Email', 'Send to guest'); run();
    assert.equal(cell('Trip'), 'New Name'); assert.deepEqual(sheet.menu, ['Vajolet Towers, Hut to Hut', 'New Name'].sort((a, b) => Object.values(list).findIndex(t => t.name === a) - Object.values(list).findIndex(t => t.name === b)));
    assert.equal(mails.length, 1); assert(mails[0].text.includes('Trip: New Name (4 days')); assert.equal(cell('Email'), 'Sent');
  },
  'older rows: no Trip ID column yet, or an old name with its ID typed in'() {
    confirmReady({ Trip: 'Swiss Via Alpina, Hut to Hut', 'Trip ID': 'swiss-via-alpina' }); cell('Email', 'Send test to Zane'); run();
    assert.equal(cell('Trip'), 'Swiss Via Alpina, Best of the Bernese Oberland'); assert.equal(mails.length, 1);
    reset(); confirmReady(); const c = env.COLUMNS.indexOf('Trip ID'); for (const r of sheet.cells) r.length = c; sheet.cols = c; run();
    assert.equal(sheet.cells[0][c], 'Trip ID'); assert.equal(cell('Trip ID'), 'swiss-via-alpina'); assert.equal(cell('Trip'), 'Swiss Via Alpina, Best of the Bernese Oberland');
  },
  'choosing another trip in the sheet changes the ID; clearing it clears the ID'() {
    confirmReady(); run(); cell('Trip', 'Vajolet Towers, Hut to Hut'); run(); assert.equal(cell('Trip ID'), 'dolomites-hut-to-hut-vajolet'); assert.equal(cell('Trip'), 'Vajolet Towers, Hut to Hut');
    cell('Trip', ''); run(); assert.equal(cell('Trip ID'), '');
  },
  'two trips that swap names keep their own bookings'() {
    confirmReady(); run(); const a = list['swiss-via-alpina'], b = list['dolomites-hut-to-hut-vajolet']; [a.name, b.name] = [b.name, a.name]; run(); run();
    assert.equal(cell('Trip ID'), 'swiss-via-alpina'); assert.equal(cell('Trip'), a.name);
  },
  'a new trip with more nights gets its own booking code columns'() {
    const n = ['A', 'B', 'C', 'D', 'E']; list.long = { ...list['swiss-via-alpina'], name: 'Long One', short: 'Long', code: 'LO', nights: n, days: 6, meals: 'Breakfast' }; env.TRIPS = list;
    confirmReady({ Trip: 'Long One', 'Trip ID': '', 'App code': '' }); run(); const c = sheet.cells[0].indexOf('Night 5 booking code'); assert(c > 0); sheet.cells[1][c] = '007';
    cell('Email', 'Send to guest'); run(); for (const x of ['Night 5: E, July 16 (booking code 007)', 'Night 4: D, July 15\n', 'Meals: Breakfast\n', '6 days / 5 nights']) assert(mails[0].text.includes(x), x); assert(cell('App code').startsWith('LO-'));
  },
  'website down: the last good copy is used; with no copy nothing is sent until it is back'() {
    confirmReady(); listDown = 500; cell('Email', 'Send to guest'); run(); assert.equal(mails.length, 1); assert(mails[0].text.includes('Rotstockhütte'));
    reset(); confirmReady(); for (const k in store) if (k.startsWith('trip_')) delete store[k];
    listDown = 'offline'; cell('Email', 'Send to guest'); assert.throws(run, /no emails were sent/); assert.equal(mails.length, 0); assert.equal(cell('Email'), 'Send to guest');
    listDown = 0; run(); run(); assert.equal(mails.length, 1);
  },
  'names'() {
    const f = env.firstName;
    assert.deepEqual([f('zoë Li'), f("O'Neil X"), f('<b>x</b>'), f('evil.com hi'), f(''), f(null)], ['Zoë', "O'Neil", '', '', '', '']);
  },
};
let bad = 0;
for (const [name, fn] of Object.entries(tests)) {
  reset();
  try { fn(); console.log('pass  ' + name); } catch (e) { bad++; console.log('FAIL  ' + name + '\n      ' + e.message); }
}
const out = process.argv[2];
if (out) {
  fs.mkdirSync(out, { recursive: true }); reset(); confirmReady({ 'App code': 'VA-7KQ4MX', 'Night 1 booking code': '', 'Night 2 booking code': '', 'Night 3 booking code': '' }); cell('Email', 'Send to guest'); env.checkConfirmations();
  fs.writeFileSync(path.join(out, 'confirmation-via-alpina.html'), mails[0].htmlBody);
  const e = x => env.esc(x || ''), box = '<div class="b"></div>';
  Object.values(forms).forEach((f, i) => fs.writeFileSync(path.join(out, ['form-traveler', 'form-insurance', 'form-plans'][i] + '.html'),
    '<meta charset="utf-8"><style>body{background:#eef0f1;font:15px/1.5 Arial;margin:0;padding:24px}.c{background:#fff;max-width:640px;margin:0 auto 12px;padding:18px 24px;border-radius:8px;white-space:pre-line}.p{border-top:8px solid #c8553d;margin-top:28px}.t{font-weight:600}.h{color:#5b6368;font-size:13px}.b{border-bottom:1px solid #aaa;height:24px;width:60%}i{color:#c8553d}</style>' +
    `<div class="c p"><div class="t" style="font-size:24px">${e(f.title)}</div>${e(f.Description)}</div>` + f.items.slice(0, f.items.findIndex(q => q.Title === 'Traveler 3: details') >>> 0).map((q, j) => `<div class="c${q.kind === 'PageBreak' ? ' p' : ''}"><div class="t">${e(q.Title)}${q.Required ? ' <i>*</i>' : ''}</div><div class="h">${e(q.HelpText)}</div>` +
    (q.kind === 'PageBreak' || q.kind === 'SectionHeader' ? '' : j === 0 ? 'Via Alpina, July 12, 2027 (VA-7KQ4MX)' : (q.ChoiceValues || (q.Choices || []).map(c => c.v)).map(c => (q.kind === 'Checkbox' ? '☐ ' : '○ ') + e(c)).join('<br>') || box) + '</div>').join('')));
}
process.exit(bad ? 1 : 0);
