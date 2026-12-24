/**
 * Contour Expeditions: guest booking email.
 *
 * Runs in Zane's Contour Google account (script.google.com), every 5 minutes.
 * It reads completed checkouts from Stripe and emails each guest once:
 *   - paid (card, or a bank payment that has cleared): "We've received your deposit" / "We've received your payment"
 *   - bank payment still clearing: a short note first, then the email above once it clears.
 * Anything it can't read safely is sent to OWNER to handle by hand, never to the guest.
 *
 * The Stripe key is kept in Project Settings > Script Properties as STRIPE_KEY. Never paste it in this file:
 * this file is also in a public repo. The key only needs "Checkout Sessions: Read".
 * With a test key (rk_test_...) every email goes to OWNER instead of the guest.
 *
 * Once the huts are booked, Confirmation.gs (same Google project) sends the trip confirmation email.
 *
 * Setup steps: README.md in this folder. Prices must match tools/site-builder/payments.py (test.js checks).
 */

var SENDER = 'bookings@contour-expeditions.com'; // guests see and reply to this one; must be under "Send mail as" in Gmail
// Gets the copies, the alerts and the test emails. Must be the account's main address: Gmail keeps mail you send
// to your own alias (like info@) out of the inbox, so an alert would only show in Sent.
var OWNER = 'zane@contour-expeditions.com';
var PHONE = '+1 (970) 279-3439';
var SITE = 'https://contour-expeditions.com';
var LOOK_BACK_DAYS = 21;    // long enough for a slow bank payment to clear
var SLOW_BANK_DAYS = 8;     // tell OWNER when a bank payment is still not paid after this many days
var BALANCE_DAYS = 45;
var FULL_REFUND_DAYS = 90;

var TRIPS = {
  'swiss-via-alpina': {
    name: 'Swiss Via Alpina, Hut to Hut', short: 'Via Alpina',
    days: 4, price: 850, deposit: 200, huts: 'all three mountain huts'
  },
  'dolomites-hut-to-hut-vajolet': {
    name: 'Vajolet Towers, Hut to Hut', short: 'Vajolet Towers',
    days: 4, price: 789, deposit: 200, huts: 'all three rifugios'
  }
};

/* ---------- Run these from the editor ---------- */

/** Run once to switch the emails on. Bookings made before this moment are never emailed. */
function turnOn() {
  var props = PropertiesService.getScriptProperties();
  var key = props.getProperty('STRIPE_KEY');
  if (!key) throw new Error('Add STRIPE_KEY in Project Settings > Script Properties first.');
  stripeSessions(key, nowSeconds() - 3600); // stops here with Stripe's message if the key doesn't work
  if (!props.getProperty('START')) props.setProperty('START', String(nowSeconds()));
  turnOff();
  ScriptApp.newTrigger('checkBookings').timeBased().everyMinutes(5).create();
  console.log('Booking emails are on. ' + (isTestKey(key) ? 'TEST key: emails go to ' + OWNER + ' only.' : 'LIVE key: emails go to guests.'));
}

/** Run to switch the emails off. */
function turnOff() {
  ScriptApp.getProjectTriggers().forEach(function (t) {
    if (t.getHandlerFunction() === 'checkBookings') ScriptApp.deleteTrigger(t);
  });
}

/** Sends OWNER one example of each email, with a made-up guest. Doesn't need Stripe. */
function sendSamples() {
  var start = addDays(todayIso(), 200);
  [['deposit', 'paid'], ['deposit', 'unpaid'], ['full', 'paid']].forEach(function (c) {
    Object.keys(TRIPS).forEach(function (slug) {
      var t = TRIPS[slug];
      var mail = buildEmail({
        trip: t, kind: c[0], cleared: c[1] === 'paid', bank: false, group: 2, start: start,
        amount: 2 * (c[0] === 'full' ? t.price : t.deposit), first: 'Alex', email: OWNER
      }, todayIso());
      send(OWNER, '[SAMPLE] ' + mail.subject, mail, false);
    });
  });
}

/* ---------- The 5-minute check ---------- */

function checkBookings() {
  var lock = LockService.getScriptLock();
  if (!lock.tryLock(1000)) return; // the last check is still running
  try {
    var props = PropertiesService.getScriptProperties();
    var key = props.getProperty('STRIPE_KEY');
    var from = Math.max(Number(props.getProperty('START')), nowSeconds() - LOOK_BACK_DAYS * 86400);
    var failed = null;
    stripeSessions(key, from).forEach(function (s) {
      try {
        handleSession(s, props, isTestKey(key));
      } catch (e) {
        failed = e; // carry on with the other bookings; Google emails the account owner about the error
      }
    });
    if (failed) throw failed;
  } finally {
    lock.releaseLock();
  }
}

/** One booking. Remembers what was sent, so a guest never gets the same email twice. */
function handleSession(s, props, test) {
  var kind = (s.metadata || {}).kind;
  if (kind !== 'deposit' && kind !== 'full') return; // not a trip booking
  var id = 'sent_' + s.id;
  var done = props.getProperty(id); // null, 'clearing', 'slow', 'paid' or 'owner'
  if (done === 'paid' || done === 'owner') return;

  var cleared = s.payment_status === 'paid';
  if (!cleared && done) {
    if (done === 'clearing' && nowSeconds() - s.created > SLOW_BANK_DAYS * 86400) {
      once(props, id, 'slow', done, function () {
        tellOwner(s, 'This bank payment still hasn\'t cleared after ' + SLOW_BANK_DAYS + ' days. Check it in Stripe and don\'t book the huts yet.');
      });
    }
    return;
  }

  var b = readBooking(s, todayIso());
  if (b.problem) {
    once(props, id, 'owner', done, function () {
      tellOwner(s, b.problem + ' The guest has NOT been emailed, so please write to them yourself.');
    });
    return;
  }
  b.bank = !!done; // it was clearing before, so say that it has now arrived
  var mail = buildEmail(b, todayIso());
  once(props, id, cleared ? 'paid' : 'clearing', done, function () {
    send(test ? OWNER : b.email, (test ? '[TEST] ' : '') + mail.subject, mail, !test);
  });
  if (cleared) {
    try {
      addBookingRow(b, test); // Confirmation.gs
    } catch (e) {
      tellOwner(s, 'The guest has been emailed, but the booking couldn\'t be added to the guest bookings sheet (' + e.message + '). Please add it by hand.');
    }
  }
}

/** Notes the email as sent before sending it, and undoes the note if sending fails, so it is tried again. */
function once(props, id, value, before, action) {
  props.setProperty(id, value);
  try {
    action();
  } catch (e) {
    if (before) props.setProperty(id, before); else props.deleteProperty(id);
    throw e;
  }
}

/** Turns a Stripe checkout into booking details, or {problem} when something doesn't add up. */
function readBooking(s, today) {
  var meta = s.metadata, guest = s.customer_details || {}, trip = TRIPS[meta.trip];
  if (!trip) return { problem: 'This trip isn\'t set up in the booking email script (' + meta.trip + ').' };
  if (!/^[^\s@,;:<>"]+@[^\s@,;:<>"]+$/.test(guest.email || '')) return { problem: 'There is no usable email address on this booking.' };
  var ref = /^(.+)_(\d{4}-\d{2}-\d{2})_g(\d+)$/.exec(s.client_reference_id || '');
  if (!ref || !isDate(ref[2])) return { problem: 'The start date is missing from this booking.' };
  var group = Number(meta.group);
  if (ref[1] !== meta.trip || Number(ref[3]) !== group) return { problem: 'The trip or group size paid for doesn\'t match the booking form.' };
  if (ref[2] <= today) return { problem: 'The start date (' + ref[2] + ') isn\'t in the future.' };
  var amount = group * (meta.kind === 'full' ? trip.price : trip.deposit);
  if (s.currency !== 'usd' || s.amount_total !== amount * 100) return { problem: 'The amount paid isn\'t the amount expected ($' + amount + ').' };
  return {
    trip: trip, kind: meta.kind, cleared: s.payment_status === 'paid', group: group, start: ref[2],
    amount: amount, first: firstName(guest.name), email: guest.email, slug: meta.trip, name: guest.name || ''
  };
}

/* ---------- The email ---------- */

/** Returns {subject, html, text}. */
function buildEmail(b, today) {
  var t = b.trip, full = b.kind === 'full';
  var trek = 'the ' + t.days + '-Day ' + t.short + ' Trek';
  var what = full ? 'payment' : 'deposit';
  var dates = longDate(b.start) + ' to ' + longDate(addDays(b.start, t.days - 1));
  var balance = b.group * (t.price - t.deposit);
  var chargeDay = addDays(b.start, -BALANCE_DAYS), refundDay = addDays(b.start, -FULL_REFUND_DAYS);

  var rows = [
    ['Trip', t.name + ' (' + t.days + ' days / ' + (t.days - 1) + ' nights)'],
    ['Dates', dates],
    ['Travelers', String(b.group)],
    [full ? 'Paid in full' : 'Deposit', money(b.amount) + (b.cleared ? (full ? '' : ' paid') : ', clearing from your bank')]
  ];
  if (!full) rows.push(['Balance', money(balance) + ', charged ' + longDate(chargeDay)]);

  if (!b.cleared) {
    return layout({
      subject: 'We have your booking: ' + t.short + ', ' + longDate(b.start),
      heading: 'Your Payment Is on Its Way',
      hello: b.first,
      intro: ['Thank you for booking ' + trek + '. Your bank payment is processing through our payment partner, Stripe, and it can take up to 4 business days to clear.',
        // Don't say the dates are held: huts are only booked once the money has cleared (Terms, section 5).
        'While we wait, we\'ve noted your dates and will finalize all of your reservation details as soon as we receive the full ' + what + '. We don\'t need anything from you, and we\'ll reach out with a confirmation email once we receive the full ' + what + ' and are able to proceed with booking the reservation.'],
      rows: rows, steps: [],
      after: ['Please reach out if you have any questions in the meantime.']
    });
  }

  var steps = [
    ['We book your huts', 'We aim to confirm ' + t.huts + ' within 3 business days. If a booking season hasn\'t opened yet, we book as soon as it does.'],
    ['You get your confirmation', 'We\'ll email you once every night is booked. Please wait for that email before you book flights.'],
    ['Your welcome pack', 'Your packing list and travel details. We\'ll also ask each traveler for travel insurance details, a medical form and a signed waiver.'],
    ['Planning call', (today < addDays(b.start, -56) ? 'About 8 weeks before you go' : 'Before you go') + ', we talk through the route, your gear and any questions.']
  ];
  var after = [];
  if (!full) {
    after.push((b.bank ? 'The deposit has been paid from your bank account. ' : 'The deposit has been charged to your card. ') +
      BALANCE_DAYS + ' days before your start date, we\'ll charge the remaining ' + money(balance) + ' to the same ' +
      (b.bank ? 'bank account.' : 'method of payment used today.'));
    after.push('If you\'d like to pay the remainder with a different card, or pay the full amount earlier, please respond to this email and we\'ll get everything set.');
  }
  if (today <= refundDay) after.push('Plans change. You can cancel for a full refund up to and including ' + longDate(refundDay) + '.');
  after.push('Please reach out with any questions you may have by replying to this email. In the meantime, we\'ll get to work building this trip for you.');

  return layout({
    subject: 'We\u2019ve received your ' + what + ': ' + t.short + ', ' + longDate(b.start),
    heading: 'Let the Adventures Begin',
    hello: b.first,
    intro: ['Thank you for booking ' + trek + '. ' + (b.bank ? 'Your bank payment has cleared, so we have your ' : 'We have your ') +
      (full ? 'full payment' : 'deposit') + ', and now we\'ll confirm all the details of your trip.'],
    rows: rows, steps: steps, after: after
  });
}

var FONT = 'font-family:Inter,Helvetica,Arial,sans-serif;';
var HEAD = 'font-family:Oswald,\'Arial Narrow\',Arial,sans-serif;text-transform:uppercase;letter-spacing:.5px;';

/** The branded email. m.sections (optional): [{html, text}] shown between the details table and the steps. Tables and inline styles, because many mail apps ignore anything newer. */
function layout(m) {
  var font = FONT, head = HEAD, sections = m.sections || [];
  var p = function (x) { return '<p style="margin:0 0 16px;">' + esc(x) + '</p>'; };
  var links = [['Booking terms', '/terms'], ['Cancellation policy', '/cancellation-policy']];

  var html = '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head>' +
    '<body style="margin:0;padding:0;background:#eef0f1;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#eef0f1;"><tr><td align="center" style="padding:24px 12px;">' +
    '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:600px;background:#ffffff;border-top:4px solid #c8553d;"><tr><td style="' + font + 'font-size:16px;line-height:1.55;color:#1f2326;padding:28px 28px 12px;">' +
    '<img src="' + SITE + '/assets/img/email-signature.png" width="200" alt="Contour Expeditions" style="display:block;border:0;width:200px;height:auto;margin:0 0 24px;">' +
    '<h1 style="' + head + 'font-size:28px;line-height:1.2;margin:0 0 18px;">' + esc(m.heading) + '</h1>' +
    p(m.hello ? 'Hi ' + m.hello + ',' : 'Hi there,') + m.intro.map(p).join('') +
    '<h2 style="' + head + 'font-size:19px;margin:24px 0 10px;">Reservation Details</h2>' +
    '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:0 0 24px;border-top:1px solid #d5d9dc;">' +
    m.rows.map(function (r) {
      return '<tr><td valign="top" style="' + font + 'font-size:14px;color:#5b6368;padding:10px 12px 10px 0;border-bottom:1px solid #d5d9dc;width:96px;">' + esc(r[0]) +
        '</td><td valign="top" style="' + font + 'font-size:15px;color:#1f2326;font-weight:600;padding:10px 0;border-bottom:1px solid #d5d9dc;">' + esc(r[1]) + '</td></tr>';
    }).join('') + '</table>' + sections.map(function (x) { return x.html; }).join('') +
    (m.steps.length ? '<h2 style="' + head + 'font-size:19px;margin:0 0 12px;">What Happens Next</h2><table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:0 0 12px;">' +
      m.steps.map(function (s, i) {
        return '<tr><td valign="top" style="' + font + 'font-size:17px;line-height:1.35;font-weight:700;color:#c8553d;width:34px;padding:0 0 14px;">' + (i + 1) +
          '</td><td valign="top" style="' + font + 'font-size:15px;line-height:1.5;color:#1f2326;padding:0 0 14px;"><strong>' + esc(s[0]) + '.</strong> ' + esc(s[1]) + '</td></tr>';
      }).join('') + '</table>' : '') +
    m.after.map(p).join('') +
    '<p style="margin:0 0 16px;"><strong>Zane Heald</strong> <span style="color:#c8553d;">|</span> Founder, Contour Expeditions</p>' + signature() +
    '</td></tr><tr><td style="' + font + 'font-size:13px;line-height:1.6;color:#5b6368;padding:16px 28px 24px;border-top:1px solid #d5d9dc;">' +
    links.map(function (l) { return '<a href="' + SITE + l[1] + '" style="color:#3e5c4d;">' + l[0] + '</a>'; }).join(' &nbsp;·&nbsp; ') +
    '<br>You\'re getting this email because you booked a trip at contour-expeditions.com.' + (m.sections ? '' : ' Your payment receipt comes separately from Stripe.') + '</td></tr></table></td></tr></table></body></html>';

  var text = [m.hello ? 'Hi ' + m.hello + ',' : 'Hi there,'].concat(m.intro, ['RESERVATION DETAILS\n' + m.rows.map(function (r) { return r[0] + ': ' + r[1]; }).join('\n')],
    sections.map(function (x) { return x.text; }),
    m.steps.length ? ['WHAT HAPPENS NEXT\n' + m.steps.map(function (s, i) { return (i + 1) + '. ' + s[0] + '. ' + s[1]; }).join('\n')] : [], m.after,
    ['Zane Heald | Founder, Contour Expeditions\n' + PHONE + '\n' + SENDER + '\n' + SITE, 'Booking terms: ' + SITE + '/terms\nCancellation policy: ' + SITE + '/cancellation-policy']).join('\n\n');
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
    '<span style="color:#5c656b;">Golden, Colorado</span></div></div>';
}

/* ---------- Helpers ---------- */

/**
 * Sends through the Gmail service with permission to send only (see appsscript.json), so the script can't read the inbox.
 * mail.attach (optional): {name, bytes} of a PDF. copy: also send OWNER a copy. Gmail uses the account's own address if SENDER isn't set up under "Send mail as".
 */
function send(to, subject, mail, copy) {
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
    sendLarge(headers.join('\r\n') + '\r\n\r\n--' + outer + '\r\n' + type + '\r\n\r\n' + body + '\r\n--' + outer +
      '\r\nContent-Type: application/pdf; name="' + mail.attach.name + '"\r\nContent-Disposition: attachment; filename="' + mail.attach.name +
      '"\r\nContent-Transfer-Encoding: base64\r\n\r\n' + wrap(Utilities.base64Encode(mail.attach.bytes)) + '--' + outer + '--');
    return;
  }
  var raw = headers.join('\r\n') + '\r\n\r\n' + body;
  Gmail.Users.Messages.send({ raw: Utilities.base64EncodeWebSafe(raw, Utilities.Charset.UTF_8) }, 'me');
}

/** Gmail's normal send stops at about 5 MB, so emails with a trip sheet go through its upload address. Same send-only permission. */
function sendLarge(message) {
  var res = UrlFetchApp.fetch('https://gmail.googleapis.com/upload/gmail/v1/users/me/messages/send?uploadType=media', {
    method: 'post', contentType: 'message/rfc822', payload: message, muteHttpExceptions: true,
    headers: { Authorization: 'Bearer ' + ScriptApp.getOAuthToken() }
  });
  if (res.getResponseCode() !== 200) throw new Error('Gmail: ' + res.getContentText().slice(0, 300));
}

function tellOwner(s, message) {
  var guest = s.customer_details || {};
  send(OWNER, 'Check this booking: ' + (guest.name || guest.email || 'unknown guest'), { text: message + '\n\n' + [
    'Name: ' + (guest.name || ''), 'Email: ' + (guest.email || ''), 'Phone: ' + (guest.phone || ''),
    'Amount: ' + (s.amount_total / 100) + ' ' + s.currency, 'Booking: ' + (s.client_reference_id || 'no reference'),
    'Stripe: ' + (s.payment_intent || s.id)].join('\n') }, false);
}

/** All completed checkouts created since a time, newest first. */
function stripeSessions(key, since) {
  var out = [], after = '', page;
  do {
    var res = UrlFetchApp.fetch('https://api.stripe.com/v1/checkout/sessions?status=complete&limit=100&created%5Bgte%5D=' + Math.floor(since) + after,
      { headers: { Authorization: 'Bearer ' + key }, muteHttpExceptions: true });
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
function money(n) { return '$' + String(n).replace(/\B(?=(\d{3})+$)/g, ','); }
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
