/* Trip page layout previews: walk picker, calendar, tabs, and the map that follows the open day. */
(function () {
  "use strict";
  var W = JSON.parse(document.getElementById("walks").textContent);
  var all = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var one = function (s) { return document.querySelector(s); };
  var LIVE = document.body.getAttribute("data-root");
  var DIR = { "Vila Nova de Milfontes": "left", "Salema": "top", "Lagos": "top", "Praia da Arrifana": "left", "Carrapateira": "left", "Vila do Bispo": "right", "Sagres": "left", "Porto Covo": "left" };
  var walk = "alentejo", day = 0, start = null;
  var today = new Date();
  var first = new Date(2027, 0, 1), last = new Date(2027, 11, 31), month = new Date(2027, 3, 1);

  /* ---- map ---- */
  var maps = all(".tl-map");
  function drawMap(el) {
    var m = W[walk].map, box = { w: el.clientWidth, h: el.clientHeight };
    if (!box.w) return;
    if (el._walk !== walk) {
      el._walk = walk;
      var d = m.lines.map(function (l) { return "M" + l.map(function (p) { return p[0] + " " + p[1]; }).join("L"); });
      el.innerHTML = '<div class="lay"><img alt="" src="map-' + walk + '.jpg"><svg viewBox="0 0 1000 1250" aria-hidden="true">' +
        d.map(function (x) { return '<path class="casing" d="' + x + '"/>'; }).join("") +
        d.map(function (x, i) { return '<path class="line" data-day="' + m.days[i] + '" d="' + x + '"/>'; }).join("") + "</svg></div>";
      m.pts.forEach(function (p) {
        if (p[3] === "pass") return;
        var pin = document.createElement("div");
        pin.className = "pin " + (p[3] === "start" ? "end " : "") + (DIR[p[0]] || "right");
        var s = document.createElement("span"); s.textContent = p[0]; pin.appendChild(s);
        pin._p = p; el.appendChild(pin);
      });
    }
    var idx = m.days.indexOf(day), pts = idx < 0 ? [].concat.apply([], m.lines) : m.lines[idx];
    el.classList.toggle("has-day", idx >= 0);
    all(".line", el).forEach(function (l) { l.classList.toggle("on", +l.getAttribute("data-day") === day); });
    var xs = pts.map(function (p) { return p[0]; }), ys = pts.map(function (p) { return p[1]; });
    var x0 = Math.min.apply(0, xs), x1 = Math.max.apply(0, xs), y0 = Math.min.apply(0, ys), y1 = Math.max.apply(0, ys);
    var padX = Math.min(110, box.w * .16), padY = Math.min(60, box.h * .1);
    var cover = box.h / 1250; // the west side is open sea, so the map may stop short of the left edge
    var s = Math.min((box.w - 2 * padX) / (x1 - x0), (box.h - 2 * padY) / (y1 - y0));
    s = Math.max(cover, Math.min(s, 2.4));
    var tx = Math.max(box.w - 1000 * s, box.w / 2 - s * (x0 + x1) / 2);
    if (1000 * s >= box.w) tx = Math.min(0, tx); else tx = box.w - 1000 * s;
    var ty = Math.min(0, Math.max(box.h - 1250 * s, box.h / 2 - s * (y0 + y1) / 2));
    el.querySelector(".lay").style.transform = "translate(" + tx + "px," + ty + "px) scale(" + s + ")";
    el.style.setProperty("--s", s);
    var ends = idx < 0 ? null : [pts[0], pts[pts.length - 1]], placed = [];
    var pins = all(".pin", el);
    pins.forEach(function (n) {
      n.style.left = tx + s * n._p[1] + "px"; n.style.top = ty + s * n._p[2] + "px"; n.classList.remove("quiet");
      n._rank = ends ? Math.min.apply(0, ends.map(function (q) { return Math.hypot(q[0] - n._p[1], q[1] - n._p[2]); })) : (n._p[3] === "start" ? 0 : 1);
    });
    // Leave out a label that would cover another one or run off the map
    pins.slice().sort(function (a, b) { return a._rank - b._rank; }).forEach(function (n) {
      var w = n.firstChild.offsetWidth, h = n.firstChild.offsetHeight, x = tx + s * n._p[1], y = ty + s * n._p[2];
      var spot = function (c) {
        return c === "left" ? [x - 20 - w, y - 13, x, y + 13] : c === "top" ? [x - w / 2, y - 20 - h, x + w / 2, y] : c === "right" ? [x, y - 13, x + 20 + w, y + 13] : [x - w / 2, y, x + w / 2, y + 20 + h];
      };
      var clear = function (r) { return r[0] > 2 && r[2] < box.w - 2 && r[1] > 0 && r[3] < box.h && !placed.some(function (q) { return r[0] < q[2] && r[2] > q[0] && r[1] < q[3] && r[3] > q[1]; }); };
      var best = [DIR[n._p[0]] || "right", "left", "right", "bottom", "top"].filter(function (c) { return clear(spot(c)); })[0];
      n.classList.remove("left", "right", "top", "bottom"); n.classList.add(best || "right");
      if (best) placed.push(spot(best)); else n.classList.add("quiet");
    });
    var whole = one(".tl-whole"); if (whole) whole.hidden = idx < 0;
  }
  function redraw() { maps.forEach(drawMap); }
  new ResizeObserver(redraw).observe(document.body);
  maps.forEach(function (m) { new ResizeObserver(function () { drawMap(m); }).observe(m); });

  /* ---- days: one open at a time, and the map follows ---- */
  all("details[data-day]").forEach(function (d) {
    d.addEventListener("toggle", function () {
      var n = +d.getAttribute("data-day");
      if (d.open) {
        all("details[open]", d.parentNode).forEach(function (o) { if (o !== d) o.open = false; });
        day = n; redraw();
        // Closing the last day can pull this one up under the map that stays in view on phones (D)
        if (one(".tl-d") && innerWidth <= 760 && d.getBoundingClientRect().top < 335) d.scrollIntoView();
      } else if (day === n) { day = 0; redraw(); }
    });
  });
  var whole = one(".tl-whole");
  if (whole) whole.addEventListener("click", function () { all("details[data-day][open]").forEach(function (o) { o.open = false; }); day = 0; redraw(); });

  /* ---- calendar and panel ---- */
  var iso = function (d) { return d.getFullYear() + "-" + ("0" + (d.getMonth() + 1)).slice(-2) + "-" + ("0" + d.getDate()).slice(-2); };
  var plus = function (d, n) { return new Date(d.getFullYear(), d.getMonth(), d.getDate() + n); };
  var fmt = function (d) { return d.toLocaleDateString("en-US", { month: "short", day: "numeric" }); };
  function calendar() {
    var grid = one(".js-grid"), w = W[walk]; if (!grid) return;
    one(".js-month").textContent = month.toLocaleDateString("en-US", { month: "long", year: "numeric" });
    one(".js-prev").disabled = month <= first; one(".js-next").disabled = month.getMonth() === 11;
    grid.innerHTML = ["M", "T", "W", "T", "F", "S", "S"].map(function (x) { return '<span class="dow">' + x + "</span>"; }).join("");
    var pad = (month.getDay() + 6) % 7, n = new Date(month.getFullYear(), month.getMonth() + 1, 0).getDate(), i;
    for (i = 0; i < pad; i++) grid.appendChild(document.createElement("span"));
    for (i = 1; i <= n; i++) (function (d) {
      var ok = d > today && d <= last, b = document.createElement("button");
      b.type = "button"; b.textContent = d.getDate(); b.disabled = !ok;
      b.className = "day " + (ok ? "available" : "past");
      b.setAttribute("aria-label", d.toLocaleDateString("en-US", { month: "long", day: "numeric", year: "numeric" }));
      if (start && +d === +start) { b.className += " selected"; b.setAttribute("aria-pressed", "true"); }
      else if (start && d > start && d <= plus(start, w.nights)) b.className += " in-trip";
      b.addEventListener("click", function () { start = d; panel(); });
      grid.appendChild(b);
    })(new Date(month.getFullYear(), month.getMonth(), i));
    while (grid.children.length < 49) { var f = document.createElement("span"); f.className = "day"; grid.appendChild(f); }
  }
  function panel() {
    var w = W[walk];
    all(".js-price").forEach(function (x) { x.textContent = w.price; });
    all(".js-name").forEach(function (x) { x.textContent = w.name + " · " + w.days + (start ? " · " + fmt(start) : ""); });
    all(".js-dates").forEach(function (x) { x.textContent = start ? "Reserve" : "Choose Dates"; });
    all(".js-dep").forEach(function (x) { x.textContent = w.deposit + " deposit per person"; });
    all("[data-pick]").forEach(function (x) { x.setAttribute("aria-pressed", String(x.getAttribute("data-pick") === walk)); });
    var g = one(".js-group"); if (!g) return;
    var q = "trip=" + w.value + "&group=" + g.value + (start ? "&start=" + iso(start) : "");
    var each = +w.price.replace(/\D/g, ""), k = +g.value;
    one(".js-sel").textContent = !start ? "Pick your start date for 2027." :
      fmt(start) + " – " + fmt(plus(start, w.nights)) + ", " + start.getFullYear() + (k < 7 ? " · $" + (each * k).toLocaleString("en-US") + " for " + k + (k === 1 ? " person" : " people") : "");
    one(".js-book").href = LIVE + "reserve?" + q + "#booking-form";
    one(".js-ask").href = LIVE + "enquire?" + q + "#enquiry-form";
    calendar();
  }
  if (one(".js-grid")) {
    one(".js-prev").addEventListener("click", function () { month = new Date(2027, month.getMonth() - 1, 1); calendar(); });
    one(".js-next").addEventListener("click", function () { month = new Date(2027, month.getMonth() + 1, 1); calendar(); });
    one(".js-group").addEventListener("change", panel);
  }

  /* ---- walk picker ---- */
  function pick(k) {
    walk = k; day = 0;
    all("details[data-day][open]").forEach(function (o) { o.open = false; });
    all(".variant").forEach(function (v) { v.hidden = v.getAttribute("data-variant") !== k; });
    treks.forEach(function (o) { var on = o.getAttribute("data-variant") === k; o.setAttribute("aria-checked", String(on)); o.classList.toggle("is-selected", on); });
    panel(); redraw();
  }
  // D also has the page's own cards for choosing a walk. Changing the walk must not move what the guest is reading.
  var treks = all(".trek-option");
  treks.forEach(function (o) {
    new MutationObserver(function () { var k = o.getAttribute("data-variant"); if (o.getAttribute("aria-checked") === "true" && k !== walk) pick(k); }).observe(o, { attributes: true, attributeFilter: ["aria-checked"] });
  });
  all("[data-pick]").forEach(function (b) {
    b.addEventListener("click", function () {
      var sec = treks.length && all("[data-sec]").filter(function (x) { var r = x.getBoundingClientRect(); return r.height && r.top < 200 && r.bottom > 200; })[0];
      var name = sec && sec.getAttribute("data-sec"), top = sec && sec.getBoundingClientRect().top;
      pick(b.getAttribute("data-pick"));
      if (!sec) return;
      var now = section("#" + name).getBoundingClientRect();
      scrollBy({ top: now.top - Math.max(top, 210 - now.height), behavior: "instant" });
    });
  });

  /* ---- tabs (B) ---- */
  var tabs = all("[role=tab]");
  function tab(t, focus) {
    tabs.forEach(function (x) {
      var on = x === t; x.setAttribute("aria-selected", String(on)); x.tabIndex = on ? 0 : -1;
      document.getElementById(x.getAttribute("aria-controls")).hidden = !on;
    });
    if (focus) t.focus();
    var list = t.parentNode; list.scrollLeft = t.offsetLeft - (list.clientWidth - t.offsetWidth) / 2;
    var bar = document.querySelector(".tl-cards");
    scrollTo({ top: bar.getBoundingClientRect().bottom + scrollY - 60, behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
    redraw();
  }
  tabs.forEach(function (t, i) {
    t.addEventListener("click", function () { tab(t); });
    t.addEventListener("keydown", function (e) {
      var d = e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0;
      if (d) { e.preventDefault(); tab(tabs[(i + d + tabs.length) % tabs.length], true); }
    });
  });

  /* ---- booking bar: opens the calendar ---- */
  var dlg = one(".tl-dialog"), side = one(".tl-side");
  all(".js-dates").forEach(function (b) {
    b.addEventListener("click", function () {
      if (start) { one(".js-book").click(); return; }
      if (tabs.length) {
        tab(document.getElementById("tab-dates"));
        return;
      }
      if (side) dlg.querySelector(".js-slot").appendChild(one(".tl-panel"));
      dlg.showModal();
    });
  });
  if (dlg) {
    one(".tl-x").addEventListener("click", function () { dlg.close(); });
    dlg.addEventListener("click", function (e) { if (e.target === dlg) dlg.close(); });
    dlg.addEventListener("close", function () { if (side) side.appendChild(one(".tl-panel")); });
  }

  /* ---- section links (A, D) ---- */
  function section(h) { return all('[data-sec="' + h.slice(1) + '"]').filter(function (x) { return x.offsetParent; })[0] || one(h); }
  var links = all(".tl-nav a");
  if (links.length) {
    var spy = function () {
      var cur = links[0];
      links.forEach(function (a) { if (section(a.getAttribute("href")).getBoundingClientRect().top < 190) cur = a; });
      links.forEach(function (a) { if (a === cur) a.setAttribute("aria-current", "true"); else a.removeAttribute("aria-current"); });
    };
    addEventListener("scroll", spy, { passive: true }); spy();
    links.forEach(function (a) { a.addEventListener("click", function (e) { e.preventDefault(); section(a.getAttribute("href")).scrollIntoView(); }); });
  }

  /* Links to the live site open in a new tab, so the preview stays put */
  document.addEventListener("click", function (e) { var a = e.target.closest('a[href^="http"]'); if (a) { a.target = "_blank"; a.rel = "noopener"; } }, true);
  panel(); redraw();
})();
