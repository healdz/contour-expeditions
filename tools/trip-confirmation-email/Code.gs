/**
 * Contour Expeditions: trip confirmation email, sent once every night of a trip is booked.
 *
 * Works from the Google Sheet "Contour Expeditions: guest bookings" (BOOKINGS_SHEET). Each booking is a row.
 * Paid website bookings are added by themselves when STRIPE_KEY is set; others are typed in. When the huts are booked, Zane or Claude
 * sets the row's "Email" to "Send to guest", and this script sends it within 5 minutes: trip details, trip sheet (PDF),
 * app code, and links to three Google Forms (traveler form with the waiver, travel insurance, travel plans).
 * "Make a Gmail draft" puts the same email in OWNER's Gmail Drafts instead, to edit and send by hand.
 *
 * Until confirmationsLive is run, every confirmation goes to OWNER only. Run it when the waiver has been approved.
 * Trip names, prices, huts and trip sheets come from the website at every check (loadTrips). A row is tied to its trip by the
 * fixed ID in its "Trip ID" column, which the script fills in, so a trip can be renamed without losing its bookings (syncTrips).
 * This is its own Google project, separate from the first booking email (tools/booking-email), which it doesn't touch.
 * This file is in a public repo: no guest details or keys here. The optional Stripe key goes in Project Settings > Script Properties as
 * STRIPE_KEY and only needs "Checkout Sessions: Read". Setup steps: README.md.
 */

var SENDER = 'bookings@contour-expeditions.com'; // guests see and reply to this one; must be under "Send mail as" in Gmail
// Gets the copies, the alerts and the test emails. Must be the account's main address: Gmail keeps mail you send
// to your own alias (like info@) out of the inbox, so an alert would only show in Sent.
var OWNER = 'zane@contour-expeditions.com';
var PHONE = '+1 (970) 279-3439';
var SITE = 'https://contour-expeditions.com';
var INSTAGRAM = 'https://www.instagram.com/contourexpeditions/';
var FACEBOOK = 'https://www.facebook.com/profile.php?id=61598448144455';
var LINKEDIN = 'https://www.linkedin.com/company/contourexpeditions/';
var LOOK_BACK_DAYS = 21; // how far back to look for paid website bookings; long enough for a slow bank payment to clear
var BALANCE_DAYS = 45;
var STRIPE_VERSION = '2026-09-30.endive'; // older versions leave the discount code out of the checkout
var MAX_DISCOUNT = 50; // percent; the same as in the booking email

// Every trip's name, price, huts and trip sheet, by its fixed ID. Comes from the website (loadTrips), which makes the list from its own
// trip data: tools/site-builder/trip_emails.py. Never type trips in here.
var TRIP_LIST = SITE + '/assets/data/trips.json';
var TRIPS = {};

// Fill these in when the app is published. While both are empty, the email says the download link will follow,
// and both store badges go to the app section of the website, like the placeholder badges there.
var APP_LINKS = { iphone: '', android: '' };

// The bookings sheet, private to Zane's two Google accounts. If this is empty, setUpConfirmations makes a new sheet.
var BOOKINGS_SHEET = '1_HgJkTmJBOzqpWmh5PU3DhRGPj0Zg6sEHa-_GHJkSqY';

var TRIP_SHEETS = 'https://raw.githubusercontent.com/healdz/contour-expeditions/main/tools/trip-sheets/output/'; // always the latest version
var FORMS_DUE_DAYS = 60; // forms are due this many days before the start, or a week after the email if that is later
var MAX_TRAVELERS = 6;   // how many people one traveler form can hold; bigger groups send it twice

var COLUMNS = ['Email', 'Guest name', 'Guest email', 'Trip', 'Start date', 'Travelers', 'Paid', 'Night 1 booking code', 'Night 2 booking code',
  'Night 3 booking code', 'App code', 'What happened', 'Traveler forms', 'Insurance', 'Travel plans', 'Trip ID', 'Discount'];
var FORMS = ['TRAVELER', 'INSURANCE', 'PLANS'];
var WAITING = 'Not sent yet', SEND_TEST = 'Send test to Zane', SEND_GUEST = 'Send to guest', MAKE_DRAFT = 'Make a Gmail draft', DRAFT = 'Draft ready', SENDING = 'Sending', TESTED = 'Test sent', SENT = 'Sent';
// Row colors in the sheet, by Email: not sent, in progress or testing, sent. Each new status needs a color and a place in the Email list (makeSheet).
var COLORS = [['#f9dcd9', [WAITING, '']], ['#fff4cc', [SEND_TEST, MAKE_DRAFT, SEND_GUEST, SENDING, DRAFT, TESTED]], ['#dcf0de', [SENT]]];

/* ---------- Run these from the editor ---------- */

/** Run once. Connects the bookings sheet, makes the three forms, and starts the 5-minute check. Safe to run again. */
function setUpConfirmations() {
  var props = PropertiesService.getScriptProperties();
  loadTrips(props);
  if (!props.getProperty('SHEET_ID')) props.setProperty('SHEET_ID', BOOKINGS_SHEET || makeSheet().getId());
  addMissingColumns(bookingsSheet(props));
  if (!props.getProperty('START')) props.setProperty('START', String(nowSeconds()));
  if (!props.getProperty('FORM_TRAVELER')) { makeForm(props, 'TRAVELER', travelerForm()); props.setProperty('WAIVER_VERSION', waiverVersion()); }
  if (!props.getProperty('FORM_INSURANCE')) makeForm(props, 'INSURANCE', insuranceForm());
  if (!props.getProperty('FORM_PLANS')) makeForm(props, 'PLANS', plansForm());
  confirmationsOff();
  ScriptApp.newTrigger('checkConfirmations').timeBased().everyMinutes(5).create();
  var key = props.getProperty('STRIPE_KEY');
  if (key) stripeSessions(key, nowSeconds() - 3600); // stops here with Stripe's message if the key doesn't work
  console.log(key ? 'Paid website bookings are added to the sheet.' : 'No STRIPE_KEY: add website bookings to the sheet by hand.');
  console.log('Bookings sheet: ' + bookingsSheet(props).getParent().getUrl());
  FORMS.forEach(function (f) { console.log(f + ' form: ' + props.getProperty('FORM_' + f + '_URL')); });
}

/** Run when the waiver is approved and you're ready for real guests. Until then every confirmation goes to OWNER. */
function confirmationsLive() { PropertiesService.getScriptProperties().setProperty('CONFIRM_LIVE', 'yes'); }

/** Stops the 5-minute check, so no confirmations are sent. Run setUpConfirmations to start again. */
function confirmationsOff() {
  ScriptApp.getProjectTriggers().forEach(function (t) {
    if (t.getHandlerFunction() === 'checkConfirmations') ScriptApp.deleteTrigger(t);
  });
}

/** Run after the form or waiver wording changes here. Makes new forms; the old ones keep their answers but are no longer counted. */
function remakeForms() {
  var props = PropertiesService.getScriptProperties();
  FORMS.forEach(function (f) { props.deleteProperty('FORM_' + f); });
  setUpConfirmations();
}

/* ---------- The 5-minute check ---------- */

function checkConfirmations() {
  var lock = LockService.getScriptLock();
  if (!lock.tryLock(20000)) return;
  try {
    var props = PropertiesService.getScriptProperties(), sheet = bookingsSheet(props);
    loadTrips(props);
    addMissingColumns(sheet);
    var rows = readRows(sheet);
    syncTrips(sheet, rows, props);
    rows.forEach(function (row) {
      if (row.Email === SEND_TEST || row.Email === SEND_GUEST || row.Email === MAKE_DRAFT) sendConfirmation(sheet, row, props);
      else if (row.Email === DRAFT) checkDraft(sheet, row, props);
    });
    countForms(sheet, rows, props);
    updateWaiver(props);
    addWebsiteBookings(sheet, props); // last, so that a problem with Stripe never holds up an email
  } finally {
    lock.releaseLock();
  }
}

/** Sends one row's email, or makes the draft. The row is marked first, so a crash halfway can never send it twice. */
function sendConfirmation(sheet, row, props) {
  var toGuest = row.Email === SEND_GUEST, draft = row.Email === MAKE_DRAFT, live = props.getProperty('CONFIRM_LIVE') === 'yes', when = longDate(todayIso());
  // A guest who already has the email stays "Sent" after another test or a failed resend, with the first message kept.
  var before = (/^(Sent to the guest|The draft left Gmail Drafts)[^\n]*/.exec(row['What happened']) || [''])[0], hasDraft = false;
  var finish = function (status, message) {
    write(sheet, row, 'Email', before ? SENT : status);
    write(sheet, row, 'What happened', (before ? before + '\nLatest: ' : '') + message);
  };
  try {
    write(sheet, row, 'Email', SENDING);
    var b = readRow(row);
    if (!row['App code']) write(sheet, row, 'App code', b.code = newCode(b.trip.code));
    hasDraft = (draft || toGuest) && draftExists(props, b.code);
    if (hasDraft) throw new Error('There is already a draft for this guest in Gmail. Send it or delete it first.');
    SpreadsheetApp.flush();
    var mail = buildConfirmation(b, todayIso(), {
      traveler: formLink(props, 'TRAVELER', b), insurance: formLink(props, 'INSURANCE', b), plans: formLink(props, 'PLANS', b)
    });
    mail.attach = tripSheet(b.trip.sheet);
    if (draft) { // in test mode the draft is addressed to OWNER, so it can't reach the guest by accident
      props.setProperty('draft_' + b.code, (live ? 'live ' : 'test ') +
        send(live ? b.email : OWNER, (live ? '' : '[TEST] ') + mail.subject, mail, live, true));
      write(sheet, row, 'Email', DRAFT);
      write(sheet, row, 'What happened', 'Draft made ' + when + '. Open it in Gmail Drafts, edit it and press Send.' +
        (live ? '' : ' It\'s addressed to ' + OWNER + ', not the guest: confirmations are still in test mode.'));
    } else if (toGuest && live) {
      send(b.email, mail.subject, mail, true);
      write(sheet, row, 'Email', SENT);
      write(sheet, row, 'What happened', 'Sent to the guest ' + when + '. Ask Claude to add ' + b.code + ' to the app.');
    } else {
      send(OWNER, '[TEST] ' + mail.subject, mail, false);
      finish(TESTED, 'Test sent to ' + OWNER + ' ' + when + '.' +
        (toGuest ? ' The guest was NOT emailed: confirmations are still in test mode.' : ''));
    }
  } catch (e) {
    if (hasDraft) { // still followed, so the row changes once that draft is sent
      write(sheet, row, 'Email', DRAFT);
      write(sheet, row, 'What happened', 'NOT SENT: ' + e.message);
    } else finish(WAITING, 'NOT SENT: ' + e.message);
  }
}

/** Is this booking's draft still in Gmail? Any answer other than "not found" counts as yes. */
function draftExists(props, code) {
  var saved = props.getProperty('draft_' + code);
  if (!saved) return false;
  try {
    Gmail.Users.Drafts.get('me', saved.split(' ')[1]);
    return true;
  } catch (e) {
    return !/not found/i.test(e.message);
  }
}

/** Updates the row once its draft has left Gmail Drafts. Gmail doesn't tell this script whether it was sent or deleted. */
function checkDraft(sheet, row, props) {
  var id = 'draft_' + row['App code'], saved = props.getProperty(id);
  if (!saved || draftExists(props, row['App code'])) return;
  var live = saved.indexOf('live ') === 0;
  write(sheet, row, 'Email', live ? SENT : TESTED);
  write(sheet, row, 'What happened', live
    ? 'The draft left Gmail Drafts by ' + longDate(todayIso()) + ', so it counts as sent. If you deleted it instead, choose "' + MAKE_DRAFT + '" again. Ask Claude to add ' + row['App code'] + ' to the app.'
    : 'The test draft was sent or deleted. The guest was NOT emailed: confirmations were in test mode.');
  props.deleteProperty(id);
}

/** Checks a row and turns it into booking details. Errors show in the row's "What happened". */
function readRow(row) {
  var trip = TRIPS[row['Trip ID']]; // syncTrips keeps this in step with the Trip column
  if (!trip) throw new Error('Choose a trip from the list.');
  var d = row['Start date'], start = d && d.getTime ? Utilities.formatDate(d, 'America/Denver', 'yyyy-MM-dd') : String(d).trim();
  if (!isDate(start)) throw new Error('The start date is missing or isn\'t a date.');
  if (start <= todayIso()) throw new Error('The start date isn\'t in the future.');
  var email = String(row['Guest email']).trim(), group = Number(row.Travelers);
  if (!/^[^\s@,;:<>"]+@[^\s@,;:<>"]+$/.test(email)) throw new Error('The guest email doesn\'t look right.');
  if (!(group >= 1 && group <= 20 && group % 1 === 0)) throw new Error('Travelers must be a whole number.');
  var code = String(row['App code']).trim();
  if (code && !/^[A-Z]{2}-[A-Z2-9]{6}$/.test(code)) throw new Error('Empty the App code cell and a new code will be made.');
  if (row.Paid !== 'Deposit' && row.Paid !== 'In full') throw new Error('Set Paid to Deposit or In full.');
  // Typed as 10 or 10%; Google Sheets keeps 10% as 0.1.
  var off = Number(String(row.Discount == null ? '' : row.Discount).replace('%', '')) || 0;
  if (off > 0 && off < 1) off = Math.round(off * 10000) / 100;
  if (String(row.Discount || '').trim() && !(off >= 1 && off <= MAX_DISCOUNT && off % 1 === 0)) throw new Error('Discount must be a whole percentage up to ' + MAX_DISCOUNT + '%, or empty.');
  return {
    trip: trip, start: start, group: group, discount: off, full: row.Paid === 'In full', email: email, first: firstName(row['Guest name']),
    code: code, refs: trip.nights.map(function (_, i) { var ref = row[nightColumn(i + 1)]; return ref == null ? '' : String(ref).trim(); })
  };
}

/** Adds each paid website booking to the sheet, once. Bookings that don't add up are left out: the first booking email script tells OWNER about those. */
function addWebsiteBookings(sheet, props) {
  var key = props.getProperty('STRIPE_KEY');
  if (!key) return;
  var from = Math.max(Number(props.getProperty('START')), nowSeconds() - LOOK_BACK_DAYS * 86400);
  stripeSessions(key, from).reverse().forEach(function (s) { // oldest first
    var kind = (s.metadata || {}).kind, id = 'added_' + s.id;
    if ((kind !== 'deposit' && kind !== 'full') || s.payment_status !== 'paid' || props.getProperty(id)) return;
    var b = readBooking(s, todayIso());
    if (b.problem) return;
    props.setProperty(id, 'yes');
    try {
      appendBooking(sheet, {
        'Guest name': s.customer_details.name, 'Guest email': b.email, Trip: b.trip.name, 'Trip ID': s.metadata.trip, 'Start date': b.start, Travelers: b.group, Paid: kind === 'full' ? 'In full' : 'Deposit', Discount: b.discount ? b.discount + '%' : '',
        'App code': newCode(b.trip.code), 'What happened': (isTestKey(key) ? 'From a TEST payment. ' : '') + 'Paid. Waiting for the huts.'
      });
    } catch (e) {
      props.deleteProperty(id); // tried again at the next check
      throw e;
    }
  });
}

/** Updates "1 of 2" (people, by name) and the travel plans for bookings whose confirmation was sent, and tells OWNER when a form comes in (without the answers). */
function countForms(sheet, rows, props) {
  var today = todayIso();
  var open = rows.filter(function (r) {
    return r.Email === SENT && r['App code'] && addDays(rowDate(r) || today, 30) >= today;
  });
  if (!open.length) return;
  [['TRAVELER', 'Traveler forms', 'traveler form'], ['INSURANCE', 'Insurance', 'travel insurance details'], ['PLANS', 'Travel plans', 'travel plans']].forEach(function (f) {
    var form = FormApp.openById(props.getProperty('FORM_' + f[0])), names = {}, sent = {};
    form.getResponses().forEach(function (r) {
      var trip = '', people = [];
      r.getItemResponses().forEach(function (x) {
        var title = x.getItem().getTitle(), answer = String(x.getResponse());
        if (title === TRIP_QUESTION) trip = answer;
        else if (/^Traveler \d+: full name/.test(title)) people.push(answer);
        else if (title === COVERS_QUESTION) people = answer.split(/[\n,;&]| and /);
      });
      var code = (/[A-Z]{2}-[A-Z2-9]{6}/.exec(trip) || [])[0];
      if (!code) return;
      sent[code] = (sent[code] || 0) + 1;
      names[code] = names[code] || {};
      people.forEach(function (p) { p = p.trim().toLowerCase(); if (p) names[code][p] = true; });
    });
    open.forEach(function (row) {
      var code = row['App code'], times = sent[code] || 0;
      var text = f[0] !== 'PLANS' ? Object.keys(names[code] || {}).length + ' of ' + row.Travelers :
        !times ? 'None yet' : times === 1 ? 'Received' : 'Received ' + times + ' times';
      if (row[f[1]] === text) return;
      write(sheet, row, f[1], text);
      if (times) {
        send(OWNER, 'Received: ' + f[2] + ' for ' + row['Guest name'] + (f[0] === 'PLANS' ? '' : ' (' + text + ')'), {
          text: 'New ' + f[2] + ' for booking ' + code + ' (' + text + ').\n\nRead the answers here: ' + form.getEditUrl() + '#responses'
        }, false);
      }
    });
  });
}

/**
 * Puts new waiver wording (WAIVER) into the traveler form that is already in use, so its link and answers stay the same.
 * Only the text under each heading can change this way. For a new, removed or renamed heading, run remakeForms.
 */
function updateWaiver(props) {
  var version = waiverVersion(), id = props.getProperty('FORM_TRAVELER');
  if (!id || props.getProperty('WAIVER_VERSION') === version) return;
  var parts = {};
  FormApp.openById(id).getItems(FormApp.ItemType.SECTION_HEADER).forEach(function (x) { parts[x.getTitle()] = x; });
  var missing = WAIVER.filter(function (w) { return !parts[w[0]]; });
  if (!missing.length) {
    WAIVER.forEach(function (w) { if (parts[w[0]].getHelpText() !== w[1]) parts[w[0]].asSectionHeaderItem().setHelpText(w[1]); });
  }
  send(OWNER, missing.length ? 'The waiver form needs an update by hand' : 'The waiver form has the latest wording', {
    text: missing.length ? 'The traveler form has no part called "' + missing[0][0] + '", so nothing in it was changed. Run remakeForms in the Trip Confirmation Email project.' :
      'The waiver in the traveler form now matches the latest wording. Its link and answers have not changed.\n\nRead it here: ' + props.getProperty('FORM_TRAVELER_URL')
  }, false);
  props.setProperty('WAIVER_VERSION', version); // last, so a failure halfway is tried again
}

/** A short code that changes whenever the waiver does. */
function waiverVersion() {
  return Utilities.base64Encode(Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256, JSON.stringify(WAIVER), Utilities.Charset.UTF_8));
}

/* ---------- The trip list from the website ---------- */

/**
 * Fills TRIPS from the website, so a trip's new name, price, hut or trip sheet needs no change here. The same in both email scripts.
 * A copy of each trip is kept in Script Properties. If the website can't be read, or its list has anything missing, the last good
 * copy is used, and OWNER is told once when that has lasted a day. Without a copy it stops, and the next check tries again.
 */
function loadTrips(props) {
  var saved = {}, all = props.getProperties(), problem = '';
  Object.keys(all).forEach(function (k) { if (k.indexOf('trip_') === 0) saved[k.slice(5)] = JSON.parse(all[k]); });
  try {
    var res = UrlFetchApp.fetch(TRIP_LIST, { muteHttpExceptions: true });
    if (res.getResponseCode() !== 200) throw new Error('the website answered with error ' + res.getResponseCode());
    TRIPS = checkTrips(JSON.parse(res.getContentText()).trips);
  } catch (e) {
    problem = e.message;
  }
  if (problem) {
    if (!Object.keys(saved).length) throw new Error('The trip list on the website couldn\'t be read, so no emails were sent. The next check tries again. (' + problem + ')');
    TRIPS = saved;
    var down = all.LIST_DOWN;
    if (!down) props.setProperty('LIST_DOWN', String(nowSeconds()));
    else if (down !== 'told' && nowSeconds() - down > 86400) {
      send(OWNER, 'The emails can\'t read the trip list', { text: 'The guest emails haven\'t been able to read the trip list on the website for a day. They still go out, with the trip details from before that, so a newer name, price or trip sheet won\'t show in them yet.\n\nPlease ask Claude to look at ' + TRIP_LIST + '\n\nProblem: ' + problem }, false);
      props.setProperty('LIST_DOWN', 'told');
    }
    return;
  }
  if (all.LIST_DOWN) props.deleteProperty('LIST_DOWN');
  Object.keys(TRIPS).forEach(function (id) {
    var text = JSON.stringify(TRIPS[id]);
    if (all['trip_' + id] !== text) props.setProperty('trip_' + id, text);
  });
  Object.keys(saved).forEach(function (id) { if (!TRIPS[id]) props.deleteProperty('trip_' + id); });
}

/** Returns the trips, or stops with the reason if any detail an email needs is missing. */
function checkTrips(trips) {
  var ids = Object.keys(trips || {}), text = function (x) { return typeof x === 'string' && x.trim() !== ''; };
  if (!ids.length) throw new Error('the list is empty');
  ids.forEach(function (id) {
    var t = trips[id], bad = ['name', 'short', 'code', 'sheet', 'huts', 'meals'].filter(function (k) { return !text(t[k]); });
    if (!/^[A-Z]{2}$/.test(t.code)) bad.push('code');
    if (!(t.price > 0)) bad.push('price');
    if (!(t.deposit > 0 && t.deposit < t.price)) bad.push('deposit');
    if (!Array.isArray(t.nights) || !t.nights.length || !t.nights.every(text) || t.days !== t.nights.length + 1) bad.push('nights');
    if (!Array.isArray(t.facts) || !t.facts.every(function (f) { return Array.isArray(f) && text(f[0]) && text(f[1]); })) bad.push('facts');
    if (bad.length) throw new Error(id + ' has a problem with: ' + bad.join(', '));
  });
  return trips;
}

/* ---------- The email ---------- */

/** Returns {subject, html, text}. links: {traveler, insurance, plans}. */
function buildConfirmation(b, today, links) {
  var t = b.trip, solo = b.group === 1;
  var due = function (days) { // never sooner than a week from now, never later than the day before the start
    return longDate([[addDays(b.start, -days), addDays(today, 7)].sort()[1], addDays(b.start, -1)].sort()[0]);
  };
  var chargeDay = addDays(b.start, -BALANCE_DAYS);

  var rows = [
    ['Trip', t.name + ' (' + t.days + ' days / ' + (t.days - 1) + ' nights)'],
    ['Dates', longDate(b.start) + ' to ' + longDate(addDays(b.start, t.days - 1))],
    ['Travelers', String(b.group)]
  ].concat(t.nights.map(function (hut, i) {
    return ['Night ' + (i + 1), hut + ', ' + longDate(addDays(b.start, i)).replace(/, \d+$/, '') + (b.refs[i] ? ' (booking code ' + b.refs[i] + ')' : '')];
  }), [['Meals', t.meals]], t.facts);
  if (b.full) rows.push(['Payment', 'Paid in full']);
  else if (chargeDay > today) rows.push(['Balance', money(balanceOf(b)) + ', charged ' + longDate(chargeDay)]);
  if (b.discount) rows.push(['Discount', b.discount + '% off the trip price' + (!b.full && chargeDay > today ? ', already taken off the balance above' : '')]);

  var app = APP_LINKS.iphone || APP_LINKS.android;
  var sections = [
    section('What We Need From You', [
      ['p', 'Please send us these two things.' + (solo ? '' : ' One person can fill in each form for the whole group.')],
      ['p', '1. ' + (solo ? 'Your' : 'Everyone\'s') + ' details, health and fitness answers, and signed waiver, by ' + due(FORMS_DUE_DAYS) + '. It takes about 10 minutes' +
        (solo ? '.' : ' per person. Every adult signs for themselves, so fill it in together if you can.')],
      ['button', 'Traveler form and waiver', links.traveler],
      ['p', '2. Your travel insurance details, by ' + due(FORMS_DUE_DAYS) + '. ' + (solo ? 'You need' : 'Everyone needs') + ' cover for medical care, evacuation and mountain rescue for the whole trip. If you haven\'t bought it yet, send this once you have.'],
      ['button', 'Add travel insurance', links.insurance],
      ['p', 'Optional: if you\'d like, tell us your travel plans before and after the trip, such as when you arrive, where you\'re staying and how you\'re getting home. It helps us reach you if something changes.'],
      ['button', 'Share your travel plans (optional)', links.plans]
    ]),
    section('Your Trip Sheet', [
      ['p', 'Your trip sheet is attached as a PDF. It has your day-by-day route with maps, how to get there and back, your packing list, and who to call in an emergency. Save it to your phone and print a copy to carry with you.']
    ]),
    section('Your Trip in the Contour App', [
      ['code', b.code],
      ['p', app ? 'Download the app, open My Trips and enter this code. You\'ll see your itinerary, route map, packing checklist and booking details.'
        : 'This code opens your trip in the Contour app, with your itinerary, route map, packing checklist and booking details. The app launches for the 2027 season, and we\'ll email you the download link when it\'s ready. Please keep this code until then.'],
      ['badges', [['App Store', 'app-store-badge.png', APP_LINKS.iphone], ['Google Play', 'google-play-badge.png', APP_LINKS.android]].filter(function (x) {
        return x[2] || !app;
      }).map(function (x) { return [x[0] + (app ? '' : ' (coming soon)'), x[1], x[2] || SITE + '/self-guided-trips#app']; })]
    ])
  ];

  return layout({
    subject: 'Your trip is confirmed: ' + t.short + ', ' + longDate(b.start),
    heading: 'Your Trip Is Confirmed',
    hello: b.first,
    intro: ['Great news: every night of your ' + t.days + '-Day ' + t.short + ' Trek is booked, so you can go ahead and book your flights.',
      'Please check the details below and tell us within 7 days if anything is wrong.'],
    rows: rows, sections: sections,
    after: [(today < addDays(b.start, -56) ? 'About 8 weeks before you go' : 'Before you go') + ', we\'ll set up a planning call to talk through the route, your gear and any questions.',
      'Until then, just reply to this email if you need anything. We can\'t wait for you to get out there.']
  });
}

/** One titled part of the email, as {html, text}. parts: ['p', text], ['button', label, url], ['code', text] or ['badges', [[label, image, url]]]. */
function section(title, parts) {
  return {
    html: '<h2 style="' + HEAD + 'font-size:16px;line-height:1.4;margin:36px 0 14px;">' + titleImage(title) + '</h2>' + parts.map(function (x) {
      if (x[0] === 'button') {
        return '<table role="presentation" cellpadding="0" cellspacing="0" style="margin:0 0 18px;"><tr><td style="background:#c8553d;border-radius:3px;"><a href="' + esc(x[2]) +
          '" style="' + FONT + 'display:inline-block;padding:12px 22px;font-size:15px;font-weight:700;color:#ffffff;text-decoration:none;">' + esc(x[1]) + '</a></td></tr></table>';
      }
      if (x[0] === 'badges') {
        return '<p style="margin:0 0 12px;">' + x[1].map(function (y) {
          return '<a href="' + esc(y[2]) + '" style="display:inline-block;margin:0 10px 8px 0;"><img src="' + SITE + '/assets/img/' + y[1] + '" width="172" height="52" alt="' + esc(y[0]) +
            '" style="display:block;border:0;width:172px;height:52px;"></a>';
        }).join('') + '</p>';
      }
      if (x[0] === 'code') {
        return '<p style="margin:0 0 14px;padding:14px;background:#eef0f1;text-align:center;font-family:Menlo,Consolas,monospace;font-size:24px;font-weight:700;letter-spacing:3px;color:#1f2326;">' + esc(x[1]) + '</p>';
      }
      return '<p style="margin:0 0 12px;">' + esc(x[1]) + '</p>';
    }).join(''),
    text: title.toUpperCase() + '\n' + parts.map(function (x) {
      if (x[0] === 'badges') return x[1].map(function (y) { return y[0] + ': ' + y[2]; }).join('\n');
      return x[2] ? x[1] + ': ' + x[2] : x[1]; }).join('\n')
  };
}

/** The current trip sheet PDF. Stops the email if it can't be fetched, so a guest never gets one without it. */
function tripSheet(name) {
  var res = UrlFetchApp.fetch(TRIP_SHEETS + encodeURIComponent(name), { muteHttpExceptions: true });
  if (res.getResponseCode() !== 200) throw new Error('The trip sheet "' + name + '" couldn\'t be found.');
  return { name: name, bytes: res.getContent() };
}

var FONT = 'font-family:Inter,Helvetica,Arial,sans-serif;';
var HEAD = 'font-family:Inter,Helvetica,Arial,sans-serif;font-weight:700;text-transform:uppercase;letter-spacing:1.2px;';

// Titles are images, because mail apps don't load the logo's font (owner, 2026-12-24). Made by tools/booking-email/title_images.js; [width, height].
var TITLES = {
  'Let the Adventures Begin': [325, 34],
  'Your Payment Is on Its Way': [348, 34],
  'Your Trip Is Confirmed': [301, 34],
  'Reservation Details': [182, 26],
  'What Happens Next': [172, 26],
  'What We Need From You': [211, 26],
  'Your Trip Sheet': [145, 26],
  'Your Trip in the Contour App': [271, 26]
};

/** A title in the logo's font. Shows as normal text when images are off, or when there is no image for it. */
function titleImage(title) {
  var size = TITLES[title];
  return !size ? esc(title) : '<img src="' + SITE + '/assets/img/email/title-' + title.toLowerCase().replace(/ /g, '-') + '.png" width="' + size[0] + '" alt="' + esc(title) +
    '" style="display:block;border:0;width:' + size[0] + 'px;max-width:100%;height:auto;">';
}

/** The branded email. m.sections: [{html, text}] shown under the details table. Tables and inline styles, because many mail apps ignore anything newer. */
function layout(m) {
  var font = FONT, head = HEAD;
  var p = function (x) { return '<p style="margin:0 0 16px;">' + esc(x) + '</p>'; };
  var links = [['Booking terms', '/terms'], ['Cancellation policy', '/cancellation-policy']];

  var html = '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head>' +
    '<body style="margin:0;padding:0;background:#eef0f1;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#eef0f1;"><tr><td align="center" style="padding:24px 12px;">' +
    '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:600px;background:#ffffff;border-top:4px solid #c8553d;"><tr><td style="' + font + 'font-size:16px;line-height:1.55;color:#1f2326;padding:28px 28px 12px;">' +
    '<img src="' + SITE + '/assets/img/email-signature.png" width="200" alt="Contour Expeditions" style="display:block;border:0;width:200px;height:auto;margin:0 0 24px;">' +
    '<h1 style="' + head + 'font-size:23px;line-height:1.35;margin:0 0 22px;">' + titleImage(m.heading) + '</h1>' +
    p(m.hello ? 'Hi ' + m.hello + ',' : 'Hi there,') + m.intro.map(p).join('') +
    '<h2 style="' + head + 'font-size:16px;line-height:1.4;margin:34px 0 14px;">' + titleImage('Reservation Details') + '</h2>' +
    '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:0 0 24px;border-top:1px solid #d5d9dc;">' +
    m.rows.map(function (r) {
      return '<tr><td valign="top" style="' + font + 'font-size:14px;color:#5b6368;padding:10px 12px 10px 0;border-bottom:1px solid #d5d9dc;width:96px;">' + esc(r[0]) +
        '</td><td valign="top" style="' + font + 'font-size:15px;color:#1f2326;font-weight:600;padding:10px 0;border-bottom:1px solid #d5d9dc;">' + esc(r[1]) + '</td></tr>';
    }).join('') + '</table>' + m.sections.map(function (x) { return x.html; }).join('') +
    m.after.map(p).join('') +
    '<p style="margin:0 0 16px;"><strong>Zane Heald</strong> <span style="color:#c8553d;">|</span> Founder, Contour Expeditions</p>' + signature() +
    '</td></tr><tr><td style="' + font + 'font-size:13px;line-height:1.6;color:#5b6368;padding:16px 28px 24px;border-top:1px solid #d5d9dc;">' +
    links.map(function (l) { return '<a href="' + SITE + l[1] + '" style="color:#3e5c4d;">' + l[0] + '</a>'; }).join(' &nbsp;·&nbsp; ') +
    '<br>You\'re getting this email because you booked a trip at contour-expeditions.com.</td></tr></table></td></tr></table></body></html>';

  var text = [m.hello ? 'Hi ' + m.hello + ',' : 'Hi there,'].concat(m.intro, ['RESERVATION DETAILS\n' + m.rows.map(function (r) { return r[0] + ': ' + r[1]; }).join('\n')],
    m.sections.map(function (x) { return x.text; }), m.after,
    ['Zane Heald | Founder, Contour Expeditions\n' + PHONE + '\n' + SENDER + '\n' + SITE + '\nInstagram: ' + INSTAGRAM + '\nFacebook: ' + FACEBOOK + '\nLinkedIn: ' + LINKEDIN, 'Booking terms: ' + SITE + '/terms\nCancellation policy: ' + SITE + '/cancellation-policy']).join('\n\n');
  return { subject: m.subject, html: html, text: text };
}

/** Zane's Gmail signature (logo and links) with the bookings@ address, without the name line that sits above it. Stacks on narrow phones. */
function signature() {
  var dot = ' <span style="color:#c8553d;">&middot;</span> ', plain = 'style="color:#1f2326;text-decoration:none;"';
  return '<div style="font-family:Arial,Helvetica,sans-serif;font-size:13px;line-height:1.55;color:#1f2326;margin:0 0 12px;">' +
    '<div style="display:inline-block;vertical-align:middle;margin:0 14px 12px 0;"><a href="' + SITE + '"><img src="' + SITE +
    '/assets/img/email-signature.png" width="180" height="62" alt="Contour Expeditions" style="display:block;border:0;width:180px;height:62px;"></a></div>' +
    '<div style="display:inline-block;vertical-align:middle;margin:0 0 12px;padding:6px 0 6px 16px;border-left:2px solid #c8553d;">' +
    '<a href="tel:' + PHONE.replace(/[^+\d]/g, '') + '" ' + plain + '>' + PHONE + '</a><br>' +
    '<a href="mailto:' + SENDER + '" ' + plain + '>' + SENDER + '</a><br>' +
    '<a href="' + SITE + '" style="color:#c8553d;text-decoration:none;font-weight:bold;">contour-expeditions.com</a>' + dot +
    '<span style="color:#5c656b;">Golden, Colorado</span><br>' +
    '<a href="' + INSTAGRAM + '" ' + plain + '>Instagram: @contourexpeditions</a>' + dot +
    '<a href="' + FACEBOOK + '" ' + plain + '>Facebook</a>' + dot +
    '<a href="' + LINKEDIN + '" ' + plain + '>LinkedIn</a></div></div>';
}

/* ---------- The bookings sheet ---------- */

function bookingsSheet(props) {
  var id = props.getProperty('SHEET_ID');
  if (!id) throw new Error('Run setUpConfirmations first.');
  return SpreadsheetApp.openById(id).getSheets()[0];
}

/** Rows as {column title: value}, plus _row and _cols, so columns can be moved or added in the sheet. */
function readRows(sheet) {
  var all = sheet.getDataRange().getValues(), titles = all[0];
  COLUMNS.forEach(function (c) { if (titles.indexOf(c) < 0) throw new Error('The bookings sheet has no "' + c + '" column.'); });
  return all.slice(1).map(function (values, i) {
    var row = { _row: i + 2, _cols: titles };
    titles.forEach(function (c, j) { row[c] = values[j]; });
    return row;
  });
}

function write(sheet, row, column, value) {
  row[column] = value;
  sheet.getRange(row._row, row._cols.indexOf(column) + 1).setValue(value);
}

function rowDate(row) {
  var d = row['Start date'];
  return d && d.getTime ? Utilities.formatDate(d, 'America/Denver', 'yyyy-MM-dd') : isDate(d) ? d : '';
}

function appendBooking(sheet, values) {
  var titles = sheet.getDataRange().getValues()[0];
  values.Email = WAITING;
  // A leading = or + from a guest's name would be read as a formula.
  sheet.appendRow(titles.map(function (c) { return String(values[c] == null ? '' : values[c]).replace(/^[=+]/, '\'$&'); }));
}

function nightColumn(n) { return 'Night ' + n + ' booking code'; }
function tripNames() { return Object.keys(TRIPS).map(function (id) { return TRIPS[id].name; }); }

/** Adds columns that came later to a sheet made by an earlier version, and a booking code column for every night of the longest trip. */
function addMissingColumns(sheet) {
  var titles = sheet.getDataRange().getValues()[0], wanted = COLUMNS.slice();
  Object.keys(TRIPS).forEach(function (id) {
    TRIPS[id].nights.forEach(function (_, i) { if (wanted.indexOf(nightColumn(i + 1)) < 0) wanted.push(nightColumn(i + 1)); });
  });
  wanted.forEach(function (c) {
    if (titles.indexOf(c) >= 0) return;
    if (titles.length >= sheet.getMaxColumns()) sheet.insertColumnAfter(sheet.getMaxColumns());
    sheet.getRange(1, titles.push(c)).setValue(c);
    if (/^Night/.test(c)) sheet.getRange(2, titles.length, sheet.getMaxRows() - 1, 1).setNumberFormat('@'); // keeps leading zeros
  });
}

/**
 * Keeps the sheet in step with the trip list. People choose a trip by name; the script notes its ID in "Trip ID", and after a trip is
 * renamed on the website it updates the Trip list and the name in every row. MENU is the list as it was at the last check: what the
 * names in the rows meant when they were chosen, even if another trip has since been given the same name.
 */
function syncTrips(sheet, rows, props) {
  var saved = props.getProperty('MENU'), before = JSON.parse(saved || '{}'), now = {};
  Object.keys(TRIPS).forEach(function (id) { now[TRIPS[id].name] = id; });
  var menu = JSON.stringify(now), titles = sheet.getDataRange().getValues()[0];
  if (menu !== saved) { // first, because the sheet refuses a name that isn't in its list
    sheet.getRange(2, titles.indexOf('Trip') + 1, sheet.getMaxRows() - 1, 1)
      .setDataValidation(SpreadsheetApp.newDataValidation().requireValueInList(tripNames(), true).setAllowInvalid(false).build());
  }
  rows.forEach(function (row) {
    var name = String(row.Trip).trim(), id = row['Trip ID'];
    if (!name) id = '';
    else if (TRIPS[before[name]]) id = before[name];
    else if (!TRIPS[id]) id = now[name] || '';
    if (row['Trip ID'] !== id) write(sheet, row, 'Trip ID', id);
    if (id && row.Trip !== TRIPS[id].name) write(sheet, row, 'Trip', TRIPS[id].name);
  });
  if (menu !== saved) props.setProperty('MENU', menu); // last, so a crash halfway is put right at the next check
}

function makeSheet() {
  var ss = SpreadsheetApp.create('Contour Expeditions: guest bookings', 500, COLUMNS.length);
  ss.setSpreadsheetTimeZone('America/Denver');
  var sheet = ss.getSheets()[0].setName('Bookings');
  var column = function (c) { return sheet.getRange(2, COLUMNS.indexOf(c) + 1, 499, 1); };
  var list = function (c, options) {
    column(c).setDataValidation(SpreadsheetApp.newDataValidation().requireValueInList(options, true).setAllowInvalid(false).build());
  };
  sheet.getRange(1, 1, 1, COLUMNS.length).setValues([COLUMNS]).setFontWeight('bold').setBackground('#eef0f1').setWrap(true);
  sheet.setFrozenRows(1);
  list('Email', [WAITING, SEND_TEST, MAKE_DRAFT, SEND_GUEST, SENDING, DRAFT, TESTED, SENT]);
  list('Trip', tripNames());
  list('Paid', ['Deposit', 'In full']);
  column('Start date').setNumberFormat('mmm d, yyyy');
  [1, 2, 3].forEach(function (n) { column('Night ' + n + ' booking code').setNumberFormat('@'); }); // keeps leading zeros
  COLUMNS.forEach(function (c, i) { sheet.setColumnWidth(i + 1, c === 'What happened' ? 320 : c === 'Guest email' || c === 'Trip' ? 220 : 130); });
  sheet.setConditionalFormatRules(COLORS.map(function (c) {
    var tests = c[1].map(function (status) { return '$A2="' + status + '"'; }).join(',');
    return SpreadsheetApp.newConditionalFormatRule().whenFormulaSatisfied('=AND($B2<>"",OR(' + tests + '))').setBackground(c[0])
      .setRanges([sheet.getRange(2, 1, 499, COLUMNS.length)]).build();
  }));
  appendBooking(sheet, {
    'Guest name': 'Sample Guest', 'Guest email': OWNER, Trip: TRIPS['swiss-via-alpina'].name, 'Trip ID': 'swiss-via-alpina', 'Start date': addDays(todayIso(), 200), Travelers: 2, Paid: 'Deposit',
    'Night 1 booking code': 'SAMPLE-1', 'Night 2 booking code': 'SAMPLE-2', 'Night 3 booking code': 'SAMPLE-3', 'App code': newCode('VA'),
    'What happened': 'Sample for testing. Set Email to "' + SEND_TEST + '".'
  });
  return ss;
}

/** Such as VA-7KQ4MX: random, without letters and numbers that look alike. */
function newCode(prefix) {
  var letters = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789', id = Utilities.getUuid(), out = prefix + '-';
  for (var i = 0; i < 6; i++) out += letters.charAt(parseInt(id.replace(/-/g, '').substr(i * 2, 2), 16) % 32);
  return out;
}

/** Turns a Stripe checkout into booking details, or {problem} when something doesn't add up. */
function readBooking(s, today) {
  var meta = s.metadata, guest = s.customer_details || {}, trip = TRIPS[meta.trip];
  if (!trip) return { problem: 'This trip isn\'t in the website\'s trip list (' + meta.trip + ').' };
  if (!/^[^\s@,;:<>"]+@[^\s@,;:<>"]+$/.test(guest.email || '')) return { problem: 'There is no usable email address on this booking.' };
  var ref = /^(.+)_(\d{4}-\d{2}-\d{2})_g(\d+)$/.exec(s.client_reference_id || '');
  if (!ref || !isDate(ref[2])) return { problem: 'The start date is missing from this booking.' };
  var group = Number(meta.group);
  if (ref[1] !== meta.trip || Number(ref[3]) !== group) return { problem: 'The trip or group size paid for doesn\'t match the booking form.' };
  if (ref[2] <= today) return { problem: 'The start date (' + ref[2] + ') isn\'t in the future.' };
  var before = group * (meta.kind === 'full' ? trip.price : trip.deposit), paid = before * 100;
  if (s.currency !== 'usd' || s.amount_subtotal !== paid) return { problem: 'The amount paid isn\'t the amount expected ($' + before + ').' };
  var off = readDiscount(s);
  if (off == null) return { problem: 'The discount code on this booking couldn\'t be read, or isn\'t a whole percentage up to ' + MAX_DISCOUNT + '%, so the price can\'t be worked out.' };
  if (meta.kind === 'full') paid -= Math.round(paid * off / 100);
  if (s.amount_total !== paid) return { problem: 'The amount paid isn\'t the amount expected ($' + paid / 100 + ').' };
  return {
    trip: trip, kind: meta.kind, cleared: s.payment_status === 'paid', group: group, start: ref[2],
    amount: paid / 100, discount: off, first: firstName(guest.name), email: guest.email
  };
}

/**
 * The percentage this booking's discount code takes off the trip price: 0 without a code, null when it isn't a whole percentage we give, or can't be read.
 * With a deposit, all of it comes off the balance (balanceOf, and tools/stripe_balances.py). Paying in full, Stripe takes it off the payment. The same in both email scripts.
 * With a code, the Stripe key also needs to read Coupons and Promotion Codes.
 */
function readDiscount(s) {
  if (!(s.discounts || []).length) return 0;
  var res = UrlFetchApp.fetch('https://api.stripe.com/v1/checkout/sessions/' + s.id + '?expand%5B%5D=discounts.promotion_code.promotion.coupon',
    { headers: { Authorization: 'Bearer ' + PropertiesService.getScriptProperties().getProperty('STRIPE_KEY'), 'Stripe-Version': STRIPE_VERSION }, muteHttpExceptions: true });
  var status = res.getResponseCode();
  if (status === 429 || status >= 500) throw new Error('Stripe: ' + status); // tried again at the next check
  if (status !== 200) return null;
  var code = JSON.parse(res.getContentText()).discounts[0].promotion_code, coupon = ((code || {}).promotion || {}).coupon || {}, percent = coupon.percent_off;
  return percent >= 1 && percent <= MAX_DISCOUNT && percent % 1 === 0 ? percent : null;
}

/** What is still to pay after the deposit, in dollars, with any discount taken off. */
function balanceOf(b) { return Math.round(b.group * (b.trip.price * (100 - b.discount) - b.trip.deposit * 100)) / 100; }

/* ---------- The three forms ---------- */

var TRIP_QUESTION = 'Your trip', COVERS_QUESTION = 'Who does this policy cover?'; // countForms looks for these, and for "Traveler 1: full name"

/** The form's address with the trip already filled in. The app code in it ties the answers to the booking. */
function formLink(props, name, b) {
  return props.getProperty('FORM_' + name + '_URL').replace('PREFILL', encodeURIComponent(b.trip.short + ', ' + longDate(b.start) + ' (' + b.code + ')'));
}

/** Builds a form from a list of questions and keeps its address. */
function makeForm(props, name, def) {
  var form = FormApp.create(def.title).setDescription(def.description).setConfirmationMessage(def.thanks).setProgressBar(true)
    .setAllowResponseEdits(false).setShowLinkToRespondAgain(true);
  try { form.setRequireLogin(false); } catch (e) { /* only exists on Google Workspace accounts */ }
  if (form.setPublished) form.setPublished(true);
  var pages = {}, first = null, asks = [];
  def.items.forEach(function (q) {
    var type = q[0], title = q[1], o = q[2] || {}, item;
    if (type === 'page') { pages[title] = form.addPageBreakItem().setTitle(title).setHelpText(o.help || ''); return; }
    if (type === 'info') { form.addSectionHeaderItem().setTitle(title).setHelpText(o.help); return; }
    if (type === 'date') item = form.addDateItem();
    else if (type === 'long') item = form.addParagraphTextItem();
    else if (type === 'choice') item = form.addMultipleChoiceItem();
    else if (type === 'ticks') item = form.addCheckboxItem();
    else item = form.addTextItem();
    item.setTitle(title).setRequired(!o.optional);
    if (o.help) item.setHelpText(o.help);
    if (o.goTo) asks.push([item, o]);
    else if (o.options) item.setChoiceValues(o.options);
    if (type === 'email') item.setValidation(FormApp.createTextValidation().requireTextIsEmail().build());
    if (!first) first = item;
  });
  asks.forEach(function (ask) { // the last question of its page: each answer opens the page named in goTo, or finishes the form
    ask[0].setChoices(ask[1].options.map(function (x) {
      return ask[0].createChoice(x, ask[1].goTo[x] ? pages[ask[1].goTo[x]] : FormApp.PageNavigationType.SUBMIT);
    }));
  });
  props.setProperty('FORM_' + name + '_URL', form.createResponse().withItemResponse(first.createResponse('PREFILL')).toPrefilledUrl());
  props.setProperty('FORM_' + name, form.getId()); // last, so a failure halfway is tried again
}

var TRIP_ITEM = ['text', TRIP_QUESTION, { help: 'Already filled in for you. Please leave it as it is.' }];

function insuranceForm() {
  return {
    title: 'Contour Expeditions: travel insurance',
    description: 'One person can send this for everyone on the same policy. If your group has more than one policy, send the form once for each. We only use it to check you\'re covered and to help in an emergency. Privacy policy: ' + SITE + '/privacy',
    thanks: 'Thank you, we have your insurance details. If someone in your group has a different policy, or if yours changes, please send this form again.',
    items: [
      TRIP_ITEM,
      ['long', COVERS_QUESTION, { help: 'Full names as in the passport, one per line' }],
      ['text', 'Insurance company'],
      ['text', 'Policy number', { help: 'If each person has their own number, list them all.' }],
      ['text', 'Insurer\'s 24-hour emergency phone number', { help: 'With the country code. This is the number to call for medical help or rescue abroad.' }],
      ['ticks', 'Please check your policy and confirm', { options: ['It covers medical treatment, evacuation and mountain rescue for the whole trip, for everyone named above.'] }],
      ['long', 'Anything we should know about your cover', { optional: true }]
    ]
  };
}

/** Every question is optional (owner, 2026-12-24). */
function plansForm() {
  var travel = ['Flight', 'Train', 'Car', 'Bus', 'Other'];
  return {
    title: 'Contour Expeditions: your travel plans',
    description: 'This form is optional, and so is every question. Tell us how you\'re getting to and from your trip, and where you\'re staying before and after. One person can send this for the whole group. ' +
      'Not everything booked yet? Send what you know, and send the form again when it\'s settled. Privacy policy: ' + SITE + '/privacy',
    thanks: 'Thank you, we have your travel plans. If anything changes, please send this form again.',
    items: [
      ['text', TRIP_QUESTION, { help: TRIP_ITEM[2].help, optional: true }],
      ['long', 'Who are these plans for?', { help: 'Full names, one per line. If part of your group travels separately, send the form again for them.', optional: true }],
      ['text', 'Best phone number to reach you while you travel', { help: 'With the country code', optional: true }],

      ['page', 'Before the trip'],
      ['date', 'Date you arrive in the area', { optional: true }],
      ['choice', 'How are you arriving?', { options: travel, optional: true }],
      ['long', 'Arrival details', { help: 'Airport or station, flight or train number, and arrival time', optional: true }],
      ['long', 'Where are you staying before the trip?', { help: 'Name and town of each hotel, with dates. Please include the night before you start.', optional: true }],
      ['text', 'How are you getting to the start of the trip?', { optional: true }],

      ['page', 'After the trip'],
      ['long', 'Where are you staying after the trip?', { help: 'Name and town of each hotel, with dates', optional: true }],
      ['date', 'Date you travel home or onward', { optional: true }],
      ['choice', 'How are you leaving?', { options: travel, optional: true }],
      ['long', 'Departure details', { help: 'Airport or station, flight or train number, and departure time', optional: true }],
      ['long', 'Anything else, or anything you\'d like help with?', { optional: true }]
    ]
  };
}

/**
 * Everyone reads the waiver first, then each traveler has their own pages and their own signature. "Add another traveler?" opens the next one.
 * Questions and waiver wording from the drafts in "Contour Expeditions agreements and policies (draft)", tabs 3 and 5.
 */
function travelerForm() {
  var items = [
    TRIP_ITEM,
    ['page', 'Assumption of risk, release and waiver of liability', {
      help: 'Every traveler needs to read this. Each of you signs it on your own page later in this form.\n\nPlease read carefully. This is a legal document that affects your rights, including your right to sue. ' +
        'In exchange for being allowed to take part in a trip organized by Contour Expeditions LLC ("Contour"), I agree to the following.' }]
  ].concat(WAIVER.map(function (w) { return ['info', w[0], { help: w[1] }]; }));
  for (var n = 1; n <= MAX_TRAVELERS; n++) items = items.concat(travelerPages(n));
  return {
    title: 'Contour Expeditions: traveler form and waiver',
    description: 'One person can fill this in for up to ' + MAX_TRAVELERS + ' travelers. First, everyone reads the liability waiver. Then each traveler has their own pages: details, health, fitness and signature. ' +
      'Allow about 10 minutes per person, and have everyone with you if you can, because every adult signs for themselves. ' +
      'We only share health answers with your guides, or with medical and rescue services in an emergency. Privacy policy: ' + SITE + '/privacy',
    thanks: 'Thank you, that\'s everything on this form. If someone in your group still needs to fill it in, open the link again. If anyone\'s health changes before the trip, please email ' + SENDER + '.',
    items: items
  };
}

function travelerPages(n) {
  var yesNo = ['Yes', 'No'], t = 'Traveler ' + n, last = n === MAX_TRAVELERS;
  var agree = 'I have read this agreement, understand that I am giving up substantial rights, including my right to sue, and sign it voluntarily.';
  var pages = [
    ['page', t + ': details'],
    ['text', t + ': full name (as in the passport)'],
    ['date', 'Date of birth'],
    ['text', 'Phone number', { help: 'With the country code', optional: n > 1 }],
    ['email', 'Email', { optional: n > 1 }],
    ['text', 'Emergency contact: name and relationship', { help: n > 1 ? 'You can write "same as Traveler 1".' : '' }],
    ['text', 'Emergency contact: phone number and email', { help: 'With the country code' + (n > 1 ? ', or "same as Traveler 1"' : '') }],
    ['choice', 'Is the emergency contact coming on the trip?', { options: yesNo }],

    ['page', t + ': health', { help: 'A "yes" here means we may get in touch to talk it through. It doesn\'t mean you can\'t come.' }],
    ['ticks', 'Do you have, or have you had, any of these?', { options: [
      'Heart disease, high blood pressure, chest pain or stroke', 'Asthma or other breathing or lung conditions', 'Diabetes or epilepsy', 'Fainting, dizziness or blackouts',
      'Knee, hip, back or ankle problems, or surgery in the last 2 years', 'Fear of heights or exposure (narrow paths with drops)',
      'Mental health conditions that could be affected by remote, demanding travel', 'Pregnancy', 'Any other condition we should know about', 'None of these'] }],
    ['long', 'If you ticked any, please give details', { optional: true }],
    ['long', 'Regular medications (name and dose)', { optional: true }],
    ['long', 'Allergies (medications, food, insect stings), and whether you carry an EpiPen', { optional: true }],
    ['choice', 'Have you seen a doctor about your fitness for this trip?', { options: yesNo, help: 'We recommend it if you are over 60 or ticked anything above.' }],
    ['long', 'Dietary needs (such as vegetarian, vegan or gluten-free)', { optional: true }],

    ['page', t + ': fitness and experience'],
    ['long', 'How often do you exercise, and what do you do?'],
    ['long', 'The longest day hike you have done in the last 2 years', { help: 'Approximate distance, climb and hours' }],
    ['long', 'Have you done multi-day hikes or stayed in mountain huts before?', { help: 'Give an example if you have.' }],
    ['choice', 'Can you comfortably walk 6–8 hours a day for several days in a row, carrying a day pack?', { options: yesNo }],
    ['choice', 'Are you confident reading a map or using a GPS app to follow a route?', { options: yesNo }],
    ['long', 'Anything else that would help us plan your trip', { optional: true }],

    ['page', t + ': signature', { help: 'To be completed by ' + t + ' in person. Nobody can sign for another adult. For the waiver itself, go back to the start of this form.' }],
    ['ticks', 'Declaration', { options: ['The information above is true and complete, and I will tell Contour Expeditions about any change to my health before departure.'] }],
    ['choice', 'May Contour use photos of you?', { options: ['Yes, Contour may use photos of me', 'No'] }],
    ['ticks', 'Your agreement to the assumption of risk, release and waiver of liability', { options: [agree] }],
    ['text', t + ': sign by typing your own full name', { help: 'Your typed name counts as your signature. The date is recorded when the form is sent.' }],
    ['choice', 'Is ' + t + ' under 18?', { options: ['No', 'Yes'], goTo: { Yes: t + ': parent or legal guardian', No: last ? '' : 'More travelers after ' + t } }],

    ['page', t + ': parent or legal guardian', { help: 'I am the parent or legal guardian of the guest named above. I have read this agreement and agree to it on the guest\'s behalf. ' +
      'As permitted by Colorado law (C.R.S. 13-22-107), I waive, on the guest\'s behalf, any future claim for ordinary negligence. I will also travel with the guest for the whole trip.' }],
    ['ticks', 'Parent or guardian\'s agreement', { options: ['I agree to the statement above.'] }],
    ['text', t + ': parent or guardian signs by typing their full name']
  ];
  return last ? pages : pages.concat([
    ['page', 'More travelers after ' + t],
    ['choice', 'Would you like to add another traveler?', { options: ['Yes, add Traveler ' + (n + 1), 'No, send the form'], goTo: goToNext(n) }]
  ]);
}

function goToNext(n) {
  var out = {};
  out['Yes, add Traveler ' + (n + 1)] = 'Traveler ' + (n + 1) + ': details';
  return out;
}

// DRAFT, not reviewed by a lawyer yet. Copied from tab 3 of the policies doc: change it there first, then here. updateWaiver puts new text in the form; a changed heading needs remakeForms.
var WAIVER = [
  ['1. The activities and their risks', 'I understand that my trip may include hiking, trekking, scrambling, mountaineering on glaciers and high peaks, travel at high altitude, cycling, surfing, camping, staying in mountain huts and travel by road, rail, cable car and other transport in remote areas, far from medical help ("the Activities").\n\n' +
    'I understand that the Activities carry inherent risks that cannot be removed without changing their nature, and that these can cause injury, illness, permanent disability, death and loss of or damage to property. The risks include, among others:\n' +
    '• falls, slips and trips on steep, loose, wet, icy or exposed ground; rockfall, avalanches, crevasses and collapsing snow or ice;\n' +
    '• severe and fast-changing weather, lightning, cold, heat, sunburn, hypothermia and frostbite;\n' +
    '• altitude illness, including acute mountain sickness, HAPE and HACE, which can be fatal;\n' +
    '• getting lost, especially on self-guided trips where no guide is present;\n' +
    '• physical exertion, exhaustion, dehydration and the worsening of existing medical conditions;\n' +
    '• animals, insects, contaminated food or water and illness;\n' +
    '• equipment failure, and accidents involving vehicles, cable cars, boats or bicycles;\n' +
    '• delays in rescue and medical treatment, which may be basic or unavailable, and evacuation that may take hours or days;\n' +
    '• decisions made by me, by other guests, or by guides, hut staff or other people, including errors of judgment;\n' +
    '• political unrest, crime, strikes, natural disasters and epidemics.'],
  ['2. My responsibilities', '• I have read the trip page and trip sheet, and I am physically and mentally fit for the trip.\n' +
    '• I have truthfully completed Contour\'s medical and fitness form, and I will tell Contour and my guide about any change to my health before or during the trip.\n' +
    '• I will carry travel insurance with medical, evacuation and mountain-rescue cover for my whole trip.\n' +
    '• On guided trips, I will follow my guide\'s instructions, and I accept that my guide may stop me from continuing.\n' +
    '• On self-guided trips, I understand that I travel without a guide, that I am responsible for my own route-finding and safety decisions, and that I will turn back or change my plans when conditions require it.'],
  ['3. Assumption of risk', 'I freely and knowingly choose to take part in the Activities. I assume all risks of the Activities, both known and unknown, including risks caused by the ordinary negligence of the Released Parties.'],
  ['4. Release and waiver of liability', '"Released Parties" means Contour Expeditions LLC, its owners, members, employees, contractors and agents.\n\n' +
    'To the fullest extent the law allows, I release, waive and give up any claim against the Released Parties for injury, illness, death, or loss of or damage to property that arises out of or relates to my trip or the Activities, including claims caused by the ordinary negligence of the Released Parties. I agree not to sue the Released Parties for any such claim.\n\n' +
    'This release does not cover gross negligence, or willful, wanton or reckless conduct, or any claim that cannot be waived by law.\n\n' +
    'I understand that guides, huts, transport companies and other suppliers are independent businesses, and that they may ask me to sign their own waivers.'],
  ['5. Indemnity', 'I agree to pay the Released Parties\' reasonable costs, including legal fees, if they are sued by a third party because of my own actions or breach of this agreement.'],
  ['6. Medical treatment and rescue', 'I consent to emergency first aid, medical treatment, rescue and evacuation if a guide, hut staff or Contour believe it is needed and I cannot decide for myself. I agree to pay all costs of treatment, rescue and evacuation, and I will claim them from my own insurance.'],
  ['7. Photos', 'I may be photographed during the trip. Contour will only use a photo in which I can be recognized with my permission, which I can give or refuse below.'],
  ['8. General', '• This agreement is governed by Colorado law. Any dispute will be heard in the state or federal courts for Jefferson County, Colorado.\n' +
    '• If any part of this agreement is found unenforceable, the rest remains in force.\n' +
    '• This agreement covers the trip named above and any change of dates or route to it.']
];

/* ---------- Helpers ---------- */

/**
 * Sends through Gmail with permission for drafts and sending only (see appsscript.json), so the script can't read the inbox.
 * asDraft: puts the email in Gmail Drafts instead of sending it, and returns the draft's ID (needs mail.attach).
 * mail.attach (optional): {name, bytes} of a PDF. copy: also send OWNER a copy. Gmail uses the account's own address if SENDER isn't set up under "Send mail as".
 */
function send(to, subject, mail, copy, asDraft) {
  var edge = 'contour-' + Utilities.getUuid(), headers = [
    'From: Zane at Contour Expeditions <' + SENDER + '>', 'To: ' + to, 'Reply-To: ' + SENDER,
    'Subject: =?UTF-8?B?' + Utilities.base64Encode(subject, Utilities.Charset.UTF_8) + '?=', 'MIME-Version: 1.0',
    'Content-Type: multipart/alternative; boundary="' + edge + '"'];
  if (copy) headers.push('Bcc: ' + OWNER);
  var wrap = function (b64) { return b64.replace(/.{76}/g, '$&\r\n') + '\r\n'; };
  var part = function (type, body) {
    return '--' + edge + '\r\nContent-Type: ' + type + '; charset=UTF-8\r\nContent-Transfer-Encoding: base64\r\n\r\n' +
      wrap(Utilities.base64Encode(body, Utilities.Charset.UTF_8));
  };
  var body = part('text/plain', mail.text) + (mail.html ? part('text/html', mail.html) : '') + '--' + edge + '--';
  if (mail.attach) {
    var outer = 'contour-' + Utilities.getUuid(), type = headers.pop(), bcc = '';
    if (/^Bcc:/.test(type)) { bcc = type; type = headers.pop(); }
    headers.push('Content-Type: multipart/mixed; boundary="' + outer + '"');
    if (bcc) headers.push(bcc);
    return sendLarge(headers.join('\r\n') + '\r\n\r\n--' + outer + '\r\n' + type + '\r\n\r\n' + body + '\r\n--' + outer +
      '\r\nContent-Type: application/pdf; name="' + mail.attach.name + '"\r\nContent-Disposition: attachment; filename="' + mail.attach.name +
      '"\r\nContent-Transfer-Encoding: base64\r\n\r\n' + wrap(Utilities.base64Encode(mail.attach.bytes)) + '--' + outer + '--', asDraft);
  }
  var raw = headers.join('\r\n') + '\r\n\r\n' + body;
  Gmail.Users.Messages.send({ raw: Utilities.base64EncodeWebSafe(raw, Utilities.Charset.UTF_8) }, 'me');
}

/** Gmail's normal send stops at about 5 MB, so emails with a trip sheet go through its upload address. Returns the ID. */
function sendLarge(message, asDraft) {
  var res = UrlFetchApp.fetch('https://gmail.googleapis.com/upload/gmail/v1/users/me/' + (asDraft ? 'drafts' : 'messages/send') + '?uploadType=media', {
    method: 'post', contentType: 'message/rfc822', payload: message, muteHttpExceptions: true,
    headers: { Authorization: 'Bearer ' + ScriptApp.getOAuthToken() }
  });
  if (res.getResponseCode() !== 200) throw new Error('Gmail: ' + res.getContentText().slice(0, 300));
  return JSON.parse(res.getContentText()).id;
}

/** All completed checkouts created since a time, newest first. */
function stripeSessions(key, since) {
  var out = [], after = '', page;
  do {
    var res = UrlFetchApp.fetch('https://api.stripe.com/v1/checkout/sessions?status=complete&limit=100&created%5Bgte%5D=' + Math.floor(since) + after,
      { headers: { Authorization: 'Bearer ' + key, 'Stripe-Version': STRIPE_VERSION }, muteHttpExceptions: true });
    page = JSON.parse(res.getContentText());
    if (res.getResponseCode() !== 200) throw new Error('Stripe: ' + ((page.error || {}).message || res.getResponseCode()));
    out = out.concat(page.data);
    if (page.has_more) after = '&starting_after=' + page.data[page.data.length - 1].id;
  } while (page.has_more);
  return out;
}

function isTestKey(key) { return !/^(rk|sk)_live_/.test(key); }
function nowSeconds() { return Math.floor(Date.now() / 1000); }
function todayIso() { return Utilities.formatDate(new Date(), 'America/Denver', 'yyyy-MM-dd'); }
function money(n) { return '$' + (n % 1 ? n.toFixed(2) : String(n)).replace(/\B(?=(\d{3})+(\.|$))/g, ','); } // cents only when there are any
function esc(x) { return String(x).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }

/** First word of the name; empty (so "Hi there") when it isn't a plain name. */
function firstName(name) {
  var first = String(name || '').trim().split(/\s+/)[0];
  return /^[^\d\s.,:;\/@<>&"()]{2,30}$/.test(first) ? first.charAt(0).toUpperCase() + first.slice(1) : '';
}

/* Dates are plain yyyy-mm-dd text, worked out in UTC so that time zones can't shift a day. */
function isDate(iso) { var d = new Date(iso + 'T00:00:00Z'); return !isNaN(d) && d.toISOString().slice(0, 10) === iso; }
function addDays(iso, n) { return new Date(Date.parse(iso + 'T00:00:00Z') + n * 86400000).toISOString().slice(0, 10); }
function longDate(iso) {
  var m = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
  var d = iso.split('-');
  return m[d[1] - 1] + ' ' + Number(d[2]) + ', ' + d[0];
}
