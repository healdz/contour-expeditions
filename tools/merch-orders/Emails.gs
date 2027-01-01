/**
 * The two emails a shop customer gets: one after paying, one with the tracking link when the order ships.
 * Zane agreed to both on 2026-12-31. Code.gs sends them. Pictures of them: node tools/merch-orders/preview_emails.js OUT_DIR
 */
var SITE = 'https://contour-expeditions.com';
var INSTAGRAM = 'https://www.instagram.com/contourexpeditions/';
var FACEBOOK = 'https://www.facebook.com/profile.php?id=61598448144455';
var LINKEDIN = 'https://www.linkedin.com/company/contourexpeditions/';

// Titles are images, because mail apps don't load the logo's font. Made by tools/booking-email/title_images.js; [width, height].
var TITLES = {
  'Thank You for Your Order': [343, 34],
  'Your Order Is on Its Way': [323, 34],
  'What You Ordered': [166, 26],
  'In This Package': [142, 26],
  'What Happens Next': [172, 26]
};

/** Sent once the payment has gone through. o: from readOrder; pay: {shipping, total, was} in dollars. */
function orderEmail(number, o, pay, shop) {
  return shopLayout({
    subject: 'Your Contour order ' + number, heading: 'Thank You for Your Order', hello: o.name,
    intro: ['We\'ve received your order and your payment. Your order number is ' + number + '.'],
    button: ['Track Your Order', orderPage(number)],
    itemsTitle: 'What You Ordered', items: itemRows(o.items, shop), totals: [['Shipping', pay.shipping ? dollars(pay.shipping) : 'Free'], ['Total paid', dollars(pay.total)]],
    steps: [['We make your order', 'Each item is printed or stitched after you order it, so it takes a few days before it ships.'],
      ['We email you a tracking link', 'You\'ll get it as soon as your order ships. Items can come in separate packages, and each one has its own link.'],
      ['Your order arrives', 'If anything is damaged or wrong, reply to this email with a photo within 30 days of delivery.']],
    address: o
  });
}

/** Sent once for each package. parcel: from parcelsOf; kind is all, part, rest or again (a replacement). */
function shippedEmail(number, o, parcel, shop) {
  return shopLayout({
    subject: 'Your Contour order ' + number + ' has shipped', heading: 'Your Order Is on Its Way', hello: o.name,
    intro: [{ all: 'Your order ' + number + ' has shipped.', rest: 'The rest of your order ' + number + ' has shipped.', again: 'We\'ve sent you a new package for your order ' + number + '.',
      part: 'Part of your order ' + number + ' has shipped. The rest comes in a separate package, and we\'ll email you its tracking link too.' }[parcel.kind] + ' It can take a day before the tracking page shows where your package is.'],
    button: ['Track Your Package', parcel.url], under: [parcel.carrier, 'Tracking number ' + parcel.tracking],
    itemsTitle: 'In This Package', items: itemRows(parcel.items, shop), totals: [], steps: [], address: o
  });
}

function orderPage(number) { return SITE + '/order#' + number; }

/** Adds the picture from the shop and splits "Trip Map Hoodie (Vajolet Towers, Women's, M, Black)" into a name and details. */
function itemRows(items, shop) {
  return items.map(function (i) {
    var k = i.sku.split('.'), p = find(shop.products, k.shift()), at = i.text.indexOf(' ('), img = '';
    if (p) {
      var trip = p.map ? k.shift() : '', fit = p.fits ? k.shift() : ''; if (p.sizes) k.shift();
      var list = p.colors ? p.colors[fit] || p.colors : [], first = list.length ? list[0].toLowerCase().replace(/ /g, '-') : '', color = k.shift() || '';
      img = SITE + '/assets/shop/' + p.imgs[0].replace('{trip}', trip).replace('{fit}', fit).replace('{color}', color || first).replace('{c}', color && color !== first ? '-' + color : '') + '.jpg';
    }
    return { img: img, name: at < 0 ? i.text : i.text.slice(0, at), note: at < 0 ? '' : i.text.slice(at + 2, -1), qty: i.qty, price: dollars(Math.round(i.qty * i.price * 100) / 100) };
  });
}

/** The branded email. Tables and inline styles, because many mail apps ignore anything newer. */
function shopLayout(m) {
  var font = 'font-family:Inter,Helvetica,Arial,sans-serif;', grey = 'color:#5b6368;', line = 'border-bottom:1px solid #d5d9dc;', first = String(m.hello || '').trim().split(/\s+/)[0];
  var title = function (t, tag, size) { var s = TITLES[t]; return '<' + tag + ' style="' + font + 'font-weight:700;text-transform:uppercase;letter-spacing:1.2px;font-size:' + size + 'px;line-height:1.4;margin:' + (tag === 'h1' ? '0 0 22px' : '34px 0 14px') + ';">' + (s && s[0] ? '<img src="' + SITE + '/assets/img/email/title-' + t.toLowerCase().replace(/ /g, '-') + '.png" width="' + s[0] + '" alt="' + esc(t) + '" style="display:block;border:0;width:' + s[0] + 'px;max-width:100%;height:auto;">' : esc(t)) + '</' + tag + '>'; };
  var a = m.address.address, where = [m.address.name, a.line1, a.line2, [a.city, a.state].filter(Boolean).join(', ') + ' ' + a.postal_code].filter(Boolean);
  var html = '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head>' +
    '<body style="margin:0;padding:0;background:#eef0f1;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#eef0f1;"><tr><td align="center" style="padding:24px 12px;">' +
    '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:600px;background:#ffffff;border-top:4px solid #c8553d;"><tr><td style="' + font + 'font-size:16px;line-height:1.55;color:#1f2326;padding:28px 28px 12px;">' +
    '<img src="' + SITE + '/assets/img/email-signature.png" width="200" alt="Contour Expeditions" style="display:block;border:0;width:200px;height:auto;margin:0 0 24px;">' + title(m.heading, 'h1', 23) +
    [first ? 'Hi ' + first + ',' : 'Hi there,'].concat(m.intro).map(function (x) { return '<p style="margin:0 0 16px;">' + esc(x).replace(/CE-\w{6}/g, '<span style="white-space:nowrap;">$&</span>') + '</p>'; }).join('') +
    '<table role="presentation" cellpadding="0" cellspacing="0" style="margin:22px 0 14px;"><tr><td style="background:#c8553d;border-radius:3px;"><a href="' + esc(m.button[1]) + '" style="' + font + 'display:inline-block;padding:14px 30px;font-size:16px;font-weight:700;color:#ffffff;text-decoration:none;">' + esc(m.button[0]) + '</a></td></tr></table>' +
    (m.under ? '<p style="margin:0 0 16px;font-size:14px;' + grey + '">' + m.under.map(esc).join('<br>') + '</p>' : '') +
    title(m.itemsTitle, 'h2', 16) + '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="border-top:1px solid #d5d9dc;">' +
    m.items.map(function (i) {
      return '<tr><td width="84" style="padding:12px 14px 12px 0;' + line + '">' + (i.img ? '<img src="' + esc(i.img) + '" width="84" height="84" alt="" style="display:block;border:0;width:84px;height:84px;border-radius:3px;">' : '') + '</td><td style="' + font + 'font-size:15px;line-height:1.45;color:#1f2326;padding:12px 0;' + line + '"><strong>' + esc(i.name) + '</strong>' +
        (i.note ? '<br><span style="font-size:14px;' + grey + '">' + esc(i.note) + '</span>' : '') + '<br><span style="font-size:14px;' + grey + '">Quantity: ' + i.qty + '</span></td>' + (m.totals.length ? '<td align="right" style="' + font + 'font-size:15px;color:#1f2326;padding:12px 0 12px 12px;' + line + '">' + i.price + '</td>' : '') + '</tr>';
    }).join('') + m.totals.map(function (r, n) { var last = n === m.totals.length - 1, s = font + 'font-size:15px;color:#1f2326;padding:10px 0;' + line + (last ? 'font-weight:700;' : ''); return '<tr><td colspan="2" style="' + s + '">' + r[0] + '</td><td align="right" style="' + s + '">' + r[1] + '</td></tr>'; }).join('') + '</table>' +
    '<p style="margin:20px 0 8px;font-size:15px;"><strong>Shipping to</strong><br>' + where.map(esc).join('<br>') + '</p>' +
    (m.steps.length ? title('What Happens Next', 'h2', 16) + '<table role="presentation" width="100%" cellpadding="0" cellspacing="0">' + m.steps.map(function (s, i) {
      return '<tr><td valign="top" style="' + font + 'font-size:17px;line-height:1.35;font-weight:700;color:#c8553d;width:34px;padding:0 0 14px;">' + (i + 1) + '</td><td valign="top" style="' + font + 'font-size:15px;line-height:1.5;color:#1f2326;padding:0 0 14px;"><strong>' + esc(s[0]) + '.</strong> ' + esc(s[1]) + '</td></tr>';
    }).join('') + '</table>' : '') +
    '<p style="margin:16px 0 20px;">If you have a question about your order, reply to this email or use the <a href="' + SITE + '/contact" style="color:#c8553d;">contact page</a> on our website.</p>' + // no phone number (owner, 2026-12-31)
    '</td></tr><tr><td style="' + font + 'font-size:13px;line-height:1.7;' + grey + 'padding:16px 28px 24px;border-top:1px solid #d5d9dc;">' +
    [['Returns', SITE + '/merchandise#returns'], ['Instagram', INSTAGRAM], ['Facebook', FACEBOOK], ['LinkedIn', LINKEDIN]].map(function (l) { return '<a href="' + l[1] + '" style="color:#3e5c4d;">' + l[0] + '</a>'; }).join(' &nbsp;·&nbsp; ') +
    '<br>You\'re getting this email because you ordered from contour-expeditions.com.</td></tr></table></td></tr></table></body></html>';
  var text = [first ? 'Hi ' + first + ',' : 'Hi there,'].concat(m.intro, [m.button[0] + ': ' + m.button[1] + (m.under ? '\n' + m.under.join('\n') : ''),
    m.itemsTitle.toUpperCase() + '\n' + m.items.map(function (i) { return i.qty + ' x ' + i.name + (i.note ? ' (' + i.note + ')' : '') + (m.totals.length ? ', ' + i.price : ''); }).concat(m.totals.map(function (r) { return r.join(': '); })).join('\n'), 'SHIPPING TO\n' + where.join('\n')],
    m.steps.length ? ['WHAT HAPPENS NEXT\n' + m.steps.map(function (s, i) { return (i + 1) + '. ' + s[0] + '. ' + s[1]; }).join('\n')] : [], ['If you have a question about your order, reply to this email or use the contact page on our website: ' + SITE + '/contact', 'Contour Expeditions\n' + SITE]).join('\n\n');
  return { subject: m.subject, html: html, text: text };
}

function esc(x) { return String(x).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
function dollars(n) { return '$' + (n % 1 ? n.toFixed(2) : n); }
