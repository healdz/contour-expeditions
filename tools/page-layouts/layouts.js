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
      if (el._ctl) el.appendChild(el._ctl);
    }
    var idx = m.days.indexOf(day), pts = idx < 0 ? [].concat.apply([], m.lines) : m.lines[idx];
    el.classList.toggle("has-day", idx >= 0);
    all(".line", el).forEach(function (l) { l.classList.toggle("on", +l.getAttribute("data-day") === day); });
    var xs = pts.map(function (p) { return p[0]; }), ys = pts.map(function (p) { return p[1]; });
    var x0 = Math.min.apply(0, xs), x1 = Math.max.apply(0, xs), y0 = Math.min.apply(0, ys), y1 = Math.max.apply(0, ys);
    var padX = Math.min(110, box.w * .16), padY = Math.min(60, box.h * .1);
    var s = Math.min((box.w - 2 * padX) / (x1 - x0 || 1), (box.h - 2 * padY) / (y1 - y0 || 1));
    s = Math.max(box.h / 1250, Math.min(s, 2.4));
    if (!el._view) el._view = { s: s, x: box.w / 2 - s * (x0 + x1) / 2, y: box.h / 2 - s * (y0 + y1) / 2 }; // set by hand once a guest zooms or drags
    var view = clampView(el, box); s = view.s;
    var tx = view.x, ty = view.y;
    el.querySelector(".lay").style.transform = "translate(" + tx + "px," + ty + "px) scale(" + s + ")";
    el.style.setProperty("--s", s);
    if (zoomable) detail(el, box, view);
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
  // The west side is open sea, so a map narrower than its box may stop short of the left edge
  function clampView(el, box) {
    var v = el._view;
    v.s = Math.max(box.h / 1250, Math.min(v.s, 5));
    v.x = 1000 * v.s >= box.w ? Math.min(0, Math.max(box.w - 1000 * v.s, v.x)) : box.w - 1000 * v.s;
    v.y = Math.min(0, Math.max(box.h - 1250 * v.s, v.y));
    all(".js-zin", el).forEach(function (b) { b.disabled = v.s > 4.99; });
    all(".js-zout", el).forEach(function (b) { b.disabled = v.s < box.h / 1250 + .001; });
    return v;
  }

  /* ---- larger map (D): click to open it, then zoom and drag (owner, 2026-12-29) ---- */
  var zoomable = !!one(".tl-d");
  // Close up, swap in the detailed pieces (paths, small roads, village names) that are in view
  function detail(el, box, v) {
    var on = v.s > 2.45, lay = el.querySelector(".lay"), img = lay.querySelector("img"), i, x, y, k;
    el.classList.toggle("close-up", on);
    if (!on) return;
    for (i = 0; i < 16; i++) {
      x = i % 4; y = i >> 2; k = "p" + x + y;
      if (lay[k] || v.x + v.s * (x + 1) * 250 < 0 || v.x + v.s * x * 250 > box.w || v.y + v.s * (y + 1) * 312.5 < 0 || v.y + v.s * y * 312.5 > box.h) continue;
      var t = lay[k] = new Image();
      t.alt = ""; t.className = "piece"; t.style.left = x * 250 + "px"; t.style.top = y * 312.5 + "px";
      t.src = "map-" + walk + "-" + x + y + ".jpg";
      img.parentNode.insertBefore(t, lay.querySelector("svg"));
    }
  }
  function zoomBy(el, f, px, py) {
    var v = el._view, s0 = v.s, w = el.clientWidth, h = el.clientHeight;
    if (px == null) { px = w / 2; py = h / 2; }
    v.s = Math.max(h / 1250, Math.min(5, v.s * f));
    v.x = px - (px - v.x) * v.s / s0; v.y = py - (py - v.y) * v.s / s0;
    drawMap(el);
  }
  function hands(el, big) {
    var ctl = document.createElement("div"); ctl.className = "tl-zoom";
    ctl.innerHTML = '<button type="button" class="js-zin" aria-label="Zoom in">+</button><button type="button" class="js-zout" aria-label="Zoom out">–</button>' +
      (big ? "" : '<button type="button" class="js-big" aria-label="Open a larger map"><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M12 3h5v5M17 3l-6 6M8 17H3v-5M3 17l6-6"/></svg></button>');
    el._ctl = ctl; el.appendChild(ctl);
    ctl.addEventListener("click", function (e) {
      e.stopPropagation();
      var b = e.target.closest("button"); if (!b) return;
      if (b.classList.contains("js-big")) openBig(el); else zoomBy(el, b.classList.contains("js-zin") ? 1.6 : 1 / 1.6);
    });
    ctl.addEventListener("dblclick", function (e) { e.stopPropagation(); });
    var pts = {}, moved = 0, frame = 0;
    var at = function (e) { var r = el.getBoundingClientRect(); return [e.clientX - r.left - el.clientLeft, e.clientY - r.top - el.clientTop]; };
    var paint = function () { if (!frame) frame = requestAnimationFrame(function () { frame = 0; drawMap(el); }); };
    el.addEventListener("pointerdown", function (e) {
      moved = 0;
      if (e.target.closest(".tl-zoom") || e.button || (!big && e.pointerType !== "mouse")) return; // on the small map a finger scrolls the page
      pts[e.pointerId] = at(e);
      try { el.setPointerCapture(e.pointerId); } catch (x) {}
    });
    el.addEventListener("pointermove", function (e) {
      var old = pts[e.pointerId]; if (!old) return;
      var now = at(e), ids = Object.keys(pts), v = el._view;
      moved += Math.abs(now[0] - old[0]) + Math.abs(now[1] - old[1]);
      if (ids.length > 1) {
        var o = pts[ids[0] === String(e.pointerId) ? ids[1] : ids[0]];
        var d0 = Math.hypot(old[0] - o[0], old[1] - o[1]), d1 = Math.hypot(now[0] - o[0], now[1] - o[1]), s0 = v.s;
        v.s = Math.max(el.clientHeight / 1250, Math.min(5, v.s * d1 / (d0 || 1)));
        var mx = (now[0] + o[0]) / 2, my = (now[1] + o[1]) / 2, ox = (old[0] + o[0]) / 2, oy = (old[1] + o[1]) / 2;
        v.x = mx - (ox - v.x) * v.s / s0; v.y = my - (oy - v.y) * v.s / s0;
      } else { v.x += now[0] - old[0]; v.y += now[1] - old[1]; }
      pts[e.pointerId] = now;
      if (moved > 4) { el.classList.add("live"); paint(); }
    });
    var up = function (e) { delete pts[e.pointerId]; if (!Object.keys(pts).length) el.classList.remove("live"); };
    el.addEventListener("pointerup", up); el.addEventListener("pointercancel", up);
    if (!big) { el.addEventListener("click", function () { if (moved < 5) openBig(el); }); return; }
    el.addEventListener("wheel", function (e) { e.preventDefault(); el.classList.add("live"); var p = at(e); zoomBy(el, Math.exp(-Math.max(-60, Math.min(60, e.deltaY)) * (e.ctrlKey ? .012 : .005)), p[0], p[1]); clearTimeout(el._w); el._w = setTimeout(function () { el.classList.remove("live"); }, 150); }, { passive: false });
    el.addEventListener("dblclick", function (e) { var p = at(e); zoomBy(el, 1.8, p[0], p[1]); });
    el.tabIndex = 0;
    el.addEventListener("keydown", function (e) {
      var k = { ArrowLeft: [80, 0], ArrowRight: [-80, 0], ArrowUp: [0, 80], ArrowDown: [0, -80] }[e.key];
      if (k) { el._view.x += k[0]; el._view.y += k[1]; drawMap(el); } else if (e.key === "+" || e.key === "=") zoomBy(el, 1.6); else if (e.key === "-") zoomBy(el, 1 / 1.6); else return;
      e.preventDefault();
    });
  }
  var bigDlg = null, bigMap = null;
  function openBig() {
    if (!bigDlg) {
      bigDlg = document.createElement("dialog"); bigDlg.className = "tl-mapdlg"; bigDlg.setAttribute("aria-label", "Route map");
      bigDlg.innerHTML = '<div class="tl-map tl-map-big" role="group" aria-label="Route map. Use the arrow keys to move and + or - to zoom."></div><button type="button" class="tl-x" aria-label="Close map">×</button><p class="tl-credit">© OpenStreetMap contributors · Elevation: Copernicus DEM</p>';
      document.body.appendChild(bigDlg);
      bigMap = bigDlg.querySelector(".tl-map");
      hands(bigMap, true); maps.push(bigMap);
      new ResizeObserver(function () { drawMap(bigMap); }).observe(bigMap);
      bigDlg.querySelector(".tl-x").addEventListener("click", function () { bigDlg.close(); });
      bigDlg.addEventListener("click", function (e) { if (e.target === bigDlg) bigDlg.close(); });
    }
    bigMap._view = null;
    bigDlg.showModal(); drawMap(bigMap); bigMap.focus({ preventScroll: true });
  }
  function redraw() { maps.forEach(drawMap); }
  function refit() { maps.forEach(function (m) { m._view = null; }); redraw(); }
  if (zoomable) maps.slice().forEach(function (m) { hands(m, false); });
  maps.forEach(function (m) { new ResizeObserver(function () { m._view = null; drawMap(m); }).observe(m); });

  /* ---- days: one open at a time, and the map follows ---- */
  all("details[data-day]").forEach(function (d) {
    d.addEventListener("toggle", function () {
      var n = +d.getAttribute("data-day");
      if (d.open) {
        all("details[open]", d.parentNode).forEach(function (o) { if (o !== d) o.open = false; });
        day = n; refit();
        // Closing the last day can pull this one up under the map that stays in view on phones (D)
        if (one(".tl-d") && innerWidth <= 760 && d.getBoundingClientRect().top < 335) d.scrollIntoView();
      } else if (day === n) { day = 0; refit(); }
    });
  });
  var whole = one(".tl-whole");
  if (whole) whole.addEventListener("click", function () { all("details[data-day][open]").forEach(function (o) { o.open = false; }); day = 0; refit(); });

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
    panel(); refit();
  }
  // D: changing the walk must not move what the guest is reading
  all("[data-pick]").forEach(function (b) {
    b.addEventListener("click", function () {
      var sec = all("[data-sec]").filter(function (x) { var r = x.getBoundingClientRect(); return r.height && r.top < 200 && r.bottom > 200; })[0];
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
      links.forEach(function (a) { if (section(a.getAttribute("href")).getBoundingClientRect().top < 200) cur = a; });
      links.forEach(function (a) { if (a === cur) a.setAttribute("aria-current", "true"); else a.removeAttribute("aria-current"); });
    };
    addEventListener("scroll", spy, { passive: true }); spy();
    links.forEach(function (a) { a.addEventListener("click", function (e) { e.preventDefault(); section(a.getAttribute("href")).scrollIntoView(); }); });
  }

  /* Links to the live site open in a new tab, so the preview stays put */
  document.addEventListener("click", function (e) { var a = e.target.closest('a[href^="http"]'); if (a) { a.target = "_blank"; a.rel = "noopener"; } }, true);
  panel(); redraw();
})();
