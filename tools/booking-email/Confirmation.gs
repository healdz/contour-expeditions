/**
 * Contour Expeditions: trip confirmation email, sent once every night of a trip is booked.
 *
 * Works from the Google Sheet "Contour Expeditions: guest bookings" (made by setUpConfirmations). Each booking is a row.
 * Paid website bookings are added by themselves (Code.gs); others are typed in. When the huts are booked, Zane or Claude
 * sets the row's "Email" to "Send to guest", and this script sends it within 5 minutes: trip details, trip sheet (PDF),
 * app code, and links to two Google Forms (traveler form with the waiver, and travel insurance).
 *
 * Until confirmationsLive is run, every confirmation goes to OWNER only. Run it when the waiver has been approved.
 * This file is in a public repo: no guest details here. Setup steps: README.md.
 */

// Fill these in when the app is published. While both are empty, the email says the download link will follow.
var APP_LINKS = { iphone: '', android: '' };

var TRIP_SHEETS = 'https://raw.githubusercontent.com/healdz/contour-expeditions/main/tools/trip-sheets/output/'; // always the latest version
var FORMS_DUE_DAYS = 60; // forms are due this many days before the start, or a week after the email if that is later

// Facts match the trip sheets (GLANCE and GETTING in tools/trip-sheets/content*.py).
var CONFIRM = {
  'swiss-via-alpina': {
    code: 'VA', sheet: 'Via Alpina Trip Sheet.pdf', nights: ['Rotstockhütte', 'Gspaltenhornhütte', 'Blüemlisalphütte'],
    facts: [['Start', 'Lauterbrunnen, Switzerland. We recommend spending the night before nearby.'], ['Finish', 'Kandersteg, Switzerland'],
      ['Walking', 'Approx. 39 km (24 miles) over 4 days'], ['Airports', 'Zurich (ZRH) or Geneva (GVA)']]
  },
  'dolomites-hut-to-hut-vajolet': {
    code: 'VT', sheet: 'Vajolet Towers 4-Day Loop Trip Sheet.pdf', nights: ['Rifugio Roda di Vael', 'Rifugio Vajolet', 'Rifugio Antermoia'],
    facts: [['Start', 'Vigo di Fassa, Italy. We recommend spending the night before here.'], ['Finish', 'Mazzin, a 10-minute bus ride from Vigo di Fassa'],
      ['Walking', 'Approx. 25 km (15.5 miles) over 4 days'], ['Airports', 'Venice (VCE), Verona (VRN), Innsbruck (INN) or Munich (MUC)']]
  }
};

var COLUMNS = ['Email', 'Guest name', 'Guest email', 'Trip', 'Start date', 'Travelers', 'Paid', 'Night 1 booking code', 'Night 2 booking code',
  'Night 3 booking code', 'App code', 'What happened', 'Traveler forms', 'Insurance'];
var WAITING = 'Not sent yet', SEND_TEST = 'Send test to Zane', SEND_GUEST = 'Send to guest', SENDING = 'Sending', SENT = 'Sent';

/* ---------- Run these from the editor ---------- */

/** Run once. Makes the bookings sheet (with a sample row) and the two forms, and starts the 5-minute check. Safe to run again. */
function setUpConfirmations() {
  var props = PropertiesService.getScriptProperties();
  if (!props.getProperty('SHEET_ID')) props.setProperty('SHEET_ID', makeSheet().getId());
  if (!props.getProperty('FORM_TRAVELER')) makeForm(props, 'TRAVELER', travelerForm());
  if (!props.getProperty('FORM_INSURANCE')) makeForm(props, 'INSURANCE', insuranceForm());
  confirmationsOff();
  ScriptApp.newTrigger('checkConfirmations').timeBased().everyMinutes(5).create();
  console.log('Bookings sheet: ' + bookingsSheet(props).getParent().getUrl());
  ['TRAVELER', 'INSURANCE'].forEach(function (f) { console.log(f + ' form: ' + props.getProperty('FORM_' + f + '_URL')); });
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
  props.deleteProperty('FORM_TRAVELER');
  props.deleteProperty('FORM_INSURANCE');
  setUpConfirmations();
}

/* ---------- The 5-minute check ---------- */

function checkConfirmations() {
  var lock = LockService.getScriptLock();
  if (!lock.tryLock(20000)) return;
  try {
    var props = PropertiesService.getScriptProperties(), sheet = bookingsSheet(props), rows = readRows(sheet);
    rows.forEach(function (row) {
      if (row.Email === SEND_TEST || row.Email === SEND_GUEST) sendConfirmation(sheet, row, props);
    });
    countForms(sheet, rows, props);
  } finally {
    lock.releaseLock();
  }
}

/** Sends one row's email. The row is marked first, so a crash halfway can never send it twice. */
function sendConfirmation(sheet, row, props) {
  var toGuest = row.Email === SEND_GUEST, live = props.getProperty('CONFIRM_LIVE') === 'yes', when = longDate(todayIso());
  try {
    write(sheet, row, 'Email', SENDING);
    var b = readRow(row);
    if (!row['App code']) write(sheet, row, 'App code', b.code = newCode(CONFIRM[b.slug].code));
    SpreadsheetApp.flush();
    var mail = buildConfirmation(b, todayIso(), {
      traveler: formLink(props, 'TRAVELER', b), insurance: formLink(props, 'INSURANCE', b)
    });
    mail.attach = tripSheet(CONFIRM[b.slug].sheet);
    if (toGuest && live) {
      send(b.email, mail.subject, mail, true);
      write(sheet, row, 'Email', SENT);
      write(sheet, row, 'What happened', 'Sent to the guest ' + when + '. Ask Claude to add ' + b.code + ' to the app.');
    } else {
      send(OWNER, '[TEST] ' + mail.subject, mail, false);
      write(sheet, row, 'Email', WAITING);
      write(sheet, row, 'What happened', 'Test sent to ' + OWNER + ' ' + when + '.' +
        (toGuest ? ' The guest was NOT emailed: confirmations are still in test mode.' : ''));
    }
  } catch (e) {
    write(sheet, row, 'Email', WAITING);
    write(sheet, row, 'What happened', 'NOT SENT: ' + e.message);
  }
}

/** Checks a row and turns it into booking details. Errors show in the row's "What happened". */
function readRow(row) {
  var slug = Object.keys(TRIPS).filter(function (k) { return TRIPS[k].name === row.Trip; })[0];
  if (!slug) throw new Error('Choose a trip from the list.');
  var d = row['Start date'], start = d && d.getTime ? Utilities.formatDate(d, 'America/Denver', 'yyyy-MM-dd') : String(d).trim();
  if (!isDate(start)) throw new Error('The start date is missing or isn\'t a date.');
  if (start <= todayIso()) throw new Error('The start date isn\'t in the future.');
  var email = String(row['Guest email']).trim(), group = Number(row.Travelers);
  if (!/^[^\s@,;:<>"]+@[^\s@,;:<>"]+$/.test(email)) throw new Error('The guest email doesn\'t look right.');
  if (!(group >= 1 && group <= 20 && group % 1 === 0)) throw new Error('Travelers must be a whole number.');
  var code = String(row['App code']).trim();
  if (code && !/^[A-Z]{2}-[A-Z2-9]{6}$/.test(code)) throw new Error('Empty the App code cell and a new code will be made.');
  if (row.Paid !== 'Deposit' && row.Paid !== 'In full') throw new Error('Set Paid to Deposit or In full.');
  return {
    slug: slug, trip: TRIPS[slug], start: start, group: group, full: row.Paid === 'In full', email: email, first: firstName(row['Guest name']),
    code: code, refs: [1, 2, 3].map(function (n) { return String(row['Night ' + n + ' booking code']).trim(); })
  };
}

/** Adds a paid website booking to the sheet. Does nothing before setUpConfirmations has been run. */
function addBookingRow(b, test) {
  var props = PropertiesService.getScriptProperties();
  if (!props.getProperty('SHEET_ID')) return;
  appendBooking(bookingsSheet(props), {
    'Guest name': b.name, 'Guest email': b.email, Trip: b.trip.name, 'Start date': b.start, Travelers: b.group, Paid: b.kind === 'full' ? 'In full' : 'Deposit',
    'App code': newCode(CONFIRM[b.slug].code), 'What happened': (test ? 'From a TEST payment. ' : '') + 'Paid. Waiting for the huts.'
  });
}

/** Updates "1 of 2" for bookings whose confirmation was sent, and tells OWNER when a form comes in (without the answers). */
function countForms(sheet, rows, props) {
  var today = todayIso();
  var open = rows.filter(function (r) {
    return r.Email === SENT && r['App code'] && addDays(rowDate(r) || today, 30) >= today;
  });
  if (!open.length) return;
  [['TRAVELER', 'Traveler forms', 'traveler form'], ['INSURANCE', 'Insurance', 'travel insurance details']].forEach(function (f) {
    var form = FormApp.openById(props.getProperty('FORM_' + f[0])), names = {};
    form.getResponses().forEach(function (r) {
      var a = r.getItemResponses().map(function (x) { return String(x.getResponse()); });
      var code = (/[A-Z]{2}-[A-Z2-9]{6}/.exec(a[0]) || [])[0]; // the first question is the trip, the second the traveler's name
      if (code) (names[code] = names[code] || {})[a[1].trim().toLowerCase()] = a[1].trim();
    });
    open.forEach(function (row) {
      var got = Object.keys(names[row['App code']] || {}), text = got.length + ' of ' + row.Travelers;
      if (row[f[1]] === text) return;
      write(sheet, row, f[1], text);
      if (got.length) {
        send(OWNER, 'Received: ' + f[2] + ' for ' + row['Guest name'] + ' (' + text + ')', {
          text: 'We now have ' + text + ' for booking ' + row['App code'] + '.\n\nRead the answers here: ' + form.getEditUrl() + '#responses'
        }, false);
      }
    });
  });
}

/* ---------- The email ---------- */

/** Returns {subject, html, text}. links: {traveler, insurance}. */
function buildConfirmation(b, today, links) {
  var t = b.trip, c = CONFIRM[b.slug], solo = b.group === 1;
  var due = [addDays(b.start, -FORMS_DUE_DAYS), addDays(today, 7)].sort()[1];
  if (due >= b.start) due = addDays(b.start, -1);
  var chargeDay = addDays(b.start, -BALANCE_DAYS);

  var rows = [
    ['Trip', t.name + ' (' + t.days + ' days / ' + (t.days - 1) + ' nights)'],
    ['Dates', longDate(b.start) + ' to ' + longDate(addDays(b.start, t.days - 1))],
    ['Travelers', String(b.group)]
  ].concat(c.nights.map(function (hut, i) {
    return ['Night ' + (i + 1), hut + ', ' + longDate(addDays(b.start, i)).replace(/, \d+$/, '') + (b.refs[i] ? ' (booking code ' + b.refs[i] + ')' : '')];
  }), [['Meals', 'Dinner and breakfast at ' + t.huts]], c.facts);
  if (b.full) rows.push(['Payment', 'Paid in full']);
  else if (chargeDay > today) rows.push(['Balance', money(b.group * (t.price - t.deposit)) + ', charged ' + longDate(chargeDay)]);

  var app = APP_LINKS.iphone || APP_LINKS.android;
  var sections = [
    section('What We Need From You', [
      ['p', (solo ? 'Please send us these two things by ' : 'Every traveler needs to send us these two things by ') + longDate(due) + '.' +
        (solo ? '' : ' Please share both links with everyone in your group, so each person can fill in their own.')],
      ['p', '1. Your details, health and fitness form, and signed waiver. It takes about 10 minutes.'],
      ['button', 'Traveler form and waiver', links.traveler],
      ['p', '2. Your travel insurance details. You need cover for medical care, evacuation and mountain rescue for the whole trip. If you haven\'t bought it yet, send this once you have.'],
      ['button', 'Add travel insurance', links.insurance]
    ]),
    section('Your Trip Sheet', [
      ['p', 'Your trip sheet is attached as a PDF. It has your day-by-day route with maps, how to get there and back, your packing list, and who to call in an emergency. Save it to your phone and print a copy to carry with you.']
    ]),
    section('Your Trip in the Contour App', [
      ['code', b.code],
      ['p', app ? 'Download the app, open My Trips and enter this code. You\'ll see your itinerary, route map, packing checklist and booking details.'
        : 'This code opens your trip in the Contour app, with your itinerary, route map, packing checklist and booking details. The app launches for the 2027 season, and we\'ll email you the download link when it\'s ready. Please keep this code until then.']
    ].concat(APP_LINKS.iphone ? [['button', 'Download for iPhone', APP_LINKS.iphone]] : [], APP_LINKS.android ? [['button', 'Download for Android', APP_LINKS.android]] : [],
      app ? [] : [['link', 'See what the app does', SITE + '/unguided-trips#app']]))
  ];

  return layout({
    subject: 'Your trip is confirmed: ' + t.short + ', ' + longDate(b.start),
    heading: 'Your Trip Is Confirmed',
    hello: b.first,
    intro: ['Great news: every night of your ' + t.days + '-Day ' + t.short + ' Trek is booked, so you can go ahead and book your flights.',
      'Please check the details below and tell us within 7 days if anything is wrong.'],
    rows: rows, sections: sections, steps: [],
    after: [(today < addDays(b.start, -56) ? 'About 8 weeks before you go' : 'Before you go') + ', we\'ll set up a planning call to talk through the route, your gear and any questions.',
      'Until then, just reply to this email if you need anything. We can\'t wait for you to get out there.']
  });
}

/** One titled part of the email, as {html, text}. parts: ['p', text], ['button' or 'link', label, url] or ['code', text]. */
function section(title, parts) {
  return {
    html: '<h2 style="' + HEAD + 'font-size:19px;margin:28px 0 10px;">' + esc(title) + '</h2>' + parts.map(function (x) {
      if (x[0] === 'button') {
        return '<table role="presentation" cellpadding="0" cellspacing="0" style="margin:0 0 18px;"><tr><td style="background:#c8553d;border-radius:3px;"><a href="' + esc(x[2]) +
          '" style="' + FONT + 'display:inline-block;padding:12px 22px;font-size:15px;font-weight:700;color:#ffffff;text-decoration:none;">' + esc(x[1]) + '</a></td></tr></table>';
      }
      if (x[0] === 'link') return '<p style="margin:0 0 16px;"><a href="' + esc(x[2]) + '" style="color:#3e5c4d;">' + esc(x[1]) + '</a></p>';
      if (x[0] === 'code') {
        return '<p style="margin:0 0 14px;padding:14px;background:#eef0f1;text-align:center;font-family:Menlo,Consolas,monospace;font-size:24px;font-weight:700;letter-spacing:3px;color:#1f2326;">' + esc(x[1]) + '</p>';
      }
      return '<p style="margin:0 0 12px;">' + esc(x[1]) + '</p>';
    }).join(''),
    text: title.toUpperCase() + '\n' + parts.map(function (x) { return x[2] ? x[1] + ': ' + x[2] : x[1]; }).join('\n')
  };
}

/** The current trip sheet PDF. Stops the email if it can't be fetched, so a guest never gets one without it. */
function tripSheet(name) {
  var res = UrlFetchApp.fetch(TRIP_SHEETS + encodeURIComponent(name), { muteHttpExceptions: true });
  if (res.getResponseCode() !== 200) throw new Error('The trip sheet "' + name + '" couldn\'t be found.');
  return { name: name, bytes: res.getContent() };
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
  list('Email', [WAITING, SEND_TEST, SEND_GUEST, SENDING, SENT]);
  list('Trip', Object.keys(CONFIRM).map(function (k) { return TRIPS[k].name; }));
  list('Paid', ['Deposit', 'In full']);
  column('Start date').setNumberFormat('mmm d, yyyy');
  [1, 2, 3].forEach(function (n) { column('Night ' + n + ' booking code').setNumberFormat('@'); }); // keeps leading zeros
  COLUMNS.forEach(function (c, i) { sheet.setColumnWidth(i + 1, c === 'What happened' ? 320 : c === 'Guest email' || c === 'Trip' ? 220 : 130); });
  appendBooking(sheet, {
    'Guest name': 'Sample Guest', 'Guest email': OWNER, Trip: TRIPS['swiss-via-alpina'].name, 'Start date': addDays(todayIso(), 200), Travelers: 2, Paid: 'Deposit',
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

/* ---------- The two forms ---------- */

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
  var pages = {}, first = null, ask = null;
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
    if (o.goTo) ask = [item, o];
    else if (o.options) item.setChoiceValues(o.options);
    if (type === 'email') item.setValidation(FormApp.createTextValidation().requireTextIsEmail().build());
    if (!first) first = item;
  });
  if (ask) { // the last question of its page: an answer either finishes the form or opens another page
    ask[0].setChoices(ask[1].options.map(function (x) {
      return ask[0].createChoice(x, ask[1].goTo[x] ? pages[ask[1].goTo[x]] : FormApp.PageNavigationType.SUBMIT);
    }));
  }
  props.setProperty('FORM_' + name + '_URL', form.createResponse().withItemResponse(first.createResponse('PREFILL')).toPrefilledUrl());
  props.setProperty('FORM_' + name, form.getId()); // last, so a failure halfway is tried again
}

function insuranceForm() {
  return {
    title: 'Contour Expeditions: travel insurance',
    description: 'Each traveler sends their own, even if you share one policy. We only use this to check you\'re covered and to help in an emergency. Privacy policy: ' + SITE + '/privacy',
    thanks: 'Thank you, we have your insurance details. If your policy changes, please fill in this form again.',
    items: [
      ['text', 'Your trip', { help: 'Already filled in for you. Please leave it as it is.' }],
      ['text', 'Full name (as in your passport)'],
      ['text', 'Insurance company'],
      ['text', 'Policy number'],
      ['text', 'Insurer\'s 24-hour emergency phone number', { help: 'With the country code. This is the number to call for medical help or rescue abroad.' }],
      ['ticks', 'Please check your policy and confirm', { options: ['It covers medical treatment, evacuation and mountain rescue for my whole trip.'] }],
      ['long', 'Anything we should know about your cover', { optional: true }]
    ]
  };
}

/** Questions and waiver wording from the drafts in "Contour Expeditions agreements and policies (draft)", tabs 3 and 5. */
function travelerForm() {
  var yesNo = ['Yes', 'No'], agree = 'I have read this agreement, understand that I am giving up substantial rights, including my right to sue, and sign it voluntarily.';
  return {
    title: 'Contour Expeditions: traveler form and waiver',
    description: 'Each traveler fills in their own. It takes about 10 minutes and has four parts: your details, your health, your fitness, and the liability waiver. ' +
      'We only share your health answers with your guides, or with medical and rescue services in an emergency. Privacy policy: ' + SITE + '/privacy',
    thanks: 'Thank you, that\'s everything on this form. If your health changes before the trip, please email ' + SENDER + '.',
    items: [
      ['text', 'Your trip', { help: 'Already filled in for you. Please leave it as it is.' }],
      ['text', 'Full name (as in your passport)'],
      ['date', 'Date of birth'],
      ['text', 'Your phone number', { help: 'With the country code' }],
      ['email', 'Your email'],
      ['text', 'Emergency contact: name and relationship to you'],
      ['text', 'Emergency contact: phone number and email', { help: 'With the country code' }],
      ['choice', 'Is your emergency contact traveling with you?', { options: yesNo }],

      ['page', 'Your health', { help: 'A "yes" here means we may get in touch to talk it through. It doesn\'t mean you can\'t come.' }],
      ['ticks', 'Do you have, or have you had, any of these?', { options: [
        'Heart disease, high blood pressure, chest pain or stroke', 'Asthma or other breathing or lung conditions', 'Diabetes or epilepsy', 'Fainting, dizziness or blackouts',
        'Knee, hip, back or ankle problems, or surgery in the last 2 years', 'Fear of heights or exposure (narrow paths with drops)',
        'Mental health conditions that could be affected by remote, demanding travel', 'Pregnancy', 'Any other condition we should know about', 'None of these'] }],
      ['long', 'If you ticked any, please give details', { optional: true }],
      ['long', 'Regular medications (name and dose)', { optional: true }],
      ['long', 'Allergies (medications, food, insect stings), and whether you carry an EpiPen', { optional: true }],
      ['choice', 'Have you seen a doctor about your fitness for this trip?', { options: yesNo, help: 'We recommend it if you are over 60 or ticked anything above.' }],
      ['long', 'Dietary needs (such as vegetarian, vegan or gluten-free)', { optional: true }],

      ['page', 'Your fitness and experience'],
      ['long', 'How often do you exercise, and what do you do?'],
      ['long', 'The longest day hike you have done in the last 2 years', { help: 'Approximate distance, climb and hours' }],
      ['long', 'Have you done multi-day hikes or stayed in mountain huts before?', { help: 'Give an example if you have.' }],
      ['choice', 'Can you comfortably walk 6–8 hours a day for several days in a row, carrying a day pack?', { options: yesNo }],
      ['choice', 'Are you confident reading a map or using a GPS app to follow a route?', { options: yesNo }],
      ['long', 'Anything else that would help us plan your trip', { optional: true }],
      ['ticks', 'Declaration', { options: ['The information above is true and complete, and I will tell Contour Expeditions about any change to my health before departure.'] }],

      ['page', 'Assumption of risk, release and waiver of liability', {
        help: 'Please read carefully. This is a legal document that affects your rights, including your right to sue. ' +
          'In exchange for being allowed to take part in a trip organized by Contour Expeditions LLC ("Contour"), I agree to the following.' }]
    ].concat(WAIVER.map(function (w) { return ['info', w[0], { help: w[1] }]; }), [
      ['choice', 'May Contour use photos of you?', { options: ['Yes, Contour may use photos of me', 'No'] }],
      ['ticks', 'Your agreement', { options: [agree] }],
      ['text', 'Sign by typing your full name', { help: 'Your typed name counts as your signature. The date is recorded when you send the form.' }],
      ['choice', 'Is the traveler under 18?', { options: ['No', 'Yes'], goTo: { Yes: 'Parent or legal guardian' } }],

      ['page', 'Parent or legal guardian', { help: 'I am the parent or legal guardian of the guest named above. I have read this agreement and agree to it on the guest\'s behalf. ' +
        'As permitted by Colorado law (C.R.S. 13-22-107), I waive, on the guest\'s behalf, any future claim for ordinary negligence. I will also travel with the guest for the whole trip.' }],
      ['ticks', 'Parent or guardian\'s agreement', { options: ['I agree to the statement above.'] }],
      ['text', 'Parent or guardian: sign by typing your full name']
    ])
  };
}

// DRAFT, not reviewed by a lawyer yet. Copied from tab 3 of the policies doc: change it there first, then here, then run remakeForms.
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
