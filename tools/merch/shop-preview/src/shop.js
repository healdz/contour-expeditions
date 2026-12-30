(function () {
  "use strict";
  var S = window.SHOP, $ = function (s, r) { return (r || document).querySelector(s); }, root = $("#shop");
  var st = { layout: "trip", trip: "via-alpina", fit: "men", kind: "all", view: null, img: 0, size: "", color: 0, qty: 1, amount: 50, open: false }, basket = [], last = null;
  var esc = function (t) { return String(t).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); };
  var trip = function (id) { return S.trips.filter(function (t) { return t.id === id; })[0]; };
  var prod = function (id) { return S.products.filter(function (p) { return p.id === id; })[0]; };
  var pick = function (s, p, o) {
    return s.replace("{trip}", o.trip).replace("{fit}", o.fit).replace("{color}", (p.colors[o.color] || "").toLowerCase());
  };
  var src = function (p, i, o) { return "img/" + pick(p.imgs[i], p, o) + ".jpg"; };
  var alt = function (p, o) { return p.alt.replace("{trip}", trip(o.trip).name).replace("{color}", p.colors[o.color] || ""); };
  var price = function (p) { return (p.from ? "From " : "") + "$" + p.price + (p.unit ? " " + p.unit : ""); };
  var hex = function (t, cls) { return '<img class="' + (cls || "hx") + '" src="img/swatch-' + t.id + '.webp" width="180" height="204" alt="" loading="lazy">'; };

  function card(p, o) {
    var tag = p.map ? (o.showTrip ? trip(o.trip).name : S.trips.length + " trip maps") : (p.colors.length > 1 ? p.colors.length + " colors" : "");
    return '<a class="sh-card" href="#' + p.id + '" data-go="' + p.id + '" data-trip="' + o.trip + '"><span class="sh-pic"><img src="' + src(p, 0, o) + '" alt="' + esc(alt(p, o)) + '" width="960" height="1200" loading="lazy"></span>' +
      '<span class="sh-t"><b>' + p.name + "</b><span>" + price(p) + "</span></span>" + (tag ? '<span class="sh-tag">' + esc(tag) + "</span>" : "") + "</a>";
  }
  function fitBar() {
    return '<div class="sh-seg" role="group" aria-label="Show clothing for">' + [["men", "Men's"], ["women", "Women's"]].map(function (f) {
      return '<button type="button" data-fit="' + f[0] + '" aria-pressed="' + (st.fit === f[0]) + '">' + f[1] + "</button>"; }).join("") + "</div>";
  }
  function hexes(big) {
    return '<div class="sh-hexes' + (big ? " sh-big" : "") + '" role="group" aria-label="Trip map">' + S.trips.map(function (t) {
      return '<button type="button" data-trip="' + t.id + '" aria-pressed="' + (t.id === st.trip) + '">' + hex(t) + "<span>" + esc(t.name) + "</span></button>"; }).join("") + "</div>";
  }

  // Layout 1: pick a trip, and everything below shows that trip's map.
  function byTrip() {
    var t = trip(st.trip), o = { trip: st.trip, fit: st.fit, color: 0, showTrip: true };
    var maps = S.products.filter(function (p) { return p.map; }), rest = S.products.filter(function (p) { return !p.map; });
    return '<section class="sh-pick"><div class="container"><h2>Pick Your Trip</h2><p>Each map shows the real contour lines of the place, drawn from elevation data.</p>' + hexes(true) + "</div></section>" +
      '<section class="sh-sec" id="sh-trip"><div class="container"><div class="sh-banner"><img src="photos/' + t.photo + '.jpg" alt="" width="1100" height="700"><div>' + hex(t, "hx-l") +
      '<div><span class="coords">' + esc(t.place) + "</span><h2>" + esc(t.name) + "</h2><p>" + esc(t.map) + '</p><a class="text-link" target="_blank" rel="noopener" href="https://contour-expeditions.com/trips/' + t.page + '">See this trip →</a></div></div></div>' +
      '<div class="sh-row"><h3>With the ' + esc(t.name) + " Map</h3>" + fitBar() + '</div><div class="sh-grid sh-feature">' + maps.map(function (p) { return card(p, o); }).join("") + "</div></div></section>" +
      '<section class="sh-sec"><div class="container"><div class="sh-row"><h3>With Our Logo</h3></div><div class="sh-grid">' + rest.map(function (p) { return card(p, o); }).join("") + "</div></div></section>";
  }
  // Layout 2: browse by item; the map is picked on the item's own page.
  function byItem() {
    var shown = S.products.filter(function (p) { return st.kind === "all" || p.kind === st.kind; }), n = 0, mix = ["via-alpina", "cotopaxi", "huayhuash", "triglav", "vajolet"];
    return '<section class="sh-sec sh-first"><div class="container"><div class="sh-tools"><div class="sh-kinds" role="group" aria-label="Kind of item">' + S.kinds.map(function (k) {
      return '<button type="button" data-kind="' + k[0] + '" aria-pressed="' + (k[0] === st.kind) + '">' + esc(k[1]) + "</button>"; }).join("") + "</div>" + fitBar() + '</div><div class="sh-grid">' +
      shown.map(function (p) { return card(p, { trip: p.map ? mix[S.products.indexOf(p) % mix.length] : st.trip, fit: st.fit, color: 0 }); }).join("") + "</div></div></section>";
  }

  function item() {
    var p = prod(st.view), t = trip(st.trip), h = '<section class="sh-sec sh-first"><div class="container"><a class="sh-back" href="#shop" data-back>← Back to the shop</a><div class="sh-item"><div class="sh-shots' + (p.map ? "" : " sh-one") + '">';
    h += '<div class="sh-main"><img src="' + (st.img === 9 ? "img/map-" + st.trip + ".webp" : src(p, st.img, st)) + '" class="' + (st.img === 9 ? "is-map" : "") + '" alt="' + esc(st.img === 9 ? "The " + t.name + " map" : st.img ? "Front, with the logo on the left chest" : alt(p, st)) + '" width="960" height="1200"></div>';
    if (p.map) {
      h += '<div class="sh-thumbs">' + p.imgs.map(function (_, i) { return '<button type="button" data-img="' + i + '" aria-pressed="' + (st.img === i) + '" aria-label="' + (i ? "Front" : p.imgs.length > 1 ? "Back" : "Photo") + '"><img src="' + src(p, i, st) + '" alt=""></button>'; }).join("") +
        '<button type="button" data-img="9" aria-pressed="' + (st.img === 9) + '" aria-label="Map close up"><img class="is-map" src="img/map-' + st.trip + '.webp" alt=""></button></div>';
    }
    h += '</div><form class="sh-buy" novalidate><h2 tabindex="-1">' + p.name + '</h2><p class="sh-price">$' + (p.amounts ? st.amount : p.price) + (p.unit ? " " + p.unit : "") + (p.amounts ? "" : ' <span class="sh-sample">Sample price</span>') + "</p><p>" + p.text + "</p>";
    if (p.map) {
      if (st.layout === "trip" && !st.open) h += '<div class="sh-f"><div class="sh-chosen">' + hex(t) + "<div><small>Trip map</small><b>" + esc(t.name) + '</b></div><button type="button" class="btn btn-outline btn-small" data-change>Change</button></div></div>';
      else h += '<div class="sh-f"><div class="sh-lab">Trip map: <b>' + esc(t.name) + "</b></div>" + hexes() + "</div>";
    }
    if (p.fits) h += '<div class="sh-f"><div class="sh-lab">Fit</div>' + fitBar() + "</div>";
    if (p.colors.length > 1) h += '<div class="sh-f"><div class="sh-lab">Color: <b>' + p.colors[st.color] + '</b></div><div class="sh-seg" role="group" aria-label="Color">' + p.colors.map(function (c, i) { return '<button type="button" data-color="' + i + '" aria-pressed="' + (i === st.color) + '">' + c + "</button>"; }).join("") + "</div></div>";
    if (p.sizes) h += '<div class="sh-f"><div class="sh-lab">Size</div><div class="sh-sizes" role="group" aria-label="Size">' + S.sizes[p.sizes].map(function (z) { return '<button type="button" data-size="' + z + '" aria-pressed="' + (z === st.size) + '">' + z + "</button>"; }).join("") + '</div><p class="sh-err" role="alert" hidden>Pick a size first.</p></div>';
    if (p.amounts) h += '<div class="sh-f"><div class="sh-lab">Amount</div><div class="sh-sizes" role="group" aria-label="Amount">' + p.amounts.map(function (a) { return '<button type="button" data-amount="' + a + '" aria-pressed="' + (a === st.amount) + '">$' + a + "</button>"; }).join("") + "</div></div>";
    h += '<div class="sh-add"><div class="sh-qty"><button type="button" data-q="-1" aria-label="One fewer">−</button><output aria-label="Quantity">' + st.qty + '</output><button type="button" data-q="1" aria-label="One more">+</button></div><button class="btn" type="submit">Add to Cart</button></div>';
    h += '<ul class="checklist">' + p.facts.concat(p.amounts ? [] : ["Made after you order it, then shipped to you"]).map(function (f) { return "<li>" + f + "</li>"; }).join("") + "</ul></form></div></div></section>";
    return h;
  }

  function draw(top) {
    var f = document.activeElement, sel = null;
    if (f && root.contains(f)) ["trip", "fit", "kind", "size", "color", "amount", "img", "q"].forEach(function (k) { if (f.hasAttribute("data-" + k) && !f.hasAttribute("data-go")) sel = "button[data-" + k + '="' + f.getAttribute("data-" + k) + '"]'; });
    root.innerHTML = '<section class="sh-head' + (st.view ? " sh-short" : "") + '"><div class="container"><h1>Contour Merchandise</h1>' + (st.view ? "" : "<p>" + (st.layout === "trip" ? "Pick a trip you've been on, or one you're dreaming of, and wear its map." : "Clothing, hats and gear with our logo. Many of them come with the map of a trip you choose.") + "</p>") + "</div></section>" +
      (st.view ? item() : st.layout === "trip" ? byTrip() : byItem());
    document.querySelectorAll("[data-layout]").forEach(function (b) { b.setAttribute("aria-pressed", b.getAttribute("data-layout") === st.layout); });
    if (top) { window.scrollTo(0, 0); var h = $(".sh-buy h2"); if (h) h.focus({ preventScroll: true }); }
    else if (sel) { var again = root.querySelector(sel); if (again) again.focus({ preventScroll: true }); }
  }
  function count() { return basket.reduce(function (n, l) { return n + l.qty; }, 0); }
  function drawBasket() {
    $("#sh-count").textContent = count(); $("#sh-open").hidden = !basket.length;
    $("#sh-lines").innerHTML = basket.length ? basket.map(function (l, i) {
      return '<li><img src="' + l.img + '" alt=""><div><b>' + l.name + "</b><span>" + esc(l.note) + '</span><span class="sh-qty"><button type="button" data-line="' + i + '" data-d="-1" aria-label="One fewer ' + l.name + '">−</button><output>' + l.qty + '</output><button type="button" data-line="' + i + '" data-d="1" aria-label="One more ' + l.name + '">+</button></span></div><strong>$' + l.price * l.qty + "</strong></li>"; }).join("") : '<li class="sh-none">Your cart is empty.</li>';
    $("#sh-total").textContent = "$" + basket.reduce(function (n, l) { return n + l.price * l.qty; }, 0);
    $("#sh-pay").disabled = !basket.length; $("#sh-note").hidden = true;
  }

  root.addEventListener("click", function (ev) {
    var b = ev.target.closest("button, a"); if (!b) return; var g = function (k) { return b.getAttribute("data-" + k); };
    if (b.hasAttribute("data-go")) { ev.preventDefault(); last = window.pageYOffset; var p = prod(g("go")); st.view = p.id; st.trip = p.map ? g("trip") : st.trip; st.img = 0; st.size = ""; st.color = 0; st.qty = 1; st.open = false; history.pushState({ v: p.id }, "", "#" + p.id); return draw(true); }
    if (b.hasAttribute("data-back")) { ev.preventDefault(); if (history.state && history.state.v) return history.back(); st.view = null; return draw(true); }
    if (b.hasAttribute("data-change")) { st.open = true; return draw(); }
    if (g("trip")) { st.trip = g("trip"); if (st.img === 1) st.img = 0; draw(); if (!st.view) { var e = $("#sh-trip"), r = e.getBoundingClientRect(); if (r.top > window.innerHeight * .75) window.scrollBy({ top: r.top - window.innerHeight * .55, behavior: "smooth" }); } return; }
    if (g("fit")) { st.fit = g("fit"); if (st.view) st.img = 0; return draw(); }
    if (g("kind")) { st.kind = g("kind"); return draw(); }
    if (g("img")) { st.img = +g("img"); return draw(); }
    if (g("size")) { st.size = g("size"); return draw(); }
    if (g("color")) { st.color = +g("color"); return draw(); }
    if (g("amount")) { st.amount = +g("amount"); return draw(); }
    if (g("q")) { st.qty = Math.min(20, Math.max(1, st.qty + +g("q"))); return draw(); }
  });
  root.addEventListener("submit", function (ev) {
    ev.preventDefault(); var p = prod(st.view); if (p.sizes && !st.size) { $(".sh-err").hidden = false; return; }
    var note = [p.map && trip(st.trip).name, p.fits && (st.fit === "men" ? "Men's" : "Women's"), p.sizes && st.size, p.colors.length > 1 && p.colors[st.color]].filter(Boolean).join(", "), pr = p.amounts ? st.amount : p.price;
    var same = basket.filter(function (l) { return l.name === p.name && l.note === note && l.price === pr; })[0];
    if (same) same.qty += st.qty; else basket.push({ name: p.name, note: note, price: pr, qty: st.qty, img: src(p, 0, st) });
    drawBasket(); $("#sh-basket").showModal();
  });
  document.addEventListener("click", function (ev) {
    var b = ev.target.closest("[data-layout], [data-line], #sh-open, #sh-close, #sh-pay"); if (!b) { if (ev.target.id === "sh-basket") ev.target.close(); return; }
    if (b.hasAttribute("data-layout")) { st.layout = b.getAttribute("data-layout"); st.view = null; st.kind = "all"; history.replaceState(null, "", "#shop"); draw(true); }
    else if (b.id === "sh-open") { drawBasket(); $("#sh-basket").showModal(); }
    else if (b.id === "sh-close") $("#sh-basket").close();
    else if (b.id === "sh-pay") $("#sh-note").hidden = false;
    else { var i = +b.getAttribute("data-line"), d = +b.getAttribute("data-d"); basket[i].qty += d; if (!basket[i].qty) basket.splice(i, 1); drawBasket(); }
  });
  window.addEventListener("popstate", function () { var v = history.state && history.state.v; st.view = v || null; draw(true); if (!v && last !== null) window.scrollTo(0, last); });
  draw(); drawBasket();
})();
