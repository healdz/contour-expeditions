(function () {
  "use strict";
  var S = window.SHOP, $ = function (s, r) { return (r || document).querySelector(s); }, root = $("#shop");
  var IMG = "assets/shop/", st = { trip: "via-alpina", fit: "men", view: null, img: 0, size: "", color: 0, qty: 1, amount: 50 }, basket = [], last = null;
  try { basket = JSON.parse(sessionStorage.getItem("cart")) || []; } catch (e) { basket = []; }
  // A discount code, typed in the cart or from a link such as /merchandise#code=ABC. The order script checks it and works out the prices.
  var code = "", price = null, asked = 0; try { code = sessionStorage.getItem("code") || ""; } catch (e) { /* the code just isn't kept after a reload */ }
  if (/^#code=/.test(location.hash)) { code = decodeURIComponent(location.hash.slice(6)).slice(0, 40); keepCode(); history.replaceState(null, "", location.pathname); }
  if (S.private && !code) S.orders = "";   // not open to everyone yet
  function keepCode() { try { sessionStorage.setItem("code", code); } catch (e) { /* as above */ } }
  if (S.orders) S.products = S.products.filter(function (p) { return !p.later; });
  var esc = function (t) { return String(t).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); };
  var trip = function (id) { return S.trips.filter(function (t) { return t.id === id; })[0]; };
  var prod = function (id) { return S.products.filter(function (p) { return p.id === id; })[0]; };
  // The colors the item comes in: one list, or one for each cut.
  var colors = function (p, fit) { return p.colors ? p.colors[fit || st.fit] || p.colors : []; };
  var pick = function (s, p, o) {
    var c = colors(p, o.fit)[o.color] || "", slug = c.toLowerCase().replace(/ /g, "-");   // {c}: nothing for an item's first color, "-navy" and so on for the others
    return s.replace("{trip}", o.trip).replace("{fit}", o.fit).replace("{color}", slug).replace("{c}", o.color ? "-" + slug : "");
  };
  var src = function (p, i, o) { return IMG + pick(p.imgs[i], p, o) + ".jpg"; };
  var alt = function (p, o) { return p.alt.replace("{trip}", trip(o.trip).name).replace("{color}", (colors(p, o.fit)[o.color] || "").replace(/.+/, function (c) { return p.alt[0] === "{" ? c : c.toLowerCase(); })); };
  // The sizes the item really comes in: one list, or one for each cut.
  var sizes = function (p) { var few = p.colorSizes && (p.colorSizes[st.fit] || p.colorSizes)[colors(p)[st.color]]; return few || p.sizes[st.fit] || p.sizes; };
  var price = function (p) { return (p.from ? "From " : "") + "$" + p.price + (p.unit ? " " + p.unit : ""); };
  var hex = function (t, cls) { return '<img class="' + (cls || "hx") + '" src="' + IMG + 'pick-' + t.id + '.webp" width="420" height="476" alt="" loading="lazy">'; };

  function card(p) {
    var cs = colors(p), tag = p.map || p.only ? trip(st.trip).name + (cs.length ? ", " + cs.length + " colors" : "") : cs.join(", ").replace(/, ([^,]*)$/, " or $1");
    return '<a class="sh-card" href="#' + p.id + '" data-go="' + p.id + '"><span class="sh-pic"><img src="' + src(p, 0, { trip: st.trip, fit: st.fit, color: 0 }) + '" alt="' + esc(alt(p, { trip: st.trip, color: 0 })) + '" width="1200" height="1200" loading="lazy"></span>' +
      '<span class="sh-t"><b>' + p.name + "</b><span>" + price(p) + "</span></span>" + (tag ? '<span class="sh-tag">' + esc(tag) + "</span>" : "") + "</a>";
  }
  // The items of one section, under their headings.
  function groups(section) {
    var seen = [], list = S.products.filter(function (p) { return p.section === section && (!p.only || p.only === st.trip); });
    list.forEach(function (p) { if (seen.indexOf(p.group) < 0) seen.push(p.group); });
    return seen.map(function (g) {
      var of = list.filter(function (p) { return p.group === g; });
      return '<div class="sh-row"><h3>' + g + "</h3>" + (of.some(function (p) { return p.fits; }) ? fitBar() : "") + '</div><div class="sh-grid sh-n' + of.length + '">' + of.map(card).join("") + "</div>"; }).join("");
  }
  function fitBar() {
    return '<div class="sh-seg" role="group" aria-label="Show clothing for">' + [["men", "Men's"], ["women", "Women's"]].map(function (f) {
      return '<button type="button" data-fit="' + f[0] + '" aria-pressed="' + (st.fit === f[0]) + '">' + f[1] + "</button>"; }).join("") + "</div>";
  }
  function hexes(big) {
    return '<div class="sh-hexes' + (big ? " sh-big" : "") + '" role="group" aria-label="Trip map">' + S.trips.map(function (t) {
      return '<button type="button" data-trip="' + t.id + '" aria-pressed="' + (t.id === st.trip) + '">' + hex(t) + "<span>" + esc(t.name) + "</span></button>"; }).join("") + "</div>";
  }

  function shop() {
    var t = trip(st.trip);
    return '<section class="sh-sec" id="trip-merch"><div class="container"><h2>Trip Merch</h2><p class="sh-lead">Every item here is made with the map of the trip you pick, drawn from real elevation data.</p>' +
      '<ol class="steps steps-3 sh-steps">' + [["Pick Your Trip", "Choose one you\'ve been on, or one you\'re dreaming of."], ["Pick Your Merchandise", "Choose a hoodie, T-shirt, mug, bottle or stickers."], ["We Send You Merch Customized to Your Trip", "We make it after you order, then ship it to you."]].map(function (x, i) {
        return '<li><span class="pin" aria-hidden="true">' + (i + 1) + "</span><div><h3>" + x[0] + "</h3><p>" + x[1] + "</p></div></li>"; }).join("") + '</ol><h3 class="sh-now"><span class="pin">1</span>Pick Your Trip</h3>' + hexes(true) +
      '<div class="sh-banner" id="sh-trip"><img src="' + IMG + t.photo + '.jpg" alt="" width="1300" height="867"><div>' + '<img class="hx-l" src="' + IMG + "map-" + t.id + '.webp" width="900" height="1020" alt="">' +
      '<div><span class="coords">' + esc(t.place) + "</span><h3>" + esc(t.name) + "</h3><p>" + esc(t.map) + '</p><a class="text-link" href="trips/' + t.page + '">See this trip →</a></div></div></div><h3 class="sh-now"><span class="pin">2</span>Pick Your Merchandise</h3>' + groups("trip") + "</div></section>" +
      '<section class="sh-sec sh-logo" id="contour-merch"><div class="container"><h2>Contour Merch</h2><p class="sh-lead">For the trips you\'ve done, the ones you\'re planning, and every day in between. These have our logo or our ridgelines on them.</p>' + groups("logo") + "</div></section>";
  }

  function shipFact(p) {   // the bottles' pages say nothing about free shipping (owner, 2026-12-31)
    var s = S.shipping;
    return "Shipping in the US is $" + s.items + " per order" + (p.sticker ? ", or $" + s.stickersOnly + " if you only order stickers" : "") + (/^bottle/.test(p.id) ? "" : ". Orders of $" + s.freeFrom + " or more ship free");
  }

  function item() {
    var p = prod(st.view), t = trip(st.trip), h = '<section class="sh-sec sh-first"><div class="container"><a class="sh-back" href="#trip-merch" data-back>← Back to the shop</a><div class="sh-item"><div class="sh-shots' + (p.imgs.length > 1 ? "" : " sh-one") + '">';
    var shot = function (i) { return (p.shots || [])[i] || "Photo"; };
    h += '<div class="sh-main"><img src="' + src(p, st.img, st) + '" alt="' + esc(st.img ? p.name + ": " + shot(st.img) : alt(p, st)) + '" width="1200" height="1200"></div>';
    if (p.imgs.length > 1) h += '<div class="sh-thumbs">' + p.imgs.map(function (_, i) { return '<button type="button" data-img="' + i + '" aria-pressed="' + (st.img === i) + '" aria-label="' + esc(shot(i)) + '"><img src="' + src(p, i, st) + '" alt=""></button>'; }).join("") + "</div>";
    h += '</div><form class="sh-buy" novalidate><h2 tabindex="-1">' + p.name + '</h2><p class="sh-price">$' + (p.amounts ? st.amount : p.price) + (p.unit ? " " + p.unit : "") + (p.amounts ? "" : S.orders ? "" : ' <span class="sh-sample">Sample price</span>') + "</p><p>" + p.text + "</p>";
    if (p.map) h += '<div class="sh-f"><div class="sh-lab">Trip map: <b>' + esc(t.name) + "</b></div>" + hexes() + "</div>";
    if (p.fits) h += '<div class="sh-f"><div class="sh-lab">Fit</div>' + fitBar() + "</div>";
    if (p.colors) h += '<div class="sh-f"><div class="sh-lab">Color: <b>' + colors(p)[st.color] + '</b></div><div class="sh-colors" role="group" aria-label="Color">' + colors(p).map(function (c, i) { return '<button type="button" data-color="' + i + '" aria-pressed="' + (i === st.color) + '"><i style="background:' + S.swatches[c] + '"></i>' + c + "</button>"; }).join("") + "</div></div>";
    if (p.sizes) h += '<div class="sh-f"><div class="sh-lab">Size</div><div class="sh-sizes" role="group" aria-label="Size">' + sizes(p).map(function (z) { return '<button type="button" data-size="' + z + '" aria-pressed="' + (z === st.size) + '">' + z + "</button>"; }).join("") + '</div><p class="sh-err" role="alert" hidden>Pick a size first.</p></div>';
    if (p.amounts) h += '<div class="sh-f"><div class="sh-lab">Amount</div><div class="sh-sizes" role="group" aria-label="Amount">' + p.amounts.map(function (a) { return '<button type="button" data-amount="' + a + '" aria-pressed="' + (a === st.amount) + '">$' + a + "</button>"; }).join("") + "</div></div>";
    h += '<div class="sh-add"><div class="sh-qty"><button type="button" data-q="-1" aria-label="One fewer">−</button><output aria-label="Quantity">' + st.qty + '</output><button type="button" data-q="1" aria-label="One more">+</button></div><button class="btn" type="submit">Add to Cart</button></div>';
    h += '<ul class="checklist">' + p.facts.concat(p.amounts ? [] : [shipFact(p), "Made after you order it, then shipped to you", "The pictures are previews of our design on the real product, so yours may look a little different"]).map(function (f) { return "<li>" + f + "</li>"; }).join("") + "</ul></form></div></div></section>";
    return h;
  }

  function draw(top) {
    var f = document.activeElement, sel = null;
    if (f && root.contains(f)) ["trip", "fit", "size", "color", "amount", "img", "q"].forEach(function (k) { if (f.hasAttribute("data-" + k)) sel = "button[data-" + k + '="' + f.getAttribute("data-" + k) + '"]'; });
    root.innerHTML = st.view ? item() : shop(); document.body.classList.toggle("sh-viewing", !!st.view);
    if (top) { window.scrollTo(0, 0); var h = $(".sh-buy h2"); if (h) h.focus({ preventScroll: true }); }
    else if (sel) { var again = root.querySelector(sel); if (again) again.focus({ preventScroll: true }); }
  }
  function count() { return basket.reduce(function (n, l) { return n + l.qty; }, 0); }
  function drawBasket() {
    $("#sh-count").textContent = count(); $("#sh-open").hidden = !basket.length;
    $("#sh-lines").innerHTML = basket.length ? basket.map(function (l, i) {
      return '<li><img src="' + l.img + '" alt=""><div><b>' + l.name + "</b><span>" + esc(l.note) + '</span><span class="sh-qty"><button type="button" data-line="' + i + '" data-d="-1" aria-label="One fewer ' + l.name + '">−</button><output>' + l.qty + '</output><button type="button" data-line="' + i + '" data-d="1" aria-label="One more ' + l.name + '">+</button></span></div><strong>$' + l.price * l.qty + "</strong></li>"; }).join("") : '<li class="sh-none">Your cart is empty.</li>';
    var sum = basket.reduce(function (n, l) { return n + l.price * l.qty; }, 0), free = S.shipping.freeFrom;
    var left = basket.filter(function (l) { return (prod(l.id) || {}).notForFree; }), counts = left.reduce(function (n, l) { return n - l.price * l.qty; }, sum);
    var ship = !sum || counts >= free ? 0 : basket.every(function (l) { return (prod(l.id) || {}).sticker; }) ? S.shipping.stickersOnly : S.shipping.items;
    $("#sh-items").textContent = "$" + sum; $("#sh-ship").textContent = ship ? "$" + ship : sum ? "Free" : "$0"; $("#sh-total").textContent = "$" + (sum + ship);
    $("#sh-free").hidden = !ship; $("#sh-free").textContent = "Add $" + (free - counts) + " more to get free shipping." + (left.length ? " The " + left.map(function (l) { return l.name; }).filter(function (n, i, a) { return a.indexOf(n) === i; }).join(" and the ") + (left.length > 1 && left.some(function (l) { return l.name !== left[0].name; }) ? " don't" : " doesn't") + " count toward it." : "");
    $("#sh-code").hidden = !S.orders || !basket.length; $("#sh-offrow").hidden = true; $("#sh-sl").textContent = "Shipping in the US";
    if (S.orders && code && basket.length) useCode();
    $("#sh-pay").disabled = !basket.length; $("#sh-pay").hidden = !S.orders; $("#sh-note").hidden = !!S.orders;
    if (!S.orders) $("#sh-note").textContent = "You can't order online yet. We're setting up payments now, and your cart won't be saved when you close this tab.";
    try { sessionStorage.setItem("cart", JSON.stringify(basket)); } catch (e) { /* the cart just isn't kept after a reload */ }
  }

  function ask(more) {
    var b = { items: basket.map(function (l) { return { id: l.id, trip: l.trip, fit: l.fit, size: l.size, color: l.color, qty: l.qty }; }) }; if (code) b.code = code;
    for (var k in more) b[k] = more[k];
    return fetch(S.orders, { method: "POST", body: JSON.stringify(b) }).then(function (r) { return r.json(); });
  }
  // Asks the order script what the cart costs with the code. Only the newest answer counts, because the cart can change in between.
  function useCode() {
    var n = ++asked, note = $("#sh-cn"), say = function (t) { note.hidden = false; note.textContent = t; }, money = function (x) { return "$" + (x % 1 ? x.toFixed(2) : x); }; price = null; say("Checking your code…");
    var no = function (t) { if (n !== asked) return; if (!S.private) { code = ""; keepCode(); } say(t || "We couldn't check your code. Please try again."); };
    ask({ check: true }).then(function (r) {
      if (n !== asked) return; if (!r.price) return no(r.error); price = r.price;
      var sum = basket.reduce(function (t, l) { return t + l.price * l.qty; }, 0);
      if (price.off === "at cost") { $("#sh-free").hidden = true; if (!price.capped) $("#sh-sl").textContent = "Shipping, tax and card fee"; }
      $("#sh-offrow").hidden = false; $("#sh-off").textContent = "−" + money(Math.round((sum - price.items) * 100) / 100); $("#sh-ship").textContent = price.shipping ? money(price.shipping) : "Free"; $("#sh-total").textContent = money(price.total);
      say(price.capped ? "Your code is applied. This is the lowest price we can offer on these items." : price.off === "at cost" ? "Your code is applied. You pay what this order costs us." : "Your code is applied: " + price.off + " off.");
    }).catch(function () { no(); });
  }

  // Sends the cart to our order script, which checks every price itself and answers with a Stripe payment page.
  function pay() {
    var note = $("#sh-note"), b = $("#sh-pay"); note.hidden = false;
    b.disabled = true; note.textContent = "Opening the payment page…";
    var bad = function (t) { b.disabled = false; note.textContent = t || "We couldn't open the payment page. Please try again, or contact us and we'll help you order."; };
    ask().then(function (r) { if (/^https:\/\/checkout\.stripe\.com\//.test(r.url || "")) location.href = r.url; else bad(r.error); }).catch(function () { bad(); });
  }

  // After a change of trip or fit, go back to the first photo if the one showing doesn't show that choice.
  function keep(what) { var p = st.view && prod(st.view); if (p && !what.test(p.imgs[st.img])) st.img = 0; if (p && p.sizes && sizes(p).indexOf(st.size) < 0) st.size = ""; }
  root.addEventListener("click", function (ev) {
    var b = ev.target.closest("button, a"); if (!b) return; var g = function (k) { return b.getAttribute("data-" + k); };
    if (b.hasAttribute("data-go")) { ev.preventDefault(); last = window.pageYOffset; var p = prod(g("go")); st.view = p.id; st.img = 0; st.size = ""; st.color = 0; st.qty = 1; st.fromShop = true; history.pushState({ v: p.id }, "", "#" + p.id); return draw(true); }
    if (b.hasAttribute("data-back")) { ev.preventDefault(); if (st.fromShop) return history.back(); st.view = null; history.replaceState(null, "", location.pathname); return draw(true); }
    if (g("trip")) { st.trip = g("trip"); keep(/\{trip\}/); return draw(); }
    if (g("fit")) { var v = st.view && prod(st.view), was = v && colors(v)[st.color]; st.fit = g("fit"); if (v) st.color = Math.max(0, colors(v).indexOf(was)); keep(/\{fit\}/); return draw(); }
    if (g("img")) { st.img = +g("img"); return draw(); }
    if (g("size")) { st.size = g("size"); return draw(); }
    if (g("color")) { st.color = +g("color"); keep(/\{c(olor)?\}/); return draw(); }
    if (g("amount")) { st.amount = +g("amount"); return draw(); }
    if (g("q")) { st.qty = Math.min(20, Math.max(1, st.qty + +g("q"))); return draw(); }
  });
  root.addEventListener("submit", function (ev) {
    ev.preventDefault(); var p = prod(st.view); if (p.sizes && !st.size) { $(".sh-err").hidden = false; return; }
    var note = [p.map && trip(st.trip).name, p.fits && (st.fit === "men" ? "Men's" : "Women's"), p.sizes && st.size, p.colors && colors(p)[st.color]].filter(Boolean).join(", "), pr = p.amounts ? st.amount : p.price;
    var same = basket.filter(function (l) { return l.name === p.name && l.note === note && l.price === pr; })[0];
    if (same) same.qty += st.qty; else basket.push({ id: p.id, trip: p.map ? st.trip : "", fit: p.fits ? st.fit : "", size: p.sizes ? st.size : "", color: p.colors ? colors(p)[st.color] : "", name: p.name, note: note, price: pr, qty: st.qty, img: src(p, 0, st) });
    drawBasket(); $("#sh-basket").showModal();
  });
  $("#sh-code").addEventListener("submit", function (ev) { ev.preventDefault(); var v = $("#sh-ci").value.trim(); if (!v) return; code = v; keepCode(); $("#sh-ci").value = ""; drawBasket(); });
  $("#sh-cx").addEventListener("click", function () { code = ""; asked++; keepCode(); $("#sh-cn").hidden = true; drawBasket(); });
  document.addEventListener("click", function (ev) {
    var b = ev.target.closest("[data-line], #sh-open, #sh-close, #sh-pay, #sh-rl"); if (!b) { if (ev.target.id === "sh-basket") ev.target.close(); return; }
    if (b.id === "sh-open") { drawBasket(); $("#sh-basket").showModal(); }
    else if (b.id === "sh-close") $("#sh-basket").close();
    else if (b.id === "sh-pay") pay();
    else if (b.id === "sh-rl") { ev.preventDefault(); $("#sh-basket").close(); $("#returns").scrollIntoView(); }
    else { var i = +b.getAttribute("data-line"), d = +b.getAttribute("data-d"); basket[i].qty += d; if (!basket[i].qty) basket.splice(i, 1); drawBasket(); }
  });
  window.addEventListener("popstate", function () { var v = history.state && history.state.v; if (!v && !st.view) return; st.view = v || null; draw(true); if (!v && last !== null) window.scrollTo(0, last); });
  var first = location.hash.slice(1); if (prod(first)) { st.view = first; history.replaceState({ v: first }, "", "#" + first); } else if (trip(first.replace("trip-", ""))) st.trip = first.replace("trip-", "");   // links such as /merchandise#hoodie-hex or #trip-vajolet
  window.addEventListener("pageshow", function (e) { if (e.persisted) drawBasket(); });   // back from the payment page
  draw(); drawBasket(); if (/^(trip|contour)-merch$/.test(first)) document.getElementById(first).scrollIntoView();
})();
