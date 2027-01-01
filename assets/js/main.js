/* Contour Expeditions — site behaviour
   - mobile nav toggle and dropdown menus
   - route maps (Leaflet + OpenTopoMap) on trip pages
   - placeholder booking links fall back to the contact form
   - forms submit to Web3Forms (web3forms.com)
*/
(function () {
  "use strict";

  /* ---------- Navigation ---------- */
  var toggle = document.querySelector(".nav-toggle");
  var nav = document.getElementById("primary-nav");

  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      var open = toggle.getAttribute("aria-expanded") === "true";
      toggle.setAttribute("aria-expanded", String(!open));
      nav.classList.toggle("open", !open);
      document.body.classList.toggle("nav-open", !open);
    });
  }

  var dropdownToggles = document.querySelectorAll(".dropdown-toggle");

  function closeDropdowns(except) {
    dropdownToggles.forEach(function (btn) {
      if (btn === except) return;
      btn.setAttribute("aria-expanded", "false");
      document.getElementById(btn.getAttribute("aria-controls")).classList.remove("open");
    });
  }

  dropdownToggles.forEach(function (btn) {
    var menu = document.getElementById(btn.getAttribute("aria-controls"));
    btn.addEventListener("click", function (e) {
      e.stopPropagation();
      // With a mouse the list is already open from hovering, so a click on the arrow opens the page, like a click on the name (owner, 2026-12-29).
      if (e.detail && hoverNav.matches) { btn.previousElementSibling.click(); return; }
      var open = btn.getAttribute("aria-expanded") === "true";
      closeDropdowns(btn);
      btn.setAttribute("aria-expanded", String(!open));
      menu.classList.toggle("open", !open);
    });
  });

  // Desktop: open on hover (owner, 2026-12-17); the name itself is a link to the page (owner, 2026-12-29). Not used in the mobile menu.
  var hoverNav = window.matchMedia("(hover: hover) and (min-width: 1024px)");
  dropdownToggles.forEach(function (btn) {
    var item = btn.closest(".has-dropdown");
    var menu = document.getElementById(btn.getAttribute("aria-controls"));
    var timer;
    item.addEventListener("mouseenter", function () {
      if (!hoverNav.matches) return;
      clearTimeout(timer);
      closeDropdowns(btn);
      btn.setAttribute("aria-expanded", "true");
      menu.classList.add("open");
    });
    item.addEventListener("mouseleave", function () {
      if (!hoverNav.matches) return;
      timer = setTimeout(function () {
        btn.setAttribute("aria-expanded", "false");
        menu.classList.remove("open");
      }, 200);
    });
  });

  document.addEventListener("click", function (e) {
    if (!e.target.closest(".has-dropdown")) closeDropdowns();
  });

  document.addEventListener("keydown", function (e) {
    if (e.key !== "Escape") return;
    var openBtn = document.querySelector('.dropdown-toggle[aria-expanded="true"]');
    closeDropdowns();
    if (openBtn) openBtn.focus();
  });

  /* ---------- Booking links ----------
     Until a real booking URL is pasted into a "Reserve" / "Waitlist" link,
     send people to the contact form with the trip pre-filled. */
  document.querySelectorAll('a[data-todo="booking-link"]').forEach(function (a) {
    if (a.getAttribute("href") !== "#") return;
    var trip = a.getAttribute("data-trip") || "";
    var base = document.body.getAttribute("data-root") || "";
    a.setAttribute("href", base + "reserve?trip=" + encodeURIComponent(trip) + "#booking-form");
  });

  /* Pre-fill the contact form's trip field from ?trip= */
  var params = new URLSearchParams(window.location.search);
  var tripField = document.getElementById("trip-interest");
  if (tripField && params.get("trip")) {
    var wanted = params.get("trip");
    var match = Array.prototype.find.call(tripField.options, function (o) { return o.value === wanted; }) ||
      // a trip with several versions (?trip=peru-huayhuash) opens on its first version
      Array.prototype.find.call(tripField.options, function (o) { return o.value.indexOf(wanted + "-") === 0; });
    if (match) tripField.value = match.value;
  }
  /* "Help arranging transportation?" links from trip pages: ?help=transport */
  var msgField = document.getElementById("f-msg");
  if (msgField && !msgField.value && params.get("help") === "transport" && document.getElementById("contact-form")) {
    var tripName = tripField && tripField.value ? tripField.options[tripField.selectedIndex].text.replace(/\s*\((un)?guided\)$/i, "") : "my trip";
    msgField.value = "Hi, I'd like help arranging transportation for " + tripName + ". My travel plans: ";
  }

  /* Contact form: once a trip is picked, the group size and dates show below it. Coming from a trip page or the
     booking page they are filled in, with a first line for the message (owner, 2026-12-29). */
  var ctDetails = document.getElementById("ct-details");
  if (ctDetails) {
    var ctWhen = document.getElementById("ct-when"), ctDate = document.getElementById("f-when"), ctSize = document.getElementById("f-group");
    var syncDetails = function () {
      var on = !!tripField.value && tripField.value !== "custom";
      var plain = on && !document.querySelector('.date-fields[data-trip="' + tripField.value + '"]');
      ctDetails.hidden = !on; ctSize.disabled = !on;
      ctWhen.hidden = !plain; ctDate.disabled = !plain;
    };
    tripField.addEventListener("change", syncDetails);
    syncDetails();
    if (tripField.value && params.get("group")) {
      var askN = parseInt(params.get("group"), 10) || 2, askDate = /^\d{4}-\d{2}-\d{2}$/.test(params.get("start") || "") ? params.get("start") : "";
      ctSize.value = askN >= 7 ? "7+" : String(askN); if (!ctSize.value) ctSize.selectedIndex = 0;
      msgField.setAttribute("data-auto", "");
      if (!ctWhen.hidden) {
        ctDate.value = askDate;
        if (!msgField.value) msgField.value = "Hi, I'm interested in " + tripField.options[tripField.selectedIndex].text.replace(/\s*\((un)?guided\)$/i, "") + " for " +
          (askN >= 7 ? "7 or more people" : askN + (askN === 1 ? " person" : " people")) +
          (askDate ? " starting on " + new Date(askDate + "T00:00:00").toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric" }) : "") + ". ";
      }
    }
  }

  /* Optional add-on (reserve form): shown only for the treks that offer it */
  var addons = document.querySelectorAll(".addon-field");
  if (addons.length && tripField) {
    var syncAddon = function () {
      addons.forEach(function (addon) {
        var addonBox = addon.querySelector("input");
        var show = addon.getAttribute("data-addon-for").split(" ").indexOf(tripField.value) !== -1;
        addon.hidden = !show;
        addonBox.disabled = !show;
        if (!show) addonBox.checked = false;
      });
    };
    tripField.addEventListener("change", syncAddon);
    syncAddon();
    if (params.get("addon") === "1") addons.forEach(function (addon) {
      var box = addon.querySelector("input");
      if (!box.disabled) box.checked = true;
    });
  }

  /* ---------- Online payment (Stripe Payment Links) ----------
     Config comes from tools/site-builder/payments.py. In test mode the payment step only
     appears after visiting /reserve?pay=test (remembered for this browser tab). */
  var payConfig = null;
  var payEl = document.getElementById("pay-config");
  if (payEl) {
    try { payConfig = JSON.parse(payEl.textContent); } catch (err) { payConfig = null; }
    if (payConfig && payConfig.mode === "test") {
      if (new URLSearchParams(window.location.search).get("pay") === "test") sessionStorage.setItem("ce-pay-test", "1");
      if (sessionStorage.getItem("ce-pay-test") !== "1") payConfig = null;
      else {
        var banner = document.createElement("p");
        banner.className = "pay-test-banner";
        banner.textContent = "Test mode: payments go to the Stripe sandbox. Use card 4242 4242 4242 4242, any future date, any CVC.";
        var bf = document.getElementById("booking-form");
        if (bf) bf.insertBefore(banner, bf.firstChild);
      }
    }
  }

  // What a discount code takes off, for the amounts shown on the page. Stripe has the last word on the payment page.
  // undefined: not worked out yet, 0: a code we don't know
  var codePercents = {};
  function codePercent(code) {
    if (!code || !payConfig) return 0;
    if (!(code in codePercents)) {
      codePercents[code] = undefined;
      if (!window.crypto || !crypto.subtle) codePercents[code] = 0;
      else crypto.subtle.digest("SHA-256", new TextEncoder().encode(code)).then(function (buf) {
        var hex = Array.prototype.map.call(new Uint8Array(buf), function (b) { return ("0" + b.toString(16)).slice(-2); }).join("");
        codePercents[code] = (payConfig.codes || {})[hex] || 0;
        document.dispatchEvent(new Event("ce-code-ready"));
      });
    }
    return codePercents[code] || 0;
  }

  function payFor(form) {
    if (!payConfig || form.id !== "booking-form-el") return null;
    var tripSel = form.querySelector("#trip-interest");
    var trip = payConfig.trips[tripSel && tripSel.value];
    if (!trip) return null;
    var groupValue = (form.querySelector("#f-group") || {}).value || "";
    if (groupValue.indexOf("+") !== -1) return null; // large groups send a request instead (owner, 2026-12-18)
    var group = parseInt(groupValue, 10);
    var fields = form.querySelector('.date-fields[data-trip="' + tripSel.value + '"]');
    var start = fields && fields.querySelector('[name="start date"]').getAttribute("data-key");
    if (!group || !start) return null;
    var startDate = new Date(start + "T00:00:00");
    var today = new Date(); today.setHours(0, 0, 0, 0);
    var daysAway = Math.round((startDate - today) / 86400000);
    // More than balance_days away, guests choose: deposit now, or the full price today (owner, 2026-12-23)
    var early = daysAway > trip.balance_days;
    var choice = early && !!trip.links.full[String(group)];
    var picked = form.querySelector(".pay-choice input:checked");
    var kind = !early || (choice && picked && picked.getAttribute("data-kind") === "full") ? "full" : "deposit";
    var base = trip.links[kind][String(group)];
    if (!base) return null;
    var money = function (n) { return "$" + n.toLocaleString("en-US", { minimumFractionDigits: n % 1 ? 2 : 0, maximumFractionDigits: 2 }); };
    var who = group + (group === 1 ? " person" : " people");
    var when = startDate.toLocaleDateString("en-GB", { weekday: "long", day: "numeric", month: "long", year: "numeric" });
    var ref = tripSel.value + "_" + start + "_g" + group;
    var email = (form.querySelector('[name="email"]') || {}).value || "";
    // A discount code comes off the whole trip price. With a deposit, all of it comes off the balance, never the deposit (owner, 2026-12-31).
    // Stripe checks the code on the payment page
    var code = ((form.querySelector("#f-code") || {}).value || "").toUpperCase().replace(/[^A-Z0-9-]/g, "");
    var percent = codePercent(code);
    var off = Math.round(trip.price * group * percent) / 100; // whole trip price, everyone in the group
    var balance = trip.balance * group - off, total = trip.price * group - off;
    var url = base + "?client_reference_id=" + encodeURIComponent(ref) + (email ? "&prefilled_email=" + encodeURIComponent(email) : "") +
      (code ? "&prefilled_promo_code=" + encodeURIComponent(code) : "");
    var due = new Date(startDate); due.setDate(due.getDate() - trip.balance_days);
    var options = choice ? {
      deposit: { amount: money(trip.deposit * group), text: "The balance of " + money(balance) + " is charged to the same card or bank account on " +
        due.toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric" }) + "." },
      full: { amount: money(total), text: "The full price of your trip, with no balance to pay later." }
    } : null;
    if (kind === "deposit") {
      return {
        kind: "deposit",
        code: code,
        percent: percent,
        off: off,
        options: options,
        ref: ref,
        url: url,
        amount: money(trip.deposit * group) + " deposit" + (code ? ", discount code " + code + " for the balance" : ""),
        button: "Pay " + money(trip.deposit * group) + " Deposit →",
        summary: trip.name + " for " + who + ", starting " + when + ". Pay a " + money(trip.deposit) + " per person deposit now (" +
          money(trip.deposit * group) + ") to hold your dates. The balance of " + money(balance) +
          " is charged to the same card or bank account on " + due.toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric" }) + ".",
        note: "Secure checkout by Stripe. Your deposit is refunded in full if we can't confirm all of the huts for your dates."
      };
    }
    return {
      kind: "full",
      code: code,
      percent: percent,
      off: off,
      options: options,
      ref: ref,
      url: url,
      amount: money(trip.price * group) + " in full" + (code ? ", before discount code " + code : ""),
      button: code && !percent ? "Continue to Payment →" : "Pay " + money(total) + " →",
      summary: trip.name + " for " + who + ", starting " + when + ". " + (early ? "The full " : "Your trip starts within " + trip.balance_days +
        " days, so the full ") + money(trip.price) + " per person (" + money(trip.price * group) + (off ? ", or " + money(total) + " after your discount" : "") + ") is " + (early ? "paid today, with no balance to pay later." : "due now."),
      note: "Secure checkout by Stripe. Your payment is refunded in full if we can't confirm all of the huts for your dates."
    };
  }

  /* Reserve form: note for groups of 7 or more */
  var groupSel = document.getElementById("f-group");
  var largeNote = document.querySelector(".group-large-note");
  if (groupSel && largeNote) {
    var syncLarge = function () { largeNote.hidden = groupSel.value.indexOf("+") === -1; };
    groupSel.addEventListener("change", syncLarge);
    syncLarge();
  }

  /* ---------- Booking checkout (reserve page, owner 2026-12-20) ----------
     Three steps in one form: 1 Package, 2 Traveller details, 3 Billing.
     A summary card follows along. Payable trips (payments.py) go to Stripe after step 3;
     every other trip (and groups of 7+) sends a booking request to info@. */
  var bookingForm = document.getElementById("booking-form-el");
  var catalogEl = document.getElementById("checkout-trips");
  if (bookingForm && catalogEl) (function () {
    var catalog = JSON.parse(catalogEl.textContent);
    var stepEls = Array.prototype.slice.call(bookingForm.querySelectorAll(".checkout-step"));
    var marks = document.querySelectorAll(".checkout-steps li");
    var stepError = bookingForm.querySelector(".step-error");
    var noCal = bookingForm.querySelector(".nocal-field");
    var noCalInput = noCal && noCal.querySelector("input");
    var others = bookingForm.querySelector(".other-travellers");
    var othersList = bookingForm.querySelector(".other-travellers-list");
    var summary = document.querySelector(".checkout-summary");
    var submitBtn = bookingForm.querySelector(".checkout-submit");
    var current = 1;
    var money = function (n) { return "$" + n.toLocaleString("en-US", { minimumFractionDigits: n % 1 ? 2 : 0, maximumFractionDigits: 2 }); };
    var dfmt = function (d, o) { return d.toLocaleDateString("en-GB", o || { day: "numeric", month: "short", year: "numeric" }); };

    var chosenTrip = function () { return catalog[tripField.value] || null; };
    var groupInfo = function () {
      var v = groupSel.value;
      return { large: v.indexOf("+") !== -1, n: parseInt(v, 10) || 7 };
    };
    var startKey = function () {
      var f = bookingForm.querySelector('.date-fields[data-trip="' + tripField.value + '"]');
      if (f) return f.querySelector('[name="start date"]').getAttribute("data-key") || "";
      return noCal && !noCal.hidden ? noCalInput.value : "";
    };
    var addonOn = function () {
      var box = bookingForm.querySelector(".addon-field:not([hidden]) input");
      return !!(box && box.checked);
    };

    // Trips without a published calendar ask for a preferred start date instead
    var syncNoCal = function () {
      if (!noCal) return;
      var show = !!tripField.value && noCal.getAttribute("data-trips").split(" ").indexOf(tripField.value) !== -1;
      noCal.hidden = !show;
      noCalInput.disabled = !show;
      noCalInput.required = show;
    };

    // Airport pickup and drop-off, for trips that include transfers. "No flights yet" skips the places for now.
    var syncTransfers = function () {
      bookingForm.querySelectorAll(".transfer-field").forEach(function (box) {
        var show = !!tripField.value && box.getAttribute("data-trips").split(" ").indexOf(tripField.value) !== -1;
        var later = box.querySelector(".transfer-later input");
        var places = box.querySelector(".transfer-places");
        box.hidden = !show;
        later.disabled = !show;
        if (!show) later.checked = false;
        places.hidden = !show || later.checked;
        places.querySelectorAll("input, select").forEach(function (x) { x.disabled = places.hidden; });
      });
    };

    // Name fields for everyone else in the group
    var syncOthers = function () {
      var g = groupInfo();
      var want = g.large ? 0 : g.n - 1;
      var have = othersList.children.length;
      for (var i = have; i < want; i++) {
        var row = document.createElement("div");
        row.className = "field";
        var id = "f-traveller-" + (i + 2);
        var lab = document.createElement("label");
        lab.setAttribute("for", id);
        lab.innerHTML = "Traveller " + (i + 2) + ' full name <span class="req">*</span>';
        var inp = document.createElement("input");
        inp.id = id; inp.name = "traveller " + (i + 2); inp.required = true; inp.autocomplete = "off";
        row.appendChild(lab); row.appendChild(inp);
        othersList.appendChild(row);
      }
      for (var j = have; j > want; j--) othersList.removeChild(othersList.lastChild);
      others.hidden = want === 0;
    };

    var row = function (dl, k, v, cls) {
      var dt = document.createElement("dt"), dd = document.createElement("dd");
      dt.textContent = k; dd.textContent = v;
      if (cls) { dt.className = cls; dd.className = cls; }
      dl.appendChild(dt); dl.appendChild(dd);
    };

    // The summary card and the payment plan on step 3
    var syncSummary = function () {
      var t = chosenTrip(), g = groupInfo(), key = startKey();
      var img = summary.querySelector(".summary-img");
      var dl = summary.querySelector(".summary-rows");
      var note = summary.querySelector(".summary-note");
      var plan = bookingForm.querySelector(".pay-plan");
      dl.innerHTML = ""; plan.innerHTML = ""; note.textContent = "";
      var pay = payFor(bookingForm);
      var choiceBox = bookingForm.querySelector(".pay-choice");
      var options = pay && pay.options;
      choiceBox.hidden = !options;
      var codeBox = bookingForm.querySelector(".discount-field");
      codeBox.hidden = !pay; // codes only work on trips paid online
      codeBox.querySelector("input").disabled = !pay;
      choiceBox.querySelectorAll("input").forEach(function (r) {
        r.disabled = !options; // kept out of the booking email when there is nothing to choose
        if (!options) return;
        var o = options[r.getAttribute("data-kind")], label = r.closest("label");
        label.querySelector(".pay-choice-amount").textContent = o.amount;
        label.querySelector(".pay-choice-text").textContent = o.text;
      });
      if (!t) {
        img.hidden = true;
        summary.querySelector(".summary-name").textContent = "Choose a trip";
        summary.querySelector(".summary-version").textContent = "";
        return;
      }
      img.hidden = false;
      img.src = t.img;
      summary.querySelector(".summary-name").textContent = t.name;
      summary.querySelector(".summary-version").textContent = [t.label, t.duration].filter(Boolean).filter(function (x, i, a) { return a.indexOf(x) === i; }).join(" · ");
      var dates = "Not chosen yet";
      if (key) {
        var s = new Date(key + "T00:00:00");
        dates = dfmt(s);
        if (t.nights) { var end = new Date(s); end.setDate(end.getDate() + t.nights); dates = dfmt(s, { day: "numeric", month: "short" }) + " – " + dfmt(end); }
      }
      row(dl, "Dates", dates);
      row(dl, "Travellers", g.large ? "7 or more" : g.n + (g.n === 1 ? " person" : " people"));
      row(dl, "Trip price", money(t.price) + " per person");
      if (t.transfers) row(dl, "Airport transfers", "Included");
      var per = t.price;
      if (t.addon && addonOn()) {
        row(dl, t.addon.name, "+" + money(t.addon.price) + " per person");
        per += t.addon.price;
      }
      var depositEach = t.deposit;
      if (g.large) {
        row(dl, "Total", "We'll confirm", "total");
      } else {
        row(dl, "Total", money(per * g.n), "total");
        // Owner's order (2026-12-31): total, discount, total after discount, then what's due today
        var off = pay ? pay.off : 0;
        if (off) {
          row(dl, "Discount (" + pay.code + ", " + pay.percent + "%)", "−" + money(off));
          row(dl, "Total after discount", money(per * g.n - off), "total");
        }
        row(dl, !pay ? "Deposit to book" : pay.kind === "full" ? "Due today" : "Deposit due today",
          money(pay && pay.kind === "full" ? per * g.n - off : depositEach * g.n), "due");
        if (off) {
          note.textContent = (pay.kind === "deposit" ? "Your discount comes off the balance, not the deposit. " : "") +
            "The payment page checks your code. Make sure it shows " + pay.code + " before you pay.";
        } else if (pay && pay.code) {
          note.textContent = "The amounts above are without a discount. We check your code on the payment page" +
            (pay.kind === "deposit" ? ", and any discount comes off your balance, not your deposit." : ".");
        }
      }
      if (!t.confirmed && !note.textContent) note.textContent = "Sample price. We confirm the final price before you pay.";

      // Step 3: how payment works for this booking
      var h = document.createElement("div");
      h.className = "pay-plan-box";
      var p1 = document.createElement("p"), p2 = document.createElement("p");
      if (pay) {
        p1.innerHTML = "<strong>" + (pay.kind === "deposit" ? "Pay a deposit today" : "Pay in full today") + "</strong>";
        p2.textContent = pay.summary;
        submitBtn.textContent = pay.button;
        bookingForm.querySelector(".pay-note").textContent = pay.note + " You'll enter your card or bank details on the next page.";
      } else {
        p1.innerHTML = "<strong>No payment today</strong>";
        p2.textContent = g.large
          ? "For groups of 7 or more we confirm availability and pricing first, then email you a secure payment link."
          : "We'll check availability for your dates, then email you a secure payment link for the " + money(depositEach) +
            " per person deposit (" + money(depositEach * g.n) + "). The balance is due " + t.balance_days + " days before your trip starts.";
        submitBtn.textContent = "Request to Book →";
        bookingForm.querySelector(".pay-note").textContent = "";
      }
      h.appendChild(p1); h.appendChild(p2);
      if (!options) plan.appendChild(h); // the two choices say it all
    };

    // Every question link on the booking page carries the trip, group and date over to the Contact form
    var syncNotReady = function () {
      var base = document.body.getAttribute("data-root") || "";
      var q = [];
      if (tripField.value) q.push("trip=" + encodeURIComponent(tripField.value));
      if (tripField.value) q.push("group=" + encodeURIComponent(groupSel.value.replace("+", "")));
      var key = startKey();
      if (key) q.push("start=" + key);
      document.querySelectorAll("[data-booking-ask]").forEach(function (a) {
        a.href = base + "contact" + (q.length ? "?" + q.join("&") : "") + "#contact-form";
      });
    };

    document.addEventListener("ce-code-ready", function () { syncSummary(); });
    var sync = function () { syncNoCal(); syncTransfers(); syncOthers(); syncSummary(); syncNotReady(); };
    bookingForm.addEventListener("change", sync);
    bookingForm.addEventListener("input", sync);

    var showError = function (msg) {
      stepError.textContent = msg || "";
      stepError.hidden = !msg;
    };

    // Check one step's fields; returns true when it's complete
    var stepValid = function (n) {
      var el = stepEls[n - 1];
      if (n === 1) {
        showError("");
        if (!tripField.reportValidity()) return false;
        var f = bookingForm.querySelector('.date-fields[data-trip="' + tripField.value + '"]');
        if (f && !startKey()) {
          showError("Please choose a start date for your trip.");
          f.querySelector('[name="start date"]').focus();
          return false;
        }
      }
      var fields = el.querySelectorAll("input, select, textarea");
      for (var i = 0; i < fields.length; i++) {
        var x = fields[i];
        if (x.disabled || x.closest("[hidden]") !== null && x.closest("[hidden]") !== el) continue;
        if (!x.checkValidity()) { x.reportValidity(); return false; }
      }
      return true;
    };

    var show = function (n, push) {
      current = n;
      stepEls.forEach(function (el, i) { el.hidden = i !== n - 1; });
      marks.forEach(function (m) {
        var k = parseInt(m.getAttribute("data-step"), 10);
        if (k === n) m.setAttribute("aria-current", "step"); else m.removeAttribute("aria-current");
        m.classList.toggle("is-done", k < n);
      });
      if (n === 3) {
        var billName = document.getElementById("f-bill-name");
        if (!billName.value) billName.value = document.getElementById("f-name").value;
        var billCountry = document.getElementById("f-bill-country");
        if (!billCountry.value) billCountry.value = document.getElementById("f-country").value;
        // Billing address starts as the home address from step 2
        [["f-bill-line1", "f-home-line1"], ["f-bill-city", "f-home-city"], ["f-bill-region", "f-home-region"], ["f-bill-zip", "f-home-zip"]].forEach(function (pair) {
          var to = document.getElementById(pair[0]), from = document.getElementById(pair[1]);
          if (to && from && !to.value) to.value = from.value;
        });
      }
      syncSummary();
      if (push && window.history && history.pushState) history.pushState({ step: n }, "");
      document.querySelector(".checkout-steps").scrollIntoView({ behavior: "smooth", block: "start" });
      var title = stepEls[n - 1].querySelector(".step-title");
      if (title) title.focus({ preventScroll: true });
    };

    bookingForm.querySelectorAll(".step-next").forEach(function (b) {
      b.addEventListener("click", function () { if (stepValid(current)) show(current + 1, true); });
    });
    bookingForm.querySelectorAll(".step-back").forEach(function (b) {
      b.addEventListener("click", function () { if (history.state && history.state.step) history.back(); else show(current - 1, false); });
    });
    window.addEventListener("popstate", function (e) {
      var want = (e.state && e.state.step) || 1;
      for (var k = 1; k < want; k++) if (!stepValid(k)) { show(k, false); return; }
      show(want, false);
    });
    if (window.history && history.replaceState) history.replaceState({ step: 1 }, "");

    // The form is novalidate: each step is checked here. Pressing Enter before the
    // last step moves on instead of sending the form.
    bookingForm.addEventListener("submit", function (e) {
      if (current < stepEls.length || !stepValid(current)) {
        e.preventDefault();
        e.stopImmediatePropagation();
        if (current < stepEls.length && stepValid(current)) show(current + 1, true);
      }
    });

    // Trips without a calendar: the date and group size picked on the trip page
    if (params.get("trip") && tripField.value.indexOf(params.get("trip")) === 0) {
      syncNoCal();
      var codeField = document.getElementById("f-code"), given = (params.get("code") || "").toUpperCase().replace(/[^A-Z0-9-]/g, "").slice(0, 40);
      if (given) codeField.value = given; // a personal booking link can carry the guest's discount code
      if (params.get("group")) groupSel.value = parseInt(params.get("group"), 10) >= 7 ? "7+" : params.get("group");
      if (!groupSel.value) groupSel.selectedIndex = 0;
      if (noCal && !noCal.hidden && /^\d{4}-\d{2}-\d{2}$/.test(params.get("start") || "")) noCalInput.value = params.get("start");
      groupSel.dispatchEvent(new Event("change", { bubbles: true }));
    }
    sync(); // the calendar fills ?start= later, with a change event
  })();

  /* Booking confirmation page (Stripe redirect): show the message for deposit or full payment */
  var doneKind = new URLSearchParams(window.location.search).get("kind");
  document.querySelectorAll(".pay-done").forEach(function (el) {
    var k = el.getAttribute("data-kind");
    el.hidden = doneKind === "deposit" || doneKind === "full" ? k !== doneKind : k !== "";
  });

  /* ---------- "NEW BOOKING" email ----------
     Stripe sends guests to /booking-confirmed after checkout. info@ then gets a
     short email with the trip, dates and group. The guest's details are in the "Online booking
     started" email with the same #reference; they are never kept in the browser (owner, 2026-12-23). */
  (function () {
    if (!document.querySelector(".pay-done") || !new URLSearchParams(window.location.search).get("session_id")) return;
    var booking = null;
    try {
      booking = JSON.parse(sessionStorage.getItem("ce-booking"));
      sessionStorage.removeItem("ce-booking"); // a page refresh doesn't send it twice
    } catch (err) { return; }
    if (!booking) return;
    var fd = new FormData();
    booking.fields.forEach(function (f) { fd.append(f[0], f[1]); });
    fd.set("subject", "NEW BOOKING (" + booking.amount + "): " + fd.get("trip") + " (#" + booking.ref + ")");
    fd.set("guest details", "In the email \"Online booking started\" with the same reference, #" + booking.ref + ". Name, email and phone are also in Stripe.");
    fd.set("payment status", "Checkout finished: " + booking.amount + ". Cards are charged right away. Bank payments take up to 4 business days to clear, so check Stripe before booking huts.");
    fetch(booking.url, { method: "POST", body: fd, headers: { Accept: "application/json" }, keepalive: true })
      .catch(function (err) { console.error("Booking email failed:", err); });
  })();

  /* ---------- Waitlist form (owner, 2026-12-29) ----------
     The page is about the trip in ?trip=, and follows the trip select. The calendar pop-up works like the booking form's: the trip's next season
     that isn't on sale is green, and picking a start date fills in the end date (owner, 2026-12-29). */
  var waitForm = document.getElementById("waitlist-form-el");
  if (waitForm) (function () {
    var trips = JSON.parse(document.getElementById("waitlist-trips").textContent);
    var one = function (q) { return document.querySelector(q); };
    var iso = function (d) { return d.getFullYear() + "-" + ("0" + (d.getMonth() + 1)).slice(-2) + "-" + ("0" + d.getDate()).slice(-2); };
    var parse = function (k) { return new Date(k + "T00:00:00"); };
    var plus = function (k, n) { var d = parse(k); d.setDate(d.getDate() + n); return iso(d); };
    var fmt = function (k, o) { return parse(k).toLocaleDateString("en-GB", o); };
    var today = iso(new Date());

    // The trip card and the steps stay in view together; the styles need their height
    var follow = one(".wl-follow");
    if (window.ResizeObserver) new ResizeObserver(function () { follow.style.setProperty("--wl-h", follow.offsetHeight + "px"); }).observe(follow);

    /* ---- the two date choices share one calendar pop-up ---- */
    var picks = [1, 2].map(function (n) { return { start: one("#f-date" + n), end: one("#f-end" + n), key: null }; });
    var dialog = one(".wl-dates"), cal = one(".wl-cal"), at = function (q) { return cal.querySelector(q); };
    var active = picks[0], chosen = null, months = [], month = 0;
    var inSeason = function (k) {
      var t = trips[tripField.value];
      return !!t && k > today && t.windows.some(function (w) { return k >= w[0] && k <= w[1]; });
    };
    var setPick = function (p, k) {
      p.key = k;
      p.start.value = k ? fmt(k, fmtDay) : "";
      p.end.value = k ? fmt(plus(k, trips[tripField.value].nights), fmtDay) : "";
    };
    var fmtDay = { weekday: "long", day: "numeric", month: "long", year: "numeric" };
    var render = function () {
      var t = trips[tripField.value], m = months[month], end = chosen && plus(chosen, t.nights), html = "", k, st, cls, title;
      at(".hut-cal-month").textContent = fmt(m + "-01", { month: "long", year: "numeric" });
      at(".hut-cal-prev").disabled = month === 0;
      at(".hut-cal-next").disabled = month === months.length - 1;
      ["M", "T", "W", "T", "F", "S", "S"].forEach(function (d) { html += '<span class="dow">' + d + "</span>"; });
      for (var i = (parse(m + "-01").getDay() + 6) % 7; i > 0; i--) html += "<span></span>";
      for (k = m + "-01"; k.slice(0, 7) === m; k = plus(k, 1)) {
        st = inSeason(k) ? "available" : "closed";
        cls = "day " + st + (k === chosen ? " selected" : chosen && k > chosen && k <= end ? " in-trip" : "");
        title = fmt(k, { weekday: "long", day: "numeric", month: "long" }) + (st === "closed" ? ": Out of season" : "");
        html += st === "closed" ? '<span class="' + cls + '" title="' + title + '">' + parse(k).getDate() + "</span>"
          : '<button type="button" class="' + cls + '" data-date="' + k + '" aria-pressed="' + (k === chosen) + '" title="' + title + '" aria-label="' + title + '">' + parse(k).getDate() + "</button>";
      }
      at(".hut-cal-grid").innerHTML = html;
      var short = { weekday: "short", day: "numeric", month: "short" };
      at(".hut-cal-selection").textContent = chosen
        ? fmt(chosen, short) + " → " + fmt(end, { weekday: "short", day: "numeric", month: "short", year: "numeric" }) + " (" + t.nights + (t.nights === 1 ? " night)" : " nights)")
        : "Choose your " + (active === picks[0] ? "preferred" : "second choice") + " start date.";
      at(".date-apply").disabled = !chosen;
    };
    var openCal = function (p) {
      var t = trips[tripField.value];
      if (!t) { tripField.reportValidity(); return; } // the dates depend on the trip
      active = p; chosen = p.key; months = [];
      t.windows.forEach(function (w) {
        for (var k = w[0].slice(0, 7) + "-01"; k <= w[1]; k = plus(k, 32).slice(0, 7) + "-01") {
          if (months.indexOf(k.slice(0, 7)) < 0 && k.slice(0, 7) >= today.slice(0, 7)) months.push(k.slice(0, 7));
        }
      });
      month = Math.max(0, months.indexOf((chosen || picks[0].key || months[0]).slice(0, 7)));
      one("#wl-dates-title").textContent = p === picks[0] ? "Preferred Dates" : "Second Choice Dates";
      at(".hut-cal-summary").textContent = "Choose a start date and we'll fill in the end date for you.";
      render();
      dialog.showModal();
    };
    picks.forEach(function (p) {
      [p.start, p.end].forEach(function (input) {
        input.addEventListener("click", function () { openCal(p); });
        input.addEventListener("keydown", function (e) {
          if (e.key === "Enter" || e.key === " " || e.key === "ArrowDown") { e.preventDefault(); openCal(p); }
          if ((e.key === "Backspace" || e.key === "Delete") && p.key) { setPick(p, null); sync(); }
        });
      });
    });
    at(".hut-cal-grid").addEventListener("click", function (e) {
      var b = e.target.closest("button[data-date]");
      if (!b) return;
      chosen = b.getAttribute("data-date");
      render();
      at('[data-date="' + chosen + '"]').focus();
    });
    at(".hut-cal-prev").addEventListener("click", function () { month--; render(); });
    at(".hut-cal-next").addEventListener("click", function () { month++; render(); });
    at(".date-apply").addEventListener("click", function () { setPick(active, chosen); sync(); dialog.close(); active.start.focus(); });
    [".date-cancel", ".date-dialog-close"].forEach(function (q) { at(q).addEventListener("click", function () { dialog.close(); }); });
    dialog.addEventListener("click", function (e) { if (e.target === dialog) dialog.close(); });
    // A new trip keeps the dates that fall in its season, with its own end date
    tripField.addEventListener("change", function () { picks.forEach(function (p) { setPick(p, p.key && inSeason(p.key) ? p.key : null); }); });
    // Browsers don't check read-only boxes, so a missing start date opens the calendar instead of sending
    waitForm.addEventListener("submit", function (e) {
      if (!picks[0].key) { e.preventDefault(); e.stopImmediatePropagation(); openCal(picks[0]); }
    });

    var season = function (t) { return t.year + " (" + t.when.charAt(0).toLowerCase() + t.when.slice(1) + ")"; };
    var fixMonth = function (x) { return x.replace(/\b(january|february|march|april|may|june|july|august|september|october|november|december)\b/g, function (m) { return m.charAt(0).toUpperCase() + m.slice(1); }); };
    var sync = function () {
      var t = trips[tripField.value];
      var full = t ? t.name + (t.label ? ", " + t.label.replace(" · ", ", ") : "") : "";
      one(".wl-card").hidden = one(".wl-trip").hidden = one("#f-date-hint").hidden = !t;
      one(".wl-soon").hidden = !(t && t.soon);
      waitForm.elements.season.value = t ? t.year : "";
      if (t) one(".wl-events").textContent = t.events;
      one(".wl-name").textContent = t ? t.name + (t.label ? " (" + t.label.replace(" · ", ", ") + ")" : "") : "our trips";
      if (t) {
        one(".wl-trip").textContent = full;
        one(".wl-soon").textContent = t.soon ? t.soon + "." : "";
        one(".wl-card .summary-img").src = t.img;
        one(".wl-card .summary-name").textContent = t.name;
        one(".wl-card .summary-version").textContent = t.label;
        var dl = one(".wl-card .summary-rows");
        dl.textContent = "";
        [["Season", fixMonth(season(t))], ["Price", "We confirm it before you book"], ["To pay now", "Nothing"]].forEach(function (r) {
          var a = document.createElement("dt"), b = document.createElement("dd");
          a.textContent = r[0]; b.textContent = r[1]; dl.appendChild(a); dl.appendChild(b);
        });
        one(".wl-sooner").hidden = !t.open;
        one(".wl-sooner a").textContent = "See available dates for the " + t.open + " season →";
        one(".wl-sooner a").setAttribute("href", "reserve?trip=" + tripField.value);
        one("#f-date-hint").textContent = "This waitlist is for " + t.year + ". Please note that the season for this trip is typically " + fixMonth(t.when.charAt(0).toLowerCase() + t.when.slice(1)) + ".";
      }
      // The thank-you message repeats what they asked for
      var d = picks[0].key && parse(picks[0].key).toLocaleDateString("en-US", { month: "long", day: "numeric", year: "numeric" });
      waitForm.setAttribute("data-done-text", (t && d ? "Thank you. You asked for " + full + ", starting " + d + ", for " + groupSel.options[groupSel.selectedIndex].text + ". " : "Thank you. ") +
        "We'll be in touch to confirm your place on the waitlist, and the date when you'll be able to place a deposit on your reservation.");
    };
    waitForm.addEventListener("change", sync);
    waitForm.addEventListener("input", sync);
    sync();
  })();

  /* ---------- Forms ----------
     All three forms (contact, reserve, customize) are emailed to info@ by Web3Forms
     (web3forms.com), sent in the background. */
  document.querySelectorAll("form[data-webform]").forEach(function (form) {
    var status = form.querySelector(".form-status");
    var email = form.getAttribute("data-email");
    var failed = "Something went wrong sending your message. Please try again or email us at " + email + ".";

    form.addEventListener("submit", function (e) {
      e.preventDefault();
      if (form.querySelector('[name="botcheck"]').checked) return; // spam bot

      // Readable email: trip names instead of slugs, and ticked checkboxes joined into one line
      var fd = new FormData();
      new FormData(form).forEach(function (value, key) {
        fd.has(key) ? fd.set(key, fd.get(key) + ", " + value) : fd.append(key, value);
      });
      form.querySelectorAll("select").forEach(function (sel) {
        if (sel.value && !sel.disabled) fd.set(sel.name, sel.options[sel.selectedIndex].text);
      });

      // Give every email its own subject (who, which trip, when, plus a short reference).
      // Identical subjects get grouped into one conversation by Gmail and most mail apps.
      var when = new Date().toLocaleString("en-US", { month: "short", day: "numeric", hour: "numeric", minute: "2-digit" });
      var ref = Math.random().toString(36).slice(2, 6).toUpperCase();
      var who = [fd.get("name"), fd.get("trip")].filter(Boolean).join(" – ");
      fd.set("subject", fd.get("subject") + (who ? ": " + who : "") + " (" + when + " · #" + ref + ")");
      if (fd.get("email")) fd.set("replyto", fd.get("email")); // "Reply" in your inbox goes to the visitor
      fd.delete("botcheck");

      // Confirm straight away. The answers stay in the (hidden) form, and if the send
      // fails the confirmation is removed and the form comes back with an error.
      status.hidden = true;
      // Paying also sends the details to info@ (so abandoned checkouts aren't lost), then goes to Stripe
      var pay = payFor(form);
      if (pay) {
        fd.set("subject", fd.get("subject").replace("Booking request", "Online booking started (paying " + pay.amount + ")"));
        fd.set("stripe reference", pay.ref);
        fd.set("payment status", "Not paid yet. The guest was sent to the payment page. A \"NEW BOOKING\" email follows if they finish.");
        // Keep only the trip and references in this tab, so the confirmation page can send the "NEW BOOKING" email
        try {
          var saved = [];
          ["access_key", "from_name", "trip", "stripe reference", "discount code"].forEach(function (key) {
            if (fd.get(key)) saved.push([key, String(fd.get(key))]);
          });
          sessionStorage.setItem("ce-booking", JSON.stringify({ url: form.action, amount: pay.amount, ref: ref, fields: saved }));
        } catch (err) { /* storage blocked: the first email and Stripe still have the booking */ }
        // Leave once the email is on its way (or after 4 seconds, so a slow send never blocks paying)
        var left = false;
        var go = function () { if (!left) { left = true; window.location.href = pay.url; } };
        fetch(form.action, { method: "POST", body: fd, headers: { Accept: "application/json" }, keepalive: true })
          .catch(function (err) { console.error("Form send failed:", err); })
          .then(go);
        setTimeout(go, 4000);
        return;
      }
      var panel = done();
      fetch(form.action, {
        method: "POST",
        body: fd,
        headers: { Accept: "application/json" },
        keepalive: true // lets the send finish even if the visitor clicks away
      })
        .then(function (res) { return res.json(); })
        .then(function (data) {
          if (!data.success) throw new Error(data.message || "Request failed");
          form.reset();
        })
        .catch(function (err) {
          console.error("Form send failed:", err);
          panel.remove();
          form.hidden = false;
          show(failed);
        });
    });

    function show(msg) {
      status.textContent = msg;
      status.hidden = false;
      status.focus();
    }

    // Replace the form with a confirmation and links to keep browsing
    function done() {
      var base = document.body.getAttribute("data-root") || "";
      var panel = document.createElement("div");
      panel.className = "form-success";
      panel.setAttribute("role", "status");
      panel.tabIndex = -1;
      var h = document.createElement("h2");
      h.textContent = form.getAttribute("data-done-title");
      var p = document.createElement("p");
      p.textContent = form.getAttribute("data-done-text") + " Questions in the meantime? Email us at ";
      var mail = document.createElement("a");
      mail.href = "mailto:" + email;
      mail.textContent = email;
      p.appendChild(mail);
      p.appendChild(document.createTextNode("."));
      var links = document.createElement("div");
      links.className = "form-success-links";
      [["Browse Our Trip Catalog", "trip-catalog", ""], ["Customize Your Own Adventure", "customize", " btn-outline"]].forEach(function (l) {
        if (l[1] === "customize" && /custom/i.test(form.elements.subject.value)) return; // they just sent that form
        var a = document.createElement("a");
        a.className = "btn" + l[2];
        a.href = base + l[1];
        a.textContent = l[0] + " →";
        links.appendChild(a);
      });
      panel.appendChild(h);
      panel.appendChild(p);
      panel.appendChild(links);
      form.hidden = true;
      form.parentNode.insertBefore(panel, form.nextSibling);
      panel.scrollIntoView({ behavior: "smooth", block: "center" });
      panel.focus({ preventScroll: true });
      return panel;
    }
  });

  /* ---------- Photo gallery lightbox ----------
     Gallery tiles, the side photos and the hero's "View Photos" button all open
     one viewer with every photo on the page (gallery first, then any others).
     On the home, About, Guided and Self-Guided pages, a photo opens the same viewer with every photo from the
     photo gallery (assets/data/gallery.json), each with its trip's name, linked, and its place (owner, 2026-12-31). */
  var photoTriggers = Array.prototype.slice.call(document.querySelectorAll(".gallery-item, .photo-open"));
  var zoomPhotos = Array.prototype.slice.call(document.querySelectorAll("img[data-photo]"));
  if (photoTriggers.length || zoomPhotos.length) {
    var photos = [];
    var photoIndex = function (src) {
      for (var j = 0; j < photos.length; j++) if (photos[j].src === src) return j;
      return -1;
    };
    var addPhoto = function (el) {
      var src = el.getAttribute("data-full");
      var thumb = el.querySelector("img");
      var alt = el.getAttribute("data-alt") || (thumb ? thumb.alt : "");
      if (src && photoIndex(src) === -1) photos.push({ src: src, alt: alt, link: el.parentNode.querySelector("figcaption a"), place: el.getAttribute("data-place") });
    };
    document.querySelectorAll(".gallery-item").forEach(addPhoto);
    document.querySelectorAll(".photo-open").forEach(addPhoto);

    var box = document.createElement("dialog");
    box.className = "lightbox";
    box.setAttribute("aria-label", "Photo viewer");
    box.innerHTML =
      '<figure><img alt=""><figcaption hidden></figcaption></figure>' +
      '<button class="lb-prev" type="button" aria-label="Previous photo">&#8249;</button>' +
      '<button class="lb-next" type="button" aria-label="Next photo">&#8250;</button>' +
      '<button class="lb-close" type="button" aria-label="Close">&times;</button>' +
      '<span class="lb-count" aria-live="polite"></span>';
    document.body.appendChild(box);
    var boxImg = box.querySelector("img");
    var boxCount = box.querySelector(".lb-count");
    var boxCaption = box.querySelector("figcaption"); // the trip's name and link, on the photo gallery page
    var current = 0, opener = null;
    var showPhoto = function (i) {
      box.querySelector(".lb-prev").hidden = box.querySelector(".lb-next").hidden = photos.length < 2;
      current = (i + photos.length) % photos.length;
      boxImg.src = photos[current].src;
      boxImg.alt = photos[current].alt;
      boxCaption.hidden = !photos[current].link && !photos[current].caption;
      boxCaption.textContent = photos[current].caption || "";
      if (photos[current].link) boxCaption.appendChild(photos[current].link.cloneNode(true));
      if (photos[current].place) {
        var place = document.createElement("span");
        place.className = "lb-place";
        place.textContent = photos[current].place;
        boxCaption.appendChild(place);
      }
      boxCount.textContent = photos.length > 1 ? (current + 1) + " / " + photos.length : "";
      boxCount.hidden = photos.length < 2;
    };

    photoTriggers.forEach(function (item) {
      item.addEventListener("click", function () {
        opener = item;
        showPhoto(Math.max(0, photoIndex(item.getAttribute("data-full"))));
        box.showModal();
      });
    });

    if (zoomPhotos.length) {
      var rootPath = document.body.getAttribute("data-root") || "";
      var gallery = null; // the list loads when someone first points at or opens a photo
      var loadGallery = function () {
        if (!gallery) gallery = fetch(rootPath + "assets/data/gallery.json").then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); }).then(function (list) {
          return list.map(function (p) {
            var a = document.createElement("a");
            a.className = "text-link";
            a.href = rootPath + p.href;
            a.textContent = p.name;
            return { src: rootPath + p.src, alt: p.alt, link: a, place: p.place };
          });
        }).catch(function () { gallery = null; return []; });
        return gallery;
      };
      zoomPhotos.forEach(function (img) {
        var own = { src: img.getAttribute("data-photo"), alt: img.alt, caption: img.getAttribute("data-caption") || img.alt };
        var open = function () {
          opener = img;
          loadGallery().then(function (list) {
            photos = list;
            var at = photoIndex(own.src);
            if (at === -1) { photos = [own].concat(list); at = 0; } // not a trip photo: it comes first, then the gallery
            showPhoto(at);
            if (!box.open) box.showModal();
          });
        };
        img.setAttribute("role", "button");
        img.setAttribute("tabindex", "0");
        img.setAttribute("aria-label", "View larger: " + img.alt);
        img.addEventListener("pointerenter", loadGallery);
        img.addEventListener("click", open);
        img.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); open(); } });
      });
    }

    // swipe left or right on a touch screen
    var touchX = null, touchY = null;
    box.addEventListener("touchstart", function (e) {
      touchX = e.touches.length === 1 ? e.touches[0].clientX : null;
      touchY = e.touches[0].clientY;
    }, { passive: true });
    box.addEventListener("touchend", function (e) {
      if (touchX === null || photos.length < 2) return;
      var dx = e.changedTouches[0].clientX - touchX, dy = e.changedTouches[0].clientY - touchY;
      touchX = null;
      if (Math.abs(dx) > 45 && Math.abs(dx) > Math.abs(dy) * 1.5) showPhoto(current + (dx < 0 ? 1 : -1));
    }, { passive: true });
    box.querySelector(".lb-prev").addEventListener("click", function () { showPhoto(current - 1); });
    box.querySelector(".lb-next").addEventListener("click", function () { showPhoto(current + 1); });
    box.querySelector(".lb-close").addEventListener("click", function () { box.close(); });
    // clicking anywhere except the photo, its caption or a button closes the viewer
    box.addEventListener("click", function (e) {
      if (!e.target.closest("img, button, a, .lb-count")) box.close();
    });
    box.addEventListener("keydown", function (e) {
      if (e.key === "ArrowLeft") showPhoto(current - 1);
      if (e.key === "ArrowRight") showPhoto(current + 1);
    });
    box.addEventListener("close", function () { if (opener) opener.focus(); });
  }

  /* ---------- Hut availability calendar ----------
     Data file: start date -> per hut on its night: free beds,
     null = not open for booking yet (counts as available), -1 = closed.
     Trip pages: browse dates and see each hut's status.
     Reservation form: a pop-up ("Available Dates") fills the start/end
     date fields and writes a suggested message. */
  var fmtLong = { weekday: "long", day: "numeric", month: "long", year: "numeric" };

  document.querySelectorAll(".hut-cal:not(.wl-cal)").forEach(function (cal) {
    var picker = cal.classList.contains("hut-cal-picker");
    var trip = cal.getAttribute("data-trip");
    var nights = parseInt(cal.getAttribute("data-nights"), 10) || 1;
    var summary = cal.querySelector(".hut-cal-summary");
    var grid = cal.querySelector(".hut-cal-grid");
    var monthLabel = cal.querySelector(".hut-cal-month");
    var detail = cal.querySelector(".hut-cal-detail");
    var sizeSelect = picker ? document.getElementById("f-group") : cal.querySelector("select");
    var base = document.body.getAttribute("data-root") || "";
    var data, months = [], monthIdx = 0, chosen = null;
    var today = new Date(); today.setHours(0, 0, 0, 0);

    function iso(d) {
      return d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0");
    }
    function parse(key) { return new Date(key + "T00:00:00"); }
    function fmt(d, opts) { return d.toLocaleDateString("en-GB", opts); }
    function addDays(d, n) { var x = new Date(d); x.setDate(x.getDate() + n); return x; }
    function groupSize() { return parseInt(sizeSelect.value, 10) || 9; }
    function people(n) { return n + (n === 1 ? " person" : " people"); }
    function endOf(key) { return iso(addDays(parse(key), nights)); }

    function stateOf(key) {
      var counts = data.days[key];
      if (parse(key) < today) return "past";
      if (!counts || counts.indexOf(-1) !== -1) return "closed";
      var size = groupSize();
      return counts.every(function (n) { return n === null || n >= size; }) ? "available" : "full";
    }
    var labels = { available: "Available", full: "Fully booked", closed: "Closed", past: "Past" };
    function applyLabels() { if (data && data.closedLabel) labels.closed = data.closedLabel; }

    function showMonthOf(key) {
      var i = months.findIndex(function (m) { return iso(m).slice(0, 7) === key.slice(0, 7); });
      if (i >= 0) monthIdx = i;
    }

    function render() {
      if (!data) return;
      var m = months[monthIdx];
      monthLabel.textContent = fmt(m, { month: "long", year: "numeric" });
      cal.querySelector(".hut-cal-prev").disabled = monthIdx === 0;
      cal.querySelector(".hut-cal-next").disabled = monthIdx === months.length - 1;
      var html = ["M", "T", "W", "T", "F", "S", "S"].map(function (d) { return '<span class="dow">' + d + "</span>"; }).join("");
      var lead = (m.getDay() + 6) % 7;
      for (var i = 0; i < lead; i++) html += "<span></span>";
      for (var d = new Date(m); d.getMonth() === m.getMonth(); d = addDays(d, 1)) {
        var key = iso(d), st = stateOf(key);
        var inTrip = picker && chosen && key > chosen && key <= endOf(chosen);
        var cls = "day " + st + (key === chosen ? " selected" : "") + (inTrip ? " in-trip" : "");
        var title = fmt(d, { weekday: "long", day: "numeric", month: "long" }) + ": " + labels[st];
        var clickable = st === "available" || (!picker && st === "full");
        html += clickable
          ? '<button type="button" class="' + cls + '" data-date="' + key + '" title="' + title + '" aria-label="' + title + '">' + d.getDate() + "</button>"
          : '<span class="' + cls + '" title="' + title + '">' + d.getDate() + "</span>";
      }
      grid.innerHTML = html;
      var count = Object.keys(data.days).filter(function (k) { return stateOf(k) === "available"; }).length;
      summary.textContent = count
        ? count + " start dates available for " + people(groupSize()) + "."
        : "No start dates are currently available for " + people(groupSize()) + ". Contact us and we'll check alternatives.";
      if (picker) {
        cal.querySelector(".hut-cal-selection").textContent = chosen
          ? fmt(parse(chosen), { weekday: "short", day: "numeric", month: "short" }) + " → " +
            fmt(parse(endOf(chosen)), { weekday: "short", day: "numeric", month: "short", year: "numeric" }) + " (" + nights + " nights)"
          : "Choose an available start date.";
        cal.querySelector(".date-apply").disabled = !chosen;
      }
    }

    function showDetail(key) {
      var start = parse(key), st = stateOf(key), counts = data.days[key];
      var rows = data.huts.map(function (hut, i) {
        var n = counts[i];
        var unit = data.unit || "bed";
        var status = n === null ? (hut.note || "booking opens soon") : n === -1 ? "closed" : n === 0 ? "full" : n + " " + unit + (n === 1 ? "" : "s") + (data.unit ? " left" : " free");
        var row = data.rowLabel ? data.rowLabel : "Night " + (i + 1);
        return "<li><strong>" + row + " · " + fmt(addDays(start, i), { weekday: "short", day: "numeric", month: "short" }) +
          "</strong> " + hut.name + " — " + status + "</li>";
      }).join("");
      var href = base + "reserve?trip=" + encodeURIComponent(trip) + "&start=" + key + "&group=" + groupSize() + "#booking-form";
      detail.innerHTML = "<h4>" + fmt(start, { weekday: "short", day: "numeric", month: "short", year: "numeric" }) + " — " + labels[st] + "</h4><ul>" + rows + "</ul>" +
        (st === "available" ? '<a class="btn btn-small" href="' + href + '">Reserve this start date →</a>' : "");
    }

    grid.addEventListener("click", function (e) {
      var btn = e.target.closest("button[data-date]");
      if (!btn) return;
      chosen = btn.getAttribute("data-date");
      render();
      if (!picker) showDetail(chosen);
    });
    cal.querySelector(".hut-cal-prev").addEventListener("click", function () { monthIdx--; render(); });
    cal.querySelector(".hut-cal-next").addEventListener("click", function () { monthIdx++; render(); });

    /* ----- Reservation form: date fields, pop-up, and suggested message ----- */
    var fields, dialog, startInput, endInput, msg, tripSelect, committed = null, autoText = "";
    if (picker) {
      fields = cal.closest(".date-fields");
      dialog = cal.closest("dialog");
      startInput = fields.querySelector('[name="start date"]');
      endInput = fields.querySelector('[name="end date"]');
      msg = document.getElementById("f-msg");
      tripSelect = document.getElementById("trip-interest");
      var short = fields.getAttribute("data-trip-short");

      var writeMessage = function () {
        if (!msg || !msg.hasAttribute("data-auto") || (msg.value && msg.value !== autoText)) return; // respect the visitor's own words
        autoText = "Hi, I'm interested in " + short + " for " + (sizeSelect.value.indexOf("+") !== -1 ? sizeSelect.value.replace("+", " or more") + " people" : people(groupSize())) +
          (committed ? " starting on " + fmt(parse(committed), fmtLong) : "") + ". ";
        msg.value = autoText;
      };
      var clearMessage = function () {
        if (msg && msg.value === autoText) msg.value = "";
        autoText = "";
      };
      var commit = function (key) {
        committed = key;
        startInput.setAttribute("data-key", key || "");
        setTimeout(function () { startInput.dispatchEvent(new Event("change", { bubbles: true })); }, 0);
        startInput.value = key ? fmt(parse(key), fmtLong) : "";
        endInput.value = key ? fmt(parse(endOf(key)), fmtLong) : "";
        writeMessage();
      };
      var open = function () {
        chosen = committed;
        if (data) { showMonthOf(chosen || Object.keys(data.days).filter(function (k) { return stateOf(k) === "available"; })[0] || ""); render(); }
        dialog.showModal();
      };
      [startInput, endInput].forEach(function (input) {
        input.addEventListener("click", open);
        input.addEventListener("keydown", function (e) {
          if (e.key === "Enter" || e.key === " " || e.key === "ArrowDown") { e.preventDefault(); open(); }
        });
      });
      cal.querySelector(".date-apply").addEventListener("click", function () { commit(chosen); dialog.close(); startInput.focus(); });
      cal.querySelector(".date-cancel").addEventListener("click", function () { dialog.close(); });
      cal.querySelector(".date-dialog-close").addEventListener("click", function () { dialog.close(); });
      dialog.addEventListener("click", function (e) { if (e.target === dialog) dialog.close(); });

      sizeSelect.addEventListener("change", function () {
        if (fields.hidden) return;
        writeMessage();
        render();
      });

      var syncVisibility = function () {
        var show = tripSelect.value === trip;
        fields.hidden = !show;
        startInput.disabled = endInput.disabled = !show;
        if (show) writeMessage(); else clearMessage();
      };
      tripSelect.addEventListener("change", syncVisibility);
      syncVisibility();
    } else {
      var bigNote = cal.querySelector(".group-large-note");
      sizeSelect.addEventListener("change", function () {
        if (bigNote) bigNote.hidden = sizeSelect.value.indexOf("+") === -1;
        if (chosen && stateOf(chosen) !== "available") chosen = null;
        detail.innerHTML = "";
        render();
      });
    }

    fetch(cal.getAttribute("data-src"), { cache: "no-cache" })
      .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
      .then(function (json) {
        data = json;
        applyLabels();
        var keys = Object.keys(data.days).filter(function (k) { return parse(k) >= today; }).sort();
        var seen = {};
        keys.forEach(function (k) {
          var ym = k.slice(0, 7);
          if (!seen[ym]) { seen[ym] = true; months.push(parse(ym + "-01")); }
        });
        showMonthOf(keys.filter(function (k) { return stateOf(k) === "available"; })[0] || keys[0] || "");
        if (picker) {
          var params = new URLSearchParams(window.location.search);
          if (params.get("trip") === trip) {
            if (params.get("group")) {
              sizeSelect.value = params.get("group");
              if (!sizeSelect.value && parseInt(params.get("group"), 10) >= 7) sizeSelect.value = "7+";
              sizeSelect.dispatchEvent(new Event("change", { bubbles: true }));
            }
            var want = params.get("start");
            if (want && data.days[want]) commit(want); else writeMessage();
          }
        }
        render();
      })
      .catch(function () {
        cal.classList.add("hut-cal-error");
        summary.textContent = picker
          ? "Availability couldn't be loaded right now. Tell us your preferred dates in the message below."
          : "Availability couldn't be loaded right now. Contact us for dates.";
      });
  });

  /* ---------- Approximate route maps (Leaflet), for routes that aren't traced yet ---------- */
  var maps = document.querySelectorAll(".route-map[data-route]");
  if (maps.length && window.L) {
    maps.forEach(function (el) {
      var points = JSON.parse(el.getAttribute("data-route"));
      var latlngs = points.map(function (p) { return [p[0], p[1]]; });
      var loop = el.getAttribute("data-loop");
      var loopLatLngs = loop ? JSON.parse(loop) : null;
      var touch = window.matchMedia("(pointer: coarse)").matches; // a finger on the small map scrolls the page

      var map = L.map(el, { scrollWheelZoom: false, dragging: !touch, touchZoom: !touch, zoomSnap: 0.25, zoomControl: !touch });
      L.tileLayer("https://{s}.tile.opentopomap.org/{z}/{x}/{y}.png", {
        maxZoom: 17,
        attribution:
          'Map data: &copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors, ' +
          '<a href="http://viewfinderpanoramas.org">SRTM</a> | Map style: &copy; ' +
          '<a href="https://opentopomap.org">OpenTopoMap</a> (<a href="https://creativecommons.org/licenses/by-sa/3.0/">CC-BY-SA</a>)'
      }).addTo(map);

      // A trek version shows the whole circuit as a faint line behind its own stretch
      if (loopLatLngs) L.polyline(loopLatLngs, { color: "#1f2326", weight: 3, opacity: 0.35 }).addTo(map);
      L.polyline(latlngs, { color: "#c8553d", weight: 4, opacity: 0.9, dashArray: "8 6" }).addTo(map);

      points.forEach(function (p, i) {
        var end = i === 0 || i === points.length - 1;
        L.circleMarker([p[0], p[1]], {
          radius: end ? 7 : 5,
          color: "#1f2326",
          weight: 2,
          fillColor: end ? "#c8553d" : "#ffffff",
          fillOpacity: 1
        })
          .addTo(map)
          .bindTooltip(p[2], { className: "route-label", direction: "top", offset: [0, -6] });
      });

      // data-fit="route": zoom to this version's own stretch, not the whole trail
      var bounds = L.latLngBounds(el.getAttribute("data-fit") === "route" ? latlngs : (loopLatLngs || latlngs));
      // data-focus="[lat, lng, r]": frame a whole mountain (r degrees around it) instead of only the route
      var focus = el.getAttribute("data-focus");
      if (focus) {
        var f = JSON.parse(focus);
        bounds = L.latLngBounds([f[0] - f[2], f[1] - f[2]], [f[0] + f[2], f[1] + f[2]]).extend(bounds);
      }
      map.fitBounds(bounds, { padding: [30, 30] });
      // Maps inside a hidden trek version have no size until it is shown
      el._refit = function () { map.invalidateSize(); map.fitBounds(bounds, { padding: [30, 30] }); };

      // Click to enlarge: the map moves into a dialog, and back when it closes
      var box = el.closest(".route-box"), dlg = null;
      if (!box) return;
      var home = document.createComment("map");
      var enlarge = function () {
        if (dlg && dlg.open) return;
        if (!dlg) {
          dlg = document.createElement("dialog"); dlg.className = "tl-mapdlg"; dlg.setAttribute("aria-label", "Route map");
          dlg.innerHTML = '<button type="button" class="tl-x" aria-label="Close map">×</button>';
          document.body.appendChild(dlg);
          dlg.querySelector(".tl-x").addEventListener("click", function () { dlg.close(); });
          dlg.addEventListener("click", function (e) { if (e.target === dlg) dlg.close(); });
          dlg.addEventListener("close", function () {
            home.parentNode.replaceChild(box, home);
            map.scrollWheelZoom.disable();
            if (touch) { map.dragging.disable(); map.touchZoom.disable(); }
            el._refit();
          });
        }
        box.parentNode.replaceChild(home, box);
        dlg.insertBefore(box, dlg.firstChild);
        dlg.showModal();
        map.scrollWheelZoom.enable(); map.dragging.enable(); map.touchZoom.enable();
        el._refit();
      };
      map.on("click", enlarge);
      box.querySelector(".tl-big").addEventListener("click", enlarge);
    });
  }

  /* ---------- Trip pages (owner, 2026-12-29) ----------
     Trip options, start date calendar, and a map that follows the open day. The booking panel sits beside
     the page on wide screens and opens from the bar at the bottom on small ones. */
  var tripPage = document.querySelector(".tl-panel");
  if (tripPage) (function () {
    var all = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
    var one = function (s) { return document.querySelector(s); };
    var OPT = JSON.parse(document.getElementById("trip-options").textContent);
    var root = document.body.getAttribute("data-root") || "";
    var key = tripPage.getAttribute("data-default"), day = 0, start = null, routes = null;

    /* ---- map: a picture of our own map with the traced route over it (assets/data/maps/<slug>.json) ----
       base = map pixels per unit in the first picture, piece = in the 16 detailed pieces shown close up */
    var mapEls = all(".tl-map");
    function spec(el) {
      var m = routes[el.getAttribute("data-key")];
      if (!m._w) {
        m._w = m.size ? m.size[0] : 1000; m._h = m.size ? m.size[1] : 1250;
        m._sea = !m.size;                    // the Portuguese maps have open sea on the left
        m._max = m.size ? 3 : 5; m._day = m.size ? 1.9 : 2.4; m._close = m.size ? 1.25 : 2.45;
      }
      return m;
    }
    function least(m, box) { return m._sea ? box.h / m._h : Math.max(box.h / m._h, box.w / m._w); }
    function drawMap(el) {
      if (!routes || !el.clientWidth) return;
      var m = spec(el), k = el.getAttribute("data-key"), box = { w: el.clientWidth, h: el.clientHeight };
      if (el._drawn !== k) {
        el._drawn = k;
        var path = function (l) { return "M" + l.map(function (p) { return p[0] + " " + p[1]; }).join("L"); };
        var d = m.lines.map(path);
        all(".lay, .pin", el).forEach(function (x) { x.remove(); });
        el.style.setProperty("--w", m._w + "px"); el.style.setProperty("--h", m._h + "px");
        el.insertAdjacentHTML("afterbegin", '<div class="lay"><img alt="" src="' + el.getAttribute("data-img") + k + '.jpg"><svg viewBox="0 0 ' + m._w + " " + m._h + '" aria-hidden="true">' +
          (m.lifts || []).map(function (l) { return '<path class="lift" d="' + path(l) + '"/>'; }).join("") +
          d.map(function (x) { return '<path class="casing" d="' + x + '"/>'; }).join("") +
          d.map(function (x, i) { return '<path class="line" data-day="' + m.days[i] + '" d="' + x + '"/>'; }).join("") + "</svg></div>");
        m.pts.forEach(function (p) {
          var pin = document.createElement("div");
          pin.className = "pin" + (p[3] === "start" ? " end" : p[3] === "pass" ? " pass" : "");
          var s = document.createElement("span"); s.textContent = p[0]; pin.appendChild(s);
          pin._p = p; el.appendChild(pin);
        });
      }
      var idx = m.days.indexOf(day), pts = idx < 0 ? [].concat.apply([], m.lines) : m.lines[idx];
      el.classList.toggle("has-day", idx >= 0);
      all(".line", el).forEach(function (l) { l.classList.toggle("on", +l.getAttribute("data-day") === day); });
      var xs = pts.map(function (p) { return p[0]; }), ys = pts.map(function (p) { return p[1]; });
      var x0 = Math.min.apply(0, xs), x1 = Math.max.apply(0, xs), y0 = Math.min.apply(0, ys), y1 = Math.max.apply(0, ys);
      if (!el._view) { // set by hand once a guest zooms or drags
        var padX = Math.min(110, box.w * .16), padY = Math.min(60, box.h * .1);
        var fit = Math.min((box.w - 2 * padX) / (x1 - x0 || 1), (box.h - 2 * padY) / (y1 - y0 || 1));
        fit = Math.max(least(m, box), Math.min(fit, m._day));
        el._view = { s: fit, x: box.w / 2 - fit * (x0 + x1) / 2, y: box.h / 2 - fit * (y0 + y1) / 2 };
      }
      var v = clampView(el, m, box), s = v.s, tx = v.x, ty = v.y;
      el.querySelector(".lay").style.transform = "translate(" + tx + "px," + ty + "px) scale(" + s + ")";
      el.style.setProperty("--s", s);
      detail(el, m, k, box, v);
      var ends = idx < 0 ? null : [pts[0], pts[pts.length - 1]], placed = [], pins = all(".pin", el);
      pins.forEach(function (n) {
        n.style.left = tx + s * n._p[1] + "px"; n.style.top = ty + s * n._p[2] + "px"; n.classList.remove("quiet");
        n._rank = ends ? Math.min.apply(0, ends.map(function (q) { return Math.hypot(q[0] - n._p[1], q[1] - n._p[2]); })) : { start: 0, hut: 1, town: 2, pass: 3 }[n._p[3]];
      });
      // Leave out a label that would cover another one or run off the map
      pins.slice().sort(function (a, b) { return a._rank - b._rank; }).forEach(function (n) {
        var w = n.firstChild.offsetWidth, h = n.firstChild.offsetHeight, x = tx + s * n._p[1], y = ty + s * n._p[2];
        var spot = function (c) {
          return c === "left" ? [x - 20 - w, y - 13, x, y + 13] : c === "top" ? [x - w / 2, y - 20 - h, x + w / 2, y] : c === "right" ? [x, y - 13, x + 20 + w, y + 13] : [x - w / 2, y, x + w / 2, y + 20 + h];
        };
        var clear = function (r) { return r[0] > 2 && r[2] < box.w - 2 && r[1] > 0 && r[3] < box.h && !placed.some(function (q) { return r[0] < q[2] && r[2] > q[0] && r[1] < q[3] && r[3] > q[1]; }); };
        var best = [n._p[4], "left", "right", "bottom", "top"].filter(function (c) { return c && clear(spot(c)); })[0];
        n.classList.remove("left", "right", "top", "bottom"); n.classList.add(best || "right");
        if (best) placed.push(spot(best)); else n.classList.add("quiet");
      });
    }
    function clampView(el, m, box) {
      var v = el._view, low = least(m, box);
      v.s = Math.max(low, Math.min(v.s, m._max));
      v.x = m._w * v.s >= box.w ? Math.min(0, Math.max(box.w - m._w * v.s, v.x)) : box.w - m._w * v.s;
      v.y = Math.min(0, Math.max(box.h - m._h * v.s, v.y));
      all(".tl-zin", el).forEach(function (b) { b.disabled = v.s > m._max - .01; });
      all(".tl-zout", el).forEach(function (b) { b.disabled = v.s < low + .001; });
      return v;
    }
    // Close up, swap in the detailed pieces (paths, small roads, village names) that are in view
    function detail(el, m, k, box, v) {
      var on = v.s > m._close, lay = el.querySelector(".lay"), pw = m._w / 4, ph = m._h / 4, i, x, y, id;
      el.classList.toggle("close-up", on);
      if (!on) return;
      for (i = 0; i < 16; i++) {
        x = i % 4; y = i >> 2; id = "p" + x + y;
        if (lay[id] || v.x + v.s * (x + 1) * pw < 0 || v.x + v.s * x * pw > box.w || v.y + v.s * (y + 1) * ph < 0 || v.y + v.s * y * ph > box.h) continue;
        var t = lay[id] = new Image();
        t.alt = ""; t.className = "piece"; t.style.left = x * pw + "px"; t.style.top = y * ph + "px";
        t.src = el.getAttribute("data-img") + k + "-" + x + y + ".jpg";
        lay.insertBefore(t, lay.querySelector("svg"));
      }
    }
    function zoomBy(el, f, px, py) {
      if (!el._view) return;
      var v = el._view, s0 = v.s, w = el.clientWidth, h = el.clientHeight, m = spec(el);
      if (px == null) { px = w / 2; py = h / 2; }
      v.s = Math.max(least(m, { w: w, h: h }), Math.min(m._max, v.s * f));
      v.x = px - (px - v.x) * v.s / s0; v.y = py - (py - v.y) * v.s / s0;
      drawMap(el);
    }
    function hands(el, big) {
      var ctl = document.createElement("div"); ctl.className = "tl-zoom";
      ctl.innerHTML = '<button type="button" class="tl-zin" aria-label="Zoom in">+</button><button type="button" class="tl-zout" aria-label="Zoom out">–</button>' +
        (big ? "" : '<button type="button" class="tl-big" aria-label="Open a larger map"><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M12 3h5v5M17 3l-6 6M8 17H3v-5M3 17l6-6"/></svg></button>');
      el.appendChild(ctl);
      ctl.addEventListener("click", function (e) {
        e.stopPropagation();
        var b = e.target.closest("button"); if (!b) return;
        if (b.classList.contains("tl-big")) openBig(); else zoomBy(el, b.classList.contains("tl-zin") ? 1.6 : 1 / 1.6);
      });
      ctl.addEventListener("dblclick", function (e) { e.stopPropagation(); });
      var pts = {}, moved = 0, frame = 0;
      var at = function (e) { var r = el.getBoundingClientRect(); return [e.clientX - r.left - el.clientLeft, e.clientY - r.top - el.clientTop]; };
      var paint = function () { if (!frame) frame = requestAnimationFrame(function () { frame = 0; drawMap(el); }); };
      el.addEventListener("pointerdown", function (e) {
        moved = 0;
        if (!el._view || e.target.closest(".tl-zoom") || e.button || (!big && e.pointerType !== "mouse")) return; // on the small map a finger scrolls the page
        pts[e.pointerId] = at(e);
        try { el.setPointerCapture(e.pointerId); } catch (x) {}
      });
      el.addEventListener("pointermove", function (e) {
        var old = pts[e.pointerId]; if (!old) return;
        var now = at(e), ids = Object.keys(pts), v = el._view, m = spec(el);
        moved += Math.abs(now[0] - old[0]) + Math.abs(now[1] - old[1]);
        if (ids.length > 1) {
          var o = pts[ids[0] === String(e.pointerId) ? ids[1] : ids[0]];
          var d0 = Math.hypot(old[0] - o[0], old[1] - o[1]), d1 = Math.hypot(now[0] - o[0], now[1] - o[1]), s0 = v.s;
          v.s = Math.max(least(m, { w: el.clientWidth, h: el.clientHeight }), Math.min(m._max, v.s * d1 / (d0 || 1)));
          var mx = (now[0] + o[0]) / 2, my = (now[1] + o[1]) / 2, ox = (old[0] + o[0]) / 2, oy = (old[1] + o[1]) / 2;
          v.x = mx - (ox - v.x) * v.s / s0; v.y = my - (oy - v.y) * v.s / s0;
        } else { v.x += now[0] - old[0]; v.y += now[1] - old[1]; }
        pts[e.pointerId] = now;
        if (moved > 4) { el.classList.add("live"); paint(); }
      });
      var up = function (e) { delete pts[e.pointerId]; if (!Object.keys(pts).length) el.classList.remove("live"); };
      el.addEventListener("pointerup", up); el.addEventListener("pointercancel", up);
      if (!big) { el.addEventListener("click", function () { if (moved < 5) openBig(); }); return; }
      el.addEventListener("wheel", function (e) {
        e.preventDefault(); el.classList.add("live");
        var p = at(e); zoomBy(el, Math.exp(-Math.max(-60, Math.min(60, e.deltaY)) * (e.ctrlKey ? .012 : .005)), p[0], p[1]);
        clearTimeout(el._w); el._w = setTimeout(function () { el.classList.remove("live"); }, 150);
      }, { passive: false });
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
      if (!routes) return;
      if (!bigDlg) {
        bigDlg = document.createElement("dialog"); bigDlg.className = "tl-mapdlg"; bigDlg.setAttribute("aria-label", "Route map");
        bigDlg.innerHTML = '<div class="tl-map tl-map-big" role="group" aria-label="Route map. Use the arrow keys to move and + or - to zoom."></div><button type="button" class="tl-x" aria-label="Close map">×</button><p class="tl-credit">© OpenStreetMap contributors · Elevation: Copernicus DEM</p>';
        document.body.appendChild(bigDlg);
        bigMap = bigDlg.querySelector(".tl-map");
        bigMap.setAttribute("data-img", mapEls[0].getAttribute("data-img"));
        hands(bigMap, true); mapEls.push(bigMap);
        new ResizeObserver(function () { drawMap(bigMap); }).observe(bigMap);
        bigDlg.querySelector(".tl-x").addEventListener("click", function () { bigDlg.close(); });
        bigDlg.addEventListener("click", function (e) { if (e.target === bigDlg) bigDlg.close(); });
      }
      bigMap.setAttribute("data-key", key);
      bigMap._view = null;
      bigDlg.showModal(); drawMap(bigMap); bigMap.focus({ preventScroll: true });
    }
    function refit() { mapEls.forEach(function (m) { m._view = null; drawMap(m); }); }
    if (mapEls.length) {
      fetch(mapEls[0].getAttribute("data-src")).then(function (r) { return r.json(); }).then(function (r) { routes = r; refit(); })
        .catch(function (err) { console.error("Route map failed:", err); });
      mapEls.slice().forEach(function (m) {
        hands(m, false);
        new ResizeObserver(function () { m._view = null; drawMap(m); }).observe(m);
      });
    }

    /* ---- one day open at a time, and the map zooms to it ---- */
    all("details[data-day]").forEach(function (d) {
      d.addEventListener("toggle", function () {
        var n = +d.getAttribute("data-day");
        if (d.open) {
          all("details[open]", d.parentNode).forEach(function (o) { if (o !== d) o.open = false; });
          day = n; refit();
          // Closing the last day can pull this one up under the map that stays in view on phones
          if (window.innerWidth <= 760 && d.getBoundingClientRect().top < 335 && d.closest(".media-split-wide").querySelector(".tl-map")) d.scrollIntoView();
        } else if (day === n) { day = 0; refit(); }
      });
    });

    /* ---- calendar ----
       cal.src: live beds or places (see the hut calendar above). cal.windows: any start date in the season.
       cal.starts: fixed start dates. No cal: waitlist only. */
    var iso = function (d) { return d.getFullYear() + "-" + ("0" + (d.getMonth() + 1)).slice(-2) + "-" + ("0" + d.getDate()).slice(-2); };
    var parse = function (k) { return new Date(k + "T00:00:00"); };
    var plus = function (d, n) { return new Date(d.getFullYear(), d.getMonth(), d.getDate() + n); };
    var fmt = function (d) { return d.toLocaleDateString("en-US", { month: "short", day: "numeric" }); };
    var today = iso(new Date()), months = {}, data = {}, size = one(".tl-size"), check = one(".tl-addon");
    function people(n) { return n + (n === 1 ? " person" : " people"); }
    function stateOf(k) {
      var c = OPT[key].cal, n = +size.value;
      if (k <= today) return "past";
      if (c.windows) return c.windows.some(function (w) { return k >= w[0] && k <= w[1]; }) ? "available" : "closed";
      if (c.starts) return c.starts.indexOf(k) >= 0 ? "available" : "closed";
      var d = data[key], beds = d && d.days[k];
      if (!beds || beds.indexOf(-1) !== -1) return "closed";
      return beds.every(function (b) { return b === null || b >= n; }) ? "available" : "full";
    }
    function dates() { // first and last date the calendar covers, and the month it opens on
      var c = OPT[key].cal, ks;
      if (c.windows) ks = [c.windows[0][0], c.windows[c.windows.length - 1][1]];
      else if (c.starts) ks = c.starts;
      else ks = data[key] ? Object.keys(data[key].days).filter(function (k) { return k > today; }).sort() : [];
      var open = c.open || (c.src ? ks.filter(function (k) { return stateOf(k) === "available"; })[0] : 0) || ks[0];
      return ks.length ? { a: (ks[0] > today ? ks[0] : today).slice(0, 7), b: ks[ks.length - 1].slice(0, 7), open: (open > today ? open : today).slice(0, 7) } : null;
    }
    function calendar() {
      var c = OPT[key].cal, box = one(".tl-cal"), grid = one(".tl-grid"), legend = one(".tl-panel .hut-cal-legend");
      box.hidden = !c; if (!c) return;
      legend.hidden = !c.src;
      if (c.src) legend.lastElementChild.lastChild.textContent = (data[key] && data[key].closedLabel) || "Closed";
      if (c.src && !data[key]) load(key);
      var r = dates();
      if (!r) { one(".tl-month").textContent = ""; grid.innerHTML = ""; one(".tl-prev").disabled = one(".tl-next").disabled = true; return; }
      var m = months[key] = months[key] || r.open, first = parse(m + "-01");
      one(".tl-month").textContent = first.toLocaleDateString("en-US", { month: "long", year: "numeric" });
      one(".tl-prev").disabled = m <= r.a; one(".tl-next").disabled = m >= r.b;
      grid.innerHTML = ["M", "T", "W", "T", "F", "S", "S"].map(function (x) { return '<span class="dow">' + x + "</span>"; }).join("");
      var pad = (first.getDay() + 6) % 7, n = new Date(first.getFullYear(), first.getMonth() + 1, 0).getDate(), i;
      for (i = 0; i < pad; i++) grid.appendChild(document.createElement("span"));
      for (i = 1; i <= n; i++) (function (d) {
        var k = iso(d), st = stateOf(k), b = document.createElement("button");
        b.type = "button"; b.textContent = d.getDate(); b.disabled = st !== "available" && st !== "full";
        b.className = "day " + st;
        b.setAttribute("aria-label", d.toLocaleDateString("en-US", { month: "long", day: "numeric", year: "numeric" }) + (st === "full" ? ", fully booked" : ""));
        if (k === start) { b.className += " selected"; b.setAttribute("aria-pressed", "true"); }
        else if (start && k > start && k <= iso(plus(parse(start), OPT[key].nights))) b.className += " in-trip";
        b.addEventListener("click", function () { start = k; panel(); var again = one(".tl-grid .selected"); if (again) again.focus({ preventScroll: true }); });
        grid.appendChild(b);
      })(new Date(first.getFullYear(), first.getMonth(), i));
      while (grid.children.length < 49) { var f = document.createElement("span"); f.className = "day"; grid.appendChild(f); }
    }
    function load(k) {
      var c = OPT[k].cal;
      if (c.busy || c.failed) return;
      c.busy = true;
      fetch(c.src, { cache: "no-cache" }).then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
        .then(function (j) { data[k] = j; }, function () { c.failed = true; })
        .then(function () { c.busy = false; panel(); });
    }
    function step(n) {
      var d = parse(months[key] + "-01");
      months[key] = iso(new Date(d.getFullYear(), d.getMonth() + n, 1)).slice(0, 7); calendar();
    }

    /* ---- booking panel ---- */
    function message(st) {
      var o = OPT[key], c = o.cal, n = +size.value;
      if (!c) return o.soon || "Dates aren't open yet.";
      if (c.src && !data[key]) return c.failed ? "Availability couldn't be loaded right now. Contact us for dates." : "Loading availability…";
      var big = n > 6 ? " For 7 or more people, send us a booking request and we'll confirm availability." : "";
      if (!start) return (c.windows ? "Choose your preferred start date." : "Choose an available start date.") + big;
      var span = fmt(parse(start)) + " – " + fmt(plus(parse(start), o.nights)) + ", " + plus(parse(start), o.nights).getFullYear();
      if (st === "full") return span + " is fully booked for " + people(n) + ".";
      var each = +o.price.replace(/\D/g, "") + (o.addon && check.checked ? +o.addon.price.replace(/\D/g, "") : 0);
      return span + (n < 7 ? " · $" + (each * n).toLocaleString("en-US") + " for " + people(n) : "") + (n > 6 ? "." + big : "");
    }
    function nights() { // free beds on each night, or places left on a departure
      var box = one(".tl-nights"), d = data[key], beds = start && d && d.days[start];
      box.hidden = !beds; if (!beds) return;
      box.querySelector("summary").textContent = d.unit ? "See places left" : "See each night's beds";
      box.querySelector("ul").innerHTML = d.huts.map(function (h, i) {
        var n = beds[i], unit = d.unit || "bed";
        return "<li><strong>" + (d.rowLabel || "Night " + (i + 1)) + "</strong> · " + h.name + ": " +
          (n === null ? h.note || "booking opens soon" : n === 0 ? "full" : n + " " + unit + (n === 1 ? "" : "s") + (d.unit ? " left" : " free")) + "</li>";
      }).join("");
    }
    function panel() {
      var o = OPT[key], st = start && o.cal ? stateOf(start) : null;
      if (st !== "available" && st !== "full" && !(o.cal && o.cal.busy)) { start = null; st = null; }
      var go = start && st === "available";
      all(".tl-price").forEach(function (x) { x.textContent = o.price; });
      all(".tl-sample").forEach(function (x) { x.hidden = !!o.ok; });
      all(".tl-name").forEach(function (x) { x.textContent = [o.name, o.days].filter(Boolean).join(" · ") + (go ? " · " + fmt(parse(start)) : ""); });
      all(".tl-dates").forEach(function (x) { x.textContent = go ? "Reserve" : o.cal ? "Choose Dates" : "Join Waitlist"; });
      all(".tl-dep").forEach(function (x) { x.textContent = o.deposit + " deposit per person"; });
      all("[data-pick]").forEach(function (x) { x.setAttribute("aria-pressed", String(x.getAttribute("data-pick") === key)); });
      one(".tl-check").hidden = !o.addon;
      if (o.addon) one(".tl-check span").textContent = "Add " + o.addon.days + " acclimatization days before the trip (" + o.addon.price + " per person)";
      one(".tl-group").hidden = !o.cal;
      var note = one(".tl-note"); note.hidden = !(o.cal && o.cal.note); note.textContent = (o.cal && o.cal.note) || "";
      var sel = one(".tl-sel"); sel.textContent = message(st); sel.classList.toggle("full", st === "full");
      nights();
      var q = "trip=" + o.value + "&group=" + size.value + (go ? "&start=" + start : "");
      var book = one(".tl-book");
      book.textContent = o.cal ? "Reserve Your Trip →" : "Join the Waitlist →";
      book.href = o.cal ? root + "reserve?" + q + (o.addon && check.checked ? "&addon=1" : "") + "#booking-form" : root + "waitlist?trip=" + o.value;
      // Every question link on the page opens the same form, with the same details filled in
      document.querySelectorAll("[data-ask]").forEach(function (a) {
        a.href = root + "contact?" + q + (/[?&]help=transport/.test(a.href) ? "&help=transport" : "") + "#contact-form";
      });
      calendar();
    }
    one(".tl-prev").addEventListener("click", function () { step(-1); });
    one(".tl-next").addEventListener("click", function () { step(1); });
    size.addEventListener("change", panel);
    check.addEventListener("change", panel);

    /* ---- trip options: the cards at the top and the buttons in the panel ---- */
    function pick(k) {
      key = k; day = 0;
      all("details[data-day][open]").forEach(function (o) { o.open = false; });
      all(".variant").forEach(function (v) { v.hidden = v.getAttribute("data-variant") !== k; });
      all(".variant:not([hidden]) .route-map").forEach(function (m) { if (m._refit) m._refit(); });
      panel(); refit();
    }
    // Changing the option must not move what the guest is reading
    all("[data-pick]").forEach(function (b) {
      b.addEventListener("click", function () {
        var sec = all("[data-sec]").filter(function (x) { var r = x.getBoundingClientRect(); return r.height && r.top < 200 && r.bottom > 200; })[0];
        var name = sec && sec.getAttribute("data-sec"), top = sec && sec.getBoundingClientRect().top;
        pick(b.getAttribute("data-pick"));
        if (window.history && history.replaceState) history.replaceState(null, "", "#" + key);
        if (!sec) return;
        var now = section("#" + name).getBoundingClientRect();
        window.scrollBy({ top: now.top - Math.max(top, 210 - now.height), behavior: "instant" });
      });
    });
    var fromHash = function () {
      var h = decodeURIComponent(window.location.hash.slice(1)).toLowerCase();
      return h && Object.keys(OPT).filter(function (k) { return k === h || OPT[k].alias.indexOf(h) !== -1; })[0];
    };
    window.addEventListener("hashchange", function () { var k = fromHash(); if (k) pick(k); });

    /* ---- small screens: the bar opens the panel, or goes on to booking once a date is chosen ---- */
    var dlg = one(".tl-dialog"), side = one(".tl-side");
    one(".tl-dates").addEventListener("click", function () {
      if (!OPT[key].cal || (start && stateOf(start) === "available")) { one(".tl-book").click(); return; }
      dlg.appendChild(tripPage);
      dlg.showModal();
    });
    dlg.querySelector(".tl-x").addEventListener("click", function () { dlg.close(); });
    dlg.addEventListener("click", function (e) { if (e.target === dlg) dlg.close(); });
    dlg.addEventListener("close", function () { side.appendChild(tripPage); });

    /* ---- section links ---- */
    function section(h) { return all('[data-sec="' + h.slice(1) + '"]').filter(function (x) { return x.offsetParent; })[0]; }
    var links = all(".tl-nav a"), here = null;
    var spy = function () {
      var cur = links[0];
      links.forEach(function (a) { var s = section(a.getAttribute("href")); if (s && s.getBoundingClientRect().top < 200) cur = a; });
      if (cur === here) return;
      here = cur;
      links.forEach(function (a) { if (a === cur) a.setAttribute("aria-current", "true"); else a.removeAttribute("aria-current"); });
      var row = cur.parentNode; row.scrollLeft = cur.offsetLeft - (row.clientWidth - cur.offsetWidth) / 2;
    };
    window.addEventListener("scroll", spy, { passive: true });
    links.forEach(function (a) { a.addEventListener("click", function (e) { e.preventDefault(); section(a.getAttribute("href")).scrollIntoView(); }); });
    pick(fromHash() || key);
    spy();
  })();

  /* ---------- Browse box (owner, 2026-12-29) ----------
     Guided and Unguided pages: the optional filters go to the catalog after "#", where its own filters read them.
     On small screens the bar at the bottom opens the same box. */
  (function () {
    var box = document.querySelector(".ov-box");
    if (!box) return;
    var fields = ["group", "from", "price"].map(function (n) { return box.querySelector("[name=" + n + "]"); });
    var go = box.querySelector(".btn"), base = go.getAttribute("href"), d = new Date();
    fields[1].min = d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0");
    function update() { go.href = base + fields.map(function (f) { return f.value ? "&" + f.name + "=" + f.value : ""; }).join(""); }
    box.addEventListener("input", update);
    box.addEventListener("change", update);
    window.addEventListener("pageshow", update); // after Back, the browser may have kept the choices
    update();

    var side = document.querySelector(".tl-side"), dlg = document.querySelector(".ov-dialog");
    document.querySelector(".ov-open").addEventListener("click", function () { dlg.appendChild(box); dlg.showModal(); });
    dlg.querySelector(".tl-x").addEventListener("click", function () { dlg.close(); });
    dlg.addEventListener("click", function (e) { if (e.target === dlg) dlg.close(); });
    dlg.addEventListener("close", function () { side.appendChild(box); });
  })();

  /* ---------- Section links on the Guided, Self-Guided and About pages: marks the part being read ---------- */
  (function () {
    if (!document.querySelector(".ov-box, .hero-about")) return;
    var links = [].slice.call(document.querySelectorAll(".tl-nav a")), here = null;
    function spy() {
      var cur = links[0];
      links.forEach(function (a) { if (document.querySelector(a.hash).getBoundingClientRect().top < 200) cur = a; });
      if (window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 2) cur = links[links.length - 1];
      if (cur === here) return;
      here = cur;
      links.forEach(function (a) { if (a === cur) a.setAttribute("aria-current", "true"); else a.removeAttribute("aria-current"); });
      cur.parentNode.scrollLeft = cur.offsetLeft - (cur.parentNode.clientWidth - cur.offsetWidth) / 2;
    }
    window.addEventListener("scroll", spy, { passive: true });
    spy();
  })();

  /* ---------- Home page rotating photos ---------- */
  (function () {
    var box = document.querySelector(".home-photos");
    if (!box) return;
    var slides = [].slice.call(box.querySelectorAll(".hp-slide")), toggle = box.querySelector(".hp-toggle"), now = 0, shown = 0;
    var playing = !window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    var EVERY = 10000;

    // Un-hiding a photo is what makes the browser load it, one ahead of when it's needed
    function ready(n) { slides[n].hidden = false; }
    function label() {
      box.classList.toggle("is-paused", !playing);
      toggle.setAttribute("aria-label", playing ? "Pause photos" : "Play photos");
    }
    // Don't change the photo while someone is searching or about to click the trip's name
    function busy() {
      return document.hidden || document.querySelector(".hero-home .trip-search:focus-within, .hp-trip:hover, .hp-trip:focus-visible");
    }
    function tick() {
      if (!playing || busy()) return;
      shown += 500;
      if (shown < EVERY) return;
      var next = (now + 1) % slides.length, img = slides[next].querySelector("img");
      ready(next);
      if (!img.complete) return;
      shown = 0;
      if (img.naturalWidth) slides[now].classList.remove("is-on");
      else { slides.splice(next, 1); if (next < now) now--; return; } // photo didn't load: leave it out
      now = next;
      slides[now].classList.add("is-on");
      ready((now + 1) % slides.length);
    }
    toggle.addEventListener("click", function () { playing = !playing; if (playing) { shown = EVERY - 500; ready((now + 1) % slides.length); } label(); });
    function start() {
      toggle.hidden = false;
      label();
      if (playing) ready(1);
      setInterval(tick, 500);
    }
    if (document.readyState === "complete") start(); else window.addEventListener("load", start);
  })();

  /* ---------- Trip search: how a search is understood (home page and trip catalog; owner, 2026-12-29) ----------
     Lengths, prices, months, difficulty and group size are read as facts; filler words are dropped; the rest are matched as
     words. When no trip fits everything, the result says which trips come closest and why, and never passes a guess off as a match. */
  var SKIP = new RegExp("^(a|an|and|the|in|on|of|or|to|for|with|trips?|tours?|holidays?|vacations?|trails?|routes?|adventures?|expeditions?|"
    + "i|im|id|ill|ive|we|us|our|my|me|you|your|it|is|are|am|be|do|does|that|this|there|some|any|where|what|which|when|how|who|can|could|should|would|will|"
    + "want|like|love|need|go|going|get|look|looking|find|show|see|try|interested|planning|book|booking|have|offer|please|"
    + "best|top|good|great|nice|amazing|beautiful|popular|famous|near|around|at|by|from|about|during|next|early|late|mid|time|season|year|month|"
    + "travel|travels|travell?ing|world|worldwide|abroad|retreats?|learn|options?|ideas?|2027|under|over|below|above|less|more|than|between|per|person|"
    + "wife|husband|partner|girlfriend|boyfriend|friends?|couples?|solo|female|male|women|men)$");
  function plain(s) { return s.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f'’]/g, "").replace(/self[\s-]*guided/g, "unguided"); }
  // Lower case, no accents, "self-guided" is "unguided".
  function words(s) { return plain(s).split(/[^a-z0-9]+/).filter(Boolean); }
  // Number of letters to change to turn one word into the other.
  function typos(a, b) {
    var row = [], i, j, prev, tmp;
    for (j = 0; j <= b.length; j++) row[j] = j;
    for (i = 1; i <= a.length; i++) {
      prev = row[0]; row[0] = i;
      for (j = 1; j <= b.length; j++) {
        tmp = row[j];
        row[j] = Math.min(row[j] + 1, row[j - 1] + 1, prev + (a[i - 1] === b[j - 1] ? 0 : 1));
        prev = tmp;
      }
    }
    return row[b.length];
  }
  function hit(q, list) {
    return list.some(function (w) {
      if (/^\d/.test(q)) return w === q;
      return w.indexOf(q) === 0 || (w.length > 3 && q.indexOf(w) === 0 && q.length - w.length < 4);
    });
  }
  var MONTHS = ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december"];
  var SEASONS = { spring: [3, 4, 5], summer: [6, 7, 8], autumn: [9, 10, 11], fall: [9, 10, 11], winter: [12, 1, 2] };
  var NUMBERS = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve", "thirteen", "fourteen"];

  // What someone typed, as a list of things a trip must fit. Each has a label (their words), a test, and a weight: places count
  // most and facts least when no trip fits everything. "else" is a place we don't go to, with the owner's closest trips for it.
  function understand(text, places) {
    var units = [], elsewhere = null, months = [], monthWords = [];
    var s = " " + plain(text).replace(/(\d),(\d{3})\b/g, "$1$2") + " ";
    function take(re, fn) {
      s = s.replace(re, function (m) { var u = fn.apply(null, arguments); if (!u) return m; if (u.test) units.push({ label: u.label || m.trim(), test: u.test, near: u.near, weight: 1 }); return " "; });
    }
    function range(key, a, b, label) { return { label: label, test: function (o) { return o[key] >= a && o[key] <= b; } }; }

    places.forEach(function (p) {
      var re = new RegExp("[^a-z0-9](" + p.names.join("|") + ")(?=[^a-z0-9])", "g");
      s = s.replace(re, function () { if (!elsewhere) elsewhere = p; return " "; });
    });

    // Lengths. Nights are days minus one. A week is 6 to 8 days and two weeks 12 to 15.
    s = s.replace(new RegExp("\\b(" + NUMBERS.join("|") + ")(?=[\\s-]*(to|or|days?|nights?|weeks?)\\b)", "g"), function (m) { return NUMBERS.indexOf(m); })
      .replace(/\ba(?= (week|day)\b)/g, "1").replace(/\bcouple (of )?weeks/g, "2 weeks").replace(/\bfortnight\b/g, "2 weeks");
    function days(n, unit) { return /^n/.test(unit) ? +n + 1 : /^w/.test(unit) ? n * 7 : +n; }
    var U = "[\\s-]*(days?|nights?|weeks?)\\b";
    take(new RegExp("\\b(\\d+)\\s*(?:to|or|-|–)\\s*(\\d+)" + U, "g"), function (m, a, b, u) { return range("days", days(a, u) - (/^w/.test(u) ? 1 : 0), days(b, u) + (/^w/.test(u) ? 1 : 0)); });
    take(new RegExp("\\b(?:under|less than|shorter than|below) (\\d+)" + U, "g"), function (m, a, u) { return range("days", 0, days(a, u) - 1); });
    take(new RegExp("\\b(?:up to|at most|maximum|max) (\\d+)" + U, "g"), function (m, a, u) { return range("days", 0, days(a, u)); });
    take(new RegExp("\\b(?:over|more than|longer than) (\\d+)" + U, "g"), function (m, a, u) { return range("days", days(a, u) + 1, 999); });
    take(new RegExp("\\bat least (\\d+)" + U, "g"), function (m, a, u) { return range("days", days(a, u), 999); });
    take(new RegExp("\\b(\\d+)" + U + " or (more|longer|less|fewer|shorter)\\b", "g"), function (m, a, u, w) { return /^[ml]o/.test(w) ? range("days", days(a, u), 999) : range("days", 0, days(a, u)); });
    take(/\blong weekend\b/g, function () { return range("days", 3, 4); });
    take(/\bweekend\b/g, function () { return range("days", 2, 3); });
    take(/\bshort(?=\s)/g, function () { return range("days", 1, 4); });
    take(new RegExp("\\b(\\d+)" + U + "( long)?", "g"), function (m, a, u) {
      var n = days(a, u);
      if (/^w/.test(u) && a < 3) return range("days", a < 2 ? 6 : 12, a < 2 ? 8 : 15);
      return { test: function (o) { return o.days === n; }, near: function (pool) {
        var best = Math.min.apply(null, pool.map(function (o) { return Math.abs(o.days - n); }));
        return best > 2 ? null : { options: pool.filter(function (o) { return Math.abs(o.days - n) === best; }), note: "We don't have a trip of exactly " + n + " days that fits your search. These are the closest in length." };
      } };
    });

    // Prices, per person
    function money(a, d) { return d || +a >= 100; }
    s = s.replace(/\$\s+/g, "$");
    take(/(\$?)(\d+)\s*(?:to|-|–|and)\s*\$?(\d+)( dollars| usd)?/g, function (m, d, a, b) { return money(a, d) && range("price", +a, +b); });
    take(/\b(?:under|below|less than|cheaper than) (\$?)(\d+)( dollars| usd)?/g, function (m, d, a) { return money(a, d) && range("price", 0, a - 1); });
    take(/\b(?:up to|at most|maximum|max) (\$?)(\d+)( dollars| usd)?/g, function (m, d, a) { return money(a, d) && range("price", 0, +a); });
    take(/\b(?:over|above|more than|at least) (\$?)(\d+)( dollars| usd)?/g, function (m, d, a) { return money(a, d) && range("price", +a, 1e9); });
    take(/(\$)(\d+)( or more|\+)/g, function (m, d, a) { return range("price", +a, 1e9); });
    take(/\$(\d+)( or less)?/g, function (m, a) { return range("price", 0, +a); });
    take(/\b(cheap|cheaper|cheapest|budget|affordable|inexpensive)\b/g, function () { return range("price", 0, 999); });

    // Group size, private rooms and difficulty
    take(/\b(?:group of |party of )(\d+)\b|\b(\d+) (?:people|persons|adults|travell?ers|guests|of us)\b/g, function (m, a, b) { var n = +(a || b); return { test: function (o) { return o.max >= n; } }; });
    take(/\bprivate (bed)?rooms?\b/g, function () { return { test: function (o) { return o.priv; } }; });
    take(/\b(easy|easier|easiest|gentle|beginners?)\b/g, function () {
      return { test: function (o) { return o.level < 2; }, near: function (pool) {
        var low = Math.min.apply(null, pool.map(function (o) { return o.level; }));
        return { options: pool.filter(function (o) { return o.level === low; }), note: "We don't have any trips rated easy. These are the easiest that fit your search." };
      } };
    });
    take(/\b(hard|harder|hardest|difficult|tough)\b/g, function () { return { test: function (o) { return o.level >= 4; } }; });
    s = s.replace(/\bsurf(ing)? (camp|school)s?\b/g, "surf");

    // Months and seasons: any of the ones named will do.
    MONTHS.forEach(function (name, i) {
      var short = name.length > 4 && i !== 2 ? "|" + name.slice(0, 3) + (i === 8 ? "t?" : "") : "";
      s = s.replace(new RegExp("\\b(" + name + short + ")\\b( \\d{1,2}(st|nd|rd|th)?\\b)?", "g"), function (m, w) { months.push(i + 1); monthWords.push(name[0].toUpperCase() + name.slice(1)); return " "; });
    });
    Object.keys(SEASONS).forEach(function (name) { s = s.replace(new RegExp("\\b" + name + "\\b", "g"), function () { months = months.concat(SEASONS[name]); monthWords.push(name); return " "; }); });
    if (months.length) units.push({ label: monthWords.join(" or "), weight: 1, test: function (o) { return months.some(function (m) { return o.months.indexOf(m) >= 0; }); } });

    // Labels are written the way they were typed, in the order they were typed.
    var typed = {};
    text.split(/[^\p{L}\d'’]+/u).forEach(function (t) { typed[plain(t)] = typed[plain(t)] || t; });
    s.split(/[^a-z0-9]+/).forEach(function (w) {
      // "best" says nothing, except in the name of the 4-day Via Alpina
      if (w && (!SKIP.test(w) || (w === "best" && /\bbest of (the )?bernese/.test(s)))) { var u = wordUnit(w); u.label = typed[w] || w; units.push(u); }
    });
    var whole = plain(text);
    units.sort(function (a, b) { return whole.indexOf(plain(a.label)) - whole.indexOf(plain(b.label)); });
    return { units: units, elsewhere: elsewhere };
  }
  function wordUnit(w) { return { label: w, word: w, weight: 2, test: function (o) { return hit(w, o.w); } }; }

  // A search over all options. An option is { w (words), days, price, months, level, max, priv, trip (its slug) }; "vocab" holds the words
  // as we write them. The answer: options, plus a kind: "all" (nothing typed), "match", "guess" (a misspelling), "near" or "part"
  // (some of it fits), or "none" (every trip, the closest first; "first" says how many were picked as closest).
  function searchTrips(text, options, vocab, places) {
    var u = understand(text, places), units = u.units;
    if (!units.length && !u.elsewhere) return { kind: "all", options: options, words: [] };
    var typed = units.filter(function (x) { return x.word; }).map(function (x) { return x.word; });
    function fit(list, pool) { return (pool || options).filter(function (o) { return list.every(function (x) { return x.test(o); }); }); }
    function answer(kind, opts, more) { return Object.assign({ kind: kind, options: opts, words: typed }, more); }
    function quoted(list) { var q = list.map(function (x) { return "“" + x.label + "”"; }); return q.length < 2 ? q.join("") : q.slice(0, -1).join(", ") + " and " + q[q.length - 1]; }
    units.forEach(function (x) {
      if (!x.word) return;
      x.known = options.some(x.test);
      vocab.forEach(function (v) { if (/^[A-Z]/.test(v.text) && x.known && hit(x.word, [v.word])) x.weight = 4; }); // a place name
    });

    if (!u.elsewhere) {
      var found = fit(units);
      if (found.length) return answer("match", found);
      // A misspelling is only ever a question: "Did you mean …?"
      var guess = plain(text), fixed = 0;
      var better = units.map(function (x) {
        if (!x.word || x.known || x.word.length < 5 || /\d/.test(x.word)) return x;
        var best = null, limit = x.word.length > 7 ? 2 : 1;
        vocab.forEach(function (v) { var d = v.word.length > 3 ? typos(x.word, v.word) : 9; if (d <= limit && (!best || d < best.d)) best = { d: d, v: v }; });
        if (!best) return x;
        fixed++; guess = guess.replace(new RegExp("\\b" + x.word + "\\b"), best.v.text);
        return wordUnit(best.v.word);
      });
      if (fixed) {
        found = fit(better);
        if (found.length) return answer("guess", found, { guess: guess.trim() });
      }
      // A length or "easy" that nothing has: the closest among the trips that fit the rest.
      for (var i = 0; i < units.length; i++) {
        var pool = units[i].near && fit(units.filter(function (x) { return x !== units[i]; })), near = pool && pool.length && units[i].near(pool);
        if (near) return answer("near", near.options, { note: near.note });
      }
    }
    var scores = new Map(), top = 0;
    options.forEach(function (o) { var n = units.reduce(function (sum, x) { return sum + (x.test(o) ? x.weight : 0); }, 0); scores.set(o, n); if (n > top) top = n; });
    if (top && !u.elsewhere) {
      var some = options.filter(function (o) { return scores.get(o) === top; });
      var dead = units.filter(function (x) { return !options.some(x.test); });
      return answer("part", some, { note: dead.length ? "Nothing we have matches " + quoted(dead) + ". These fit the rest of your search." : "None of our trips fit " + (units.length === 2 ? "both " : "all of ") + quoted(units) + ". These come closest." });
    }
    var first = u.elsewhere ? u.elsewhere.trips : [];
    var order = options.slice().sort(function (a, b) {
      function rank(o) { var n = first.indexOf(o.trip); return n < 0 ? 99 : n; }
      return rank(a) - rank(b) || scores.get(b) - scores.get(a) || options.indexOf(a) - options.indexOf(b);
    });
    return answer("none", order, { first: first, note: first.length ? "The trips closest to your search come first." : "" });
  }
  /* Help searches (owner, 2026-12-29): words that belong to a page, not a trip. Only these words: Search opens the page. With a
     trip or place as well ("Peru refund"): the trips, with a link to the page above them. "near" also finds half-typed and
     misspelled words, but those only ever show the page as a suggestion. */
  var HELP = [
    { page: "cancellation-policy", title: "Cancellation Policy", text: "What you get back if you cancel, and how to change your dates", near: "refund cancel cancellation reschedule postpone",
      say: "refund(s|able)?|cancel(l?ing|l?ed|l?ations?)?|chang(e|ing) (of )?((my|our|the) )?(dates?|bookings?)|date changes?|reschedul(e|ing)|postpon(e|ing)" },
    { page: "terms#travel-insurance", title: "Travel Insurance", text: "The cover you need for your trip, in our Booking Terms", near: "insurance", say: "(travel )?insurance|insured" },
    { page: "terms#deposits-and-balances", title: "Deposits and Payments", text: "When you pay and how, in our Booking Terms", near: "deposit payment installments", say: "deposits?|payments?( plans?)?|pay(ing)?|credit cards?|instal?lments?|billing" },
    { page: "terms", title: "Booking Terms", text: "What you agree to when you book, including the liability waiver", near: "waiver liability", say: "waivers?|liability|terms( and conditions)?|booking terms" },
    { page: "contact", title: "Get in Touch", text: "Email, phone and WhatsApp", near: "contact email whatsapp telephone", say: "contact( us)?|(tele)?phones?( number)?|call( us)?|e-?mails?|whatsapp|customer service" },
    { page: "self-guided-trips#app", title: "The Contour App", text: "Your route, map and packing list on your phone", near: "", say: "(contour |mobile |phone )?apps?|gps|iphone|android" },
    { page: "customize", title: "Customize Your Adventure", text: "Build a trip from scratch, or customize one of ours", near: "customize customized bespoke", say: "custom(i[sz]e|i[sz]ed|i[sz]ing)?|bespoke|tailor[ -]?made|private(?! (bath|bed)?rooms?)|(my|our|your) own (trip|tour|adventure|expedition)" },
    { page: "photo-gallery", title: "Photo Gallery", text: "Photos from all our trips", near: "photos pictures gallery", say: "photo(s|graphs?)?|pictures?|gallery|images?" },
    { page: "merchandise", title: "Contour Merchandise", text: "Hoodies, T-shirts, hats, bottles and stickers", near: "merchandise", say: "merch(andise)?|shop|store|stickers?|clothing|t-?shirts?" },
    { page: "about", title: "About Contour Expeditions", text: "Who we are", near: "", say: "about (us|you|contour)|contour expeditions" }
  ];
  function helpFor(text) {
    var s = " " + text.trim() + " ", pages = [], whole = /^\s*(about|contour)\s*$/i.test(text);
    HELP.forEach(function (h) {
      s = s.replace(new RegExp("(^|[^a-z0-9])(" + h.say + ")(?=[^a-z0-9])", "gi"), function (m, before) { if (pages.indexOf(h) < 0) pages.push(h); return before + " "; });
    });
    if (whole) return { pages: [HELP[HELP.length - 1]], rest: "", only: true };
    if (!pages.length) return { pages: pages, rest: text, only: false };
    pages.sort(function (a, b) { return at(a) - at(b); }); // in the order they typed them
    function at(h) { return text.search(new RegExp("\\b(" + h.say + ")\\b", "i")); }
    var rest = s.split(/\s+/).filter(function (t) { return t && !/^(polic(y|ies)|info(rmation)?|details?|numbers?|address|questions?|company|page|rules)\W*$/i.test(t); }).join(" ");
    return { pages: pages, rest: rest, only: words(rest).every(function (w) { return SKIP.test(w); }) };
  }
  function helpNear(text) {
    return HELP.filter(function (h) {
      return words(text).some(function (w) { return !SKIP.test(w) && h.near.split(" ").some(function (n) { return (w.length > 3 && n.indexOf(w) === 0) || (w.length > 5 && typos(w, n) < 2); }); });
    });
  }
  function helpLink(h, base) { return new URL(h.page, new URL(base, window.location.href)).href; }

  // The search details that build.py writes into the page (search_data), and the words of all trips as we spell them.
  function searchPlaces() { return JSON.parse(document.getElementById("search-places").textContent); }
  function vocabulary(texts) {
    var seen = {}, out = [];
    texts.join(" ").split(/[^\p{L}\d'’]+/u).forEach(function (t) { var w = words(t)[0]; if (!w || SKIP.test(w)) return; if (!seen[w]) out.push(seen[w] = { word: w, text: t }); else if (/^[A-Z]/.test(seen[w].text) && /^[a-z]/.test(t)) seen[w].text = t; });
    return out;
  }
  function customizeLink(href, text) { return href + "#destination=" + encodeURIComponent(text.trim().slice(0, 80)); }

  /* The magnifying glass in the top bar (owner, 2026-12-29): opens a search box under the bar on every page, the home page and the
     catalog too. Without JavaScript it is a link to the catalog. */
  (function () {
    var icons = [].slice.call(document.querySelectorAll(".nav-search")), icon = icons[0], catalog = document.getElementById("cat-q"), bar;
    if (!icon) return;
    icons.forEach(function (i) { i.setAttribute("role", "button"); i.setAttribute("aria-expanded", "false"); i.addEventListener("click", press); i.addEventListener("keydown", function (e) { if (e.key === " ") press(e); }); }); // one is in the menu, one beside the menu button; only one shows
    function show(open) {
      if (open && !bar) {
        bar = document.createElement("form");
        bar.className = "nav-searchbar"; bar.setAttribute("role", "search"); bar.id = "nav-searchbar";
        var box = document.createElement("div"), input = document.createElement("input"), go = document.createElement("button");
        box.className = "container";
        input.type = "search"; input.placeholder = "Trail, Country, or Trip Type"; input.setAttribute("aria-label", "Search our trips"); input.autocomplete = "off"; input.spellcheck = false;
        input.setAttribute("enterkeyhint", "search");
        go.type = "submit"; go.className = "btn btn-small"; go.textContent = "Search";
        box.append(input, go); bar.append(box);
        bar.addEventListener("submit", function (e) {
          e.preventDefault();
          var text = input.value.trim(), help = helpFor(text), hash = text ? "#q=" + encodeURIComponent(text) : ""; // after "#", so it never reaches a server
          if (help.only) { show(false); window.location.href = helpLink(help.pages[0], icon.href); return; }
          if (!catalog) { window.location.href = icon.href + hash; return; }
          // Already in the catalog: a new search there, without the old filters, as from any other page.
          show(false);
          history.replaceState(null, "", window.location.pathname + window.location.search + hash);
          window.dispatchEvent(new Event("hashchange"));
          catalog.form.scrollIntoView();
          catalog.form.requestSubmit(); // moves to the message about the search
        });
        icon.closest(".site-header").append(bar);
        icons.forEach(function (i) { i.setAttribute("aria-controls", "nav-searchbar"); });
      }
      if (bar) bar.hidden = !open;
      icons.forEach(function (i) { i.setAttribute("aria-expanded", String(open)); });
      if (open) bar.querySelector("input").focus();
    }
    function press(e) {
      e.preventDefault();
      if (toggle && toggle.getAttribute("aria-expanded") === "true") toggle.click(); // close the phone menu
      show(!bar || bar.hidden);
    }
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && bar && !bar.hidden) { show(false); icons.forEach(function (i) { i.focus(); }); } });
    document.addEventListener("pointerdown", function (e) { if (bar && !bar.hidden && !bar.contains(e.target) && !icons.some(function (i) { return i.contains(e.target); })) show(false); });
    if (toggle) toggle.addEventListener("click", function () { if (bar) show(false); });
  })();

  /* Customize form: change one of our trips, or build a new one. Shows the trip list or the destination box to match.
     From a trip page (?trip=) that trip is picked; from a search (#destination=) the place is filled in. */
  (function () {
    var box = document.getElementById("c-dest"), trip = document.getElementById("c-trip");
    if (!box || !trip) return;
    var kinds = Array.prototype.slice.call(document.querySelectorAll(".cz-kind input"));
    var sync = function () {
      kinds.forEach(function (k) {
        var part = document.getElementById(k.getAttribute("data-show")), field = part.querySelector("select, input");
        part.hidden = field.disabled = !k.checked; // a hidden answer is not sent
        field.required = k.checked;
      });
      var act = document.getElementById("cz-act"); // activities are only for a new trip (owner)
      act.hidden = act.disabled = !kinds[1].checked;
    };
    var pick = function (i) { kinds[i].checked = true; };
    var want = new URLSearchParams(window.location.hash.slice(1)).get("destination");
    var from = new URLSearchParams(window.location.search).get("trip");
    if (from) {
      var match = Array.prototype.filter.call(trip.options, function (o) { return o.value === from || o.value.indexOf(from + "-") === 0; })[0];
      if (match) { trip.value = match.value; pick(0); }
    } else if (want) { if (!box.value) box.value = want.slice(0, 80); pick(1); }
    kinds.forEach(function (k) { k.addEventListener("change", sync); });
    window.addEventListener("pageshow", sync); // Back brings earlier answers back
    sync();
    // The steps beside the form stay in view together; the styles need their height
    var follow = document.querySelector(".wl-follow");
    if (follow && window.ResizeObserver) new ResizeObserver(function () { follow.style.setProperty("--wl-h", follow.offsetHeight + "px"); }).observe(follow);
  })();
  /* Trip pages: every link to the Customize page (menu, footer, FAQ) takes the picked trip along. */
  if (document.querySelector("[data-customize]")) document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("a[href]"), now = document.querySelector(".cta-band .variant:not([hidden]) [data-customize]") || document.querySelector("[data-customize]");
    if (a && !a.hasAttribute("data-customize") && /\/customize(\.html)?$/.test(a.pathname) && !a.search && !a.hash) a.search = now.search;
  }, true);

  /* Pages with a trip list (Contact, Customize, Waitlist): links to another form take the picked trip along. */
  var listed = tripField || document.getElementById("c-trip");
  if (listed) document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("a[href]");
    if (a && listed.value && listed.value !== "custom" && !listed.disabled && a.host === location.host && /\/(customize|reserve|contact)(\.html)?$/.test(a.pathname) && a.pathname !== location.pathname && !a.search) a.search = "?trip=" + encodeURIComponent(listed.value);
  }, true);

  /* Trip pages and the booking page: the Contact links in the menu and footer carry the same details as the question links. */
  if (document.querySelector("[data-ask], [data-booking-ask]")) document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("a[href]"), ask = document.querySelector("[data-ask], [data-booking-ask]");
    if (a && a.host === location.host && /\/contact(\.html)?$/.test(a.pathname) && !/trip=/.test(a.search)) a.search = ask.search.replace("&help=transport", "");
  }, true);

  /* ---------- Home trip search ---------- */
  (function () {
    var form = document.querySelector(".trip-search");
    if (!form) return;
    var input = form.querySelector("input"), box = form.querySelector(".ts-results"), count = form.querySelector(".ts-count");
    var all = form.querySelector(".ts-all"), catalog = all.getAttribute("href");

    // The full hint is too long for small screens: they get a short one, with the example under the bar.
    var small = window.matchMedia("(max-width: 900px)"), hint = input.placeholder;
    function setHint() { input.placeholder = small.matches ? input.getAttribute("data-short") : hint; }
    setHint();
    small.addEventListener("change", setHint);

    // One option per version (or per trip without versions), with the facts build.py wrote on its row.
    var options = [], trips = [], texts = [], places = searchPlaces();
    form.querySelectorAll("li").forEach(function (li) {
      var text = li.getAttribute("data-words"), slug = li.getAttribute("data-trip");
      texts.push(text);
      if (!li.hasAttribute("data-version")) trips.push({ li: li, w: words(text), options: [] });
      var t = trips[trips.length - 1];
      if (!li.hasAttribute("data-facts")) return;
      var o = Object.assign(JSON.parse(li.getAttribute("data-facts")), { li: li, trip: slug, w: t.li === li ? t.w : t.w.concat(words(text)) });
      t.options.push(o); options.push(o);
    });
    var vocab = vocabulary(texts), another = form.querySelector(".ts-custom:not(.ts-all)"), customize = another.getAttribute("href");

    // If every version of a trip fits, the trip is one row. If only some do, those are the rows.
    function rows(found) {
      var out = [];
      found.forEach(function (o) {
        var t = trips.filter(function (x) { return x.options.indexOf(o) >= 0; })[0];
        var li = t.options.every(function (x) { return found.indexOf(x) >= 0; }) ? t.li : o.li;
        if (out.indexOf(li) < 0) out.push(li);
      });
      return out;
    }
    var allRows = [].slice.call(form.querySelectorAll("li")), rowList = allRows[0].parentNode;
    function update() {
      var text = input.value.trim(), help = helpFor(text), r = searchTrips(help.rest, options, vocab, places), found = r.kind === "none" ? r.options.filter(function (o) { return r.first.indexOf(o.trip) >= 0; }) : r.options;
      var show = rows(found);
      var pages = help.pages.length || r.kind !== "none" || show.length ? help.pages : helpNear(text);
      if (help.only) show = [];
      rowList.querySelectorAll(".ts-help").forEach(function (li) { li.remove(); });
      allRows.forEach(function (li) { li.hidden = show.indexOf(li) < 0; rowList.appendChild(li); });
      if (r.kind === "none") show.forEach(function (li) { rowList.appendChild(li); }); // closest first
      pages.slice().reverse().forEach(function (h) {
        var li = document.createElement("li"), a = document.createElement("a"), name = document.createElement("strong"), about = document.createElement("span");
        li.className = "ts-help"; a.href = helpLink(h, catalog); name.textContent = h.title; about.textContent = h.text;
        a.append(name, about); li.append(a); rowList.prepend(li);
      });
      var n = show.length + (show.length === 1 ? " match" : " matches");
      count.textContent = help.only || (pages.length && r.kind === "none" && !show.length) ? (pages.length === 1 ? "This page can help:" : "These pages can help:") : r.kind === "all" ? "All our trips" : r.kind === "match" ? n : r.kind === "guess" ? "Did you mean “" + r.guess + "”?"
        : r.kind !== "none" ? "We didn't find that exact trip. These are the closest:"
        : "We don't have a trip that matches “" + text + "” yet." + (show.length ? " These are the closest:" : "");
      form.querySelector(".ts-fine").hidden = !show.length;
      box.scrollTop = 0;
      // After "#", so what people type never reaches a server.
      all.href = catalog + (r.kind !== "all" ? "#q=" + encodeURIComponent(text) : "");
      all.textContent = r.kind === "none" ? "See all the trips we have →" : "Search and filter in our full trip catalog →";
      another.href = r.kind === "none" ? customizeLink(customize, text) : customize;
      return { kind: r.kind, rows: show, words: r.words, help: help };
    }
    // Did they type the name of this trip, not just where it is or what you do there?
    function named(li, q) {
      function typed(w) { return q.some(function (x) { return hit(x, [w]); }); }
      var title = words(li.querySelector("strong").textContent).filter(function (w) { return !SKIP.test(w); });
      return words(li.getAttribute("data-names")).some(typed) || title.every(typed);
    }
    function open() {
      if (box.hidden) {
        box.hidden = false;
        // Make room for the list under the bar, also above a phone's keyboard.
        var top = form.getBoundingClientRect().top;
        if (window.innerWidth < 641 || box.getBoundingClientRect().bottom > window.innerHeight) {
          var room = window.innerWidth < 641 ? top - 90 : Math.min(top - 90, box.getBoundingClientRect().bottom - window.innerHeight + 16);
          if (room > 0) window.scrollBy({ top: room, behavior: "smooth" });
        }
      }
    }
    function close() { box.hidden = true; }

    input.addEventListener("focus", function () { update(); open(); });
    input.addEventListener("click", open);
    input.addEventListener("input", function () { update(); open(); });
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var r = update();
      if (r.help.only) { close(); window.location.href = helpLink(r.help.pages[0], catalog); return; }
      if (r.kind === "match" && r.rows.length === 1 && !r.help.pages.length && named(r.rows[0], r.words)) { close(); r.rows[0].querySelector("a").click(); return; }
      if (r.kind !== "all") { all.click(); return; } // a place, activity or length, a guess, or nothing fits: the catalog shows the trips and says so (owner, 2026-12-29)
      open();
      if (document.activeElement !== input) input.focus();
    });
    form.addEventListener("keydown", function (e) {
      if (e.key === "Escape") { input.focus(); close(); return; }
      if (e.key !== "ArrowDown" && e.key !== "ArrowUp") return;
      e.preventDefault();
      if (box.hidden) { open(); return; }
      var stops = [input].concat([].filter.call(box.querySelectorAll("a"), function (a) { return a.offsetParent; }));
      var i = stops.indexOf(document.activeElement) + (e.key === "ArrowDown" ? 1 : -1);
      if (stops[i]) stops[i].focus();
    });
    document.addEventListener("pointerdown", function (e) { if (!form.contains(e.target)) close(); });
    form.addEventListener("focusout", function (e) { if (e.relatedTarget && !form.contains(e.relatedTarget)) close(); });
  })();

  /* ---------- Shop orders (owner, 2026-12-31) ----------
     Stripe sends a paid merchandise order back to the trip catalog with ?order=CE-......: show the thank-you message and empty the cart. */
  (function () {
    var box = document.querySelector(".order-thanks"), got = /[?&]order=(CE-[2-9A-Z]{6})(?:&|$)/.exec(window.location.search);
    if (!box || !got) return;
    try { sessionStorage.removeItem("cart"); } catch (e) { /* no cart kept */ }
    box.querySelector("b").textContent = got[1]; box.querySelector(".order-line").hidden = false; box.hidden = false;
    window.scrollTo(0, 0); box.querySelector("h2").focus({ preventScroll: true });
  })();

  /* ---------- Order page (owner, 2026-12-31) ----------
     "Track Your Order" in the shop's emails opens /order#CE-...... The order script says how far the order is. */
  (function () {
    var page = document.querySelector(".od"); if (!page) return;
    var box = page.querySelector(".od-box"), note = page.querySelector(".od-note"), form = page.querySelector(".od-find"), field = form.querySelector("input"), asked = 0;
    var el = function (tag, text, cls) { var x = document.createElement(tag); if (text) x.textContent = text; if (cls) x.className = cls; return x; };
    var say = function (text) { note.hidden = !text; note.textContent = text; };
    var SAYS = {
      making: "We have your order and we're getting it made. We'll email you a tracking link when it ships.",
      part: "Part of your order has shipped. We'll email you again when the rest does.",
      shipped: "Your order has shipped. It can take a day before the tracking page shows where your package is.",
      stopped: "This order isn't being made at the moment. Please contact us with your order number, and we'll help you."
    };
    function show(o) {
      var at = o.state === "shipped" ? 3 : 2, steps = el("ol", "", "od-steps");
      box.textContent = ""; box.appendChild(el("h2", o.number)); box.appendChild(el("p", "Ordered on " + o.date, "od-date"));
      if (o.state !== "stopped") { ["Order Received", "Being Made", "Shipped"].forEach(function (t, i) { var li = el("li", t, i < at ? "on" : ""); if (i === at - 1) li.setAttribute("aria-current", "step"); steps.appendChild(li); }); box.appendChild(steps); }
      box.appendChild(el("p", SAYS[o.state] || SAYS.making, "od-says"));
      o.parcels.forEach(function (p, i) {
        if (!/^https?:\/\//.test(p.url)) return;
        var d = el("div", "", "od-parcel"), a = el("a", "Track Your Package", "btn"), t = el("div");
        t.appendChild(el("b", o.parcels.length > 1 ? "Package " + (i + 1) : "Your package")); t.appendChild(el("p", p.items.join(", "))); t.appendChild(el("p", (p.carrier ? p.carrier + ", tracking" : "Tracking") + " number " + p.tracking));
        a.href = p.url; a.target = "_blank"; a.rel = "noopener"; d.appendChild(t); d.appendChild(a); box.appendChild(d);
      });
      var ul = el("ul", "", "od-items"); box.appendChild(el("h3", "What You Ordered"));
      o.items.forEach(function (i) {
        var li = el("li"), t = el("div"), img = el("img");
        if (i.img) { img.src = i.img.replace("https://contour-expeditions.com", ""); img.alt = ""; img.width = img.height = 84; li.appendChild(img); }
        t.appendChild(el("b", i.name)); if (i.note) t.appendChild(el("p", i.note)); t.appendChild(el("p", "Quantity: " + i.qty)); li.appendChild(t); ul.appendChild(li);
      });
      box.appendChild(ul); box.hidden = false; form.hidden = true; say("");
    }
    function look() {
      var number = decodeURIComponent(window.location.hash.slice(1)).trim().toUpperCase(), n = ++asked;
      if (/^[2-9A-Z]{6}$/.test(number)) number = "CE-" + number;
      box.hidden = true; form.hidden = false; if (!number) return;
      field.value = number;
      if (!/^CE-[2-9A-Z]{6}$/.test(number)) return say("An order number looks like CE-7KQ4XM. Please check yours and try again.");
      say("Looking for your order…");
      fetch(page.getAttribute("data-status"), { method: "POST", body: JSON.stringify({ track: number }) }).then(function (r) { return r.json(); }).then(function (r) {
        if (n !== asked) return;
        if (r.order) return show(r.order);
        if (r.error !== "unknown") throw new Error("no answer");
        say("We can't find this order number. Please check it against your email. If you only just paid, try again in 10 minutes. A payment from a bank account can take up to 4 business days to clear.");
      }).catch(function () { if (n === asked) say("We couldn't look up your order just now. Please try again in a few minutes, or contact us with your order number."); });
    }
    form.addEventListener("submit", function (ev) { ev.preventDefault(); var v = "#" + field.value.trim(); if (window.location.hash === v) look(); else window.location.hash = v; });
    window.addEventListener("hashchange", look); look();
  })();

  /* ---------- Trip catalog (owner, 2026-12-29) ----------
     Search and filters. Each trip is a card with one row per option (version); only the options that fit are shown.
     The choices are kept in the address after "#", so Back works and a filtered list can be shared. */
  (function () {
    var form = document.querySelector(".cat-side");
    if (!form) return;
    var data = JSON.parse(document.getElementById("catalog-data").textContent);
    var main = document.querySelector(".cat-main"), list = main.querySelector(".cat-list"), none = main.querySelector(".cat-none"), top = document.querySelector(".cat-none-top");
    var count = main.querySelector(".cat-count"), chips = main.querySelector(".cat-chips"), sort = main.querySelector(".cat-sort"), price = main.querySelector(".cat-price");
    var search = document.getElementById("cat-q"), toggle = form.querySelector(".cat-toggle"), panel = form.querySelector(".cat-filters");
    var showBtn = form.querySelector(".cat-show"), hint = form.querySelector(".cat-hint");
    var from = form.elements.from, to = form.elements.to, group = form.elements.group;
    var BOXES = ["price", "length", "type", "country", "level", "style", "sleep"], LINES = ["from", "to", "group"];
    var asked = ""; // the search in use: the text when Search was last pressed or typing paused

    data.trips.forEach(function (t, i) {
      t.el = list.children[i]; t.order = i; t.w = words(t.words);
      t.options.forEach(function (o, k) { o.el = t.el.querySelectorAll(".cat-opts > li")[k]; o.w = t.w.concat(words(o.words)); o.trip = t.slug; o.card = t; });
    });
    var options = [].concat.apply([], data.trips.map(function (t) { return t.options; }));
    var vocab = vocabulary(data.trips.map(function (t) { return t.words + " " + t.options.map(function (o) { return o.words; }).join(" "); })), places = searchPlaces();
    var note = main.querySelector(".cat-note:not(.cat-help)"), helpNote = main.querySelector(".cat-help");

    /* Dates: hut beds and group departures come from the same files as the trip pages' calendars, loaded when first needed. */
    var files = {}, now = new Date();
    function iso(d) { return d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0"); }
    function plus(day, n) { var p = day.split("-"); return iso(new Date(+p[0], p[1] - 1, +p[2] + n)); }
    var today = iso(now);
    from.min = to.min = today;
    function needDates() { return !!(from.value || to.value || group.value); }
    function loadDates() {
      options.forEach(function (o) {
        if (!o.src || files[o.src]) return;
        files[o.src] = { wait: true };
        fetch(o.src, { cache: "no-cache" }).then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
          .then(function (j) { files[o.src] = { days: j.days }; }, function () { files[o.src] = { failed: true }; }).then(render);
      });
    }
    // Text to show on an option that fits the dates and group size, or "" if it doesn't fit.
    function dateFit(o) {
      var size = +group.value || 1, first = from.value > today ? from.value : today, last = to.value ? plus(to.value, 1 - o.days) : "9999";
      if (size > o.max && !(size === 7 && o.max >= 7)) return "";
      function many(n, one) { return n + " " + one + (n === 1 ? "" : "s"); }
      if (o.kind === "windows") {
        var open = o.windows.some(function (w) { return (w[0] > first ? w[0] : first) <= (w[1] < last ? w[1] : last); });
        return open ? "You choose the start date. We confirm it when you book." : "";
      }
      if (o.kind === "starts") {
        var fits = o.starts.filter(function (d) { return d >= first && d <= last; });
        return fits.length ? many(fits.length, "sample start date") + ", still to be confirmed" : "";
      }
      if (!o.src) return "";
      var f = files[o.src] || {};
      if (f.failed) return "We couldn't load the dates. Check them on the trip page.";
      if (!f.days) return "Checking dates…";
      var n = Object.keys(f.days).filter(function (d) {
        return d >= first && d <= last && f.days[d].every(function (beds) { return beds === null || beds >= size; });
      }).length;
      if (!n) return "";
      return o.kind === "huts" ? many(n, "possible start date") + ". We confirm the beds when you book." : many(n, "sample departure") + ", still to be confirmed";
    }

    function picked(name) { return [].filter.call(form.querySelectorAll('[name="' + name + '"]'), function (b) { return b.checked; }).map(function (b) { return b.value; }); }
    function within(n, r) { return n >= r[0] && n <= r[1]; }
    var has = {
      country: function (o, v) { return o.card.countries.indexOf(v) >= 0; },
      style: function (o, v) { return o.card.style === v; },
      length: function (o, v) { return within(o.days, data.lengths[v]); },
      price: function (o, v) { return within(o.price, data.prices[v]); },
      level: function (o, v) { return o.level === +v; },
      type: function (o, v) { return o.types.indexOf(v) >= 0; },
      sleep: function (o, v) { return o.sleep.indexOf(v) >= 0; }
    };
    function tripsIn(opts) { return data.trips.filter(function (t) { return opts.some(function (o) { return o.card === t; }); }); }
    function plural(n, one) { return n + " " + one + (n === 1 ? "" : "s"); }

    function chip(label, off) {
      var b = document.createElement("button");
      b.type = "button"; b.textContent = label; b.setAttribute("aria-label", "Remove filter: " + label);
      b.addEventListener("click", function () { off(); changed(); count.focus(); });
      chips.appendChild(b);
    }
    function nice(day) { var p = day.split("-"); return new Date(+p[0], p[1] - 1, +p[2]).toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric" }); }
    function link(href, text) { var a = document.createElement("a"); a.href = href; a.textContent = text; return a; }

    function render() {
      var on = {}, active = 0;
      BOXES.forEach(function (n) { on[n] = picked(n); active += on[n].length; });
      LINES.forEach(function (n) { if (form.elements[n].value) active++; });
      var dates = needDates();
      if (dates) loadDates();
      var wrong = !!(from.value && to.value && to.value < from.value);
      hint.hidden = !dates;
      hint.textContent = wrong ? "The second date is before the first one." : "Most dates are samples or still to be confirmed. Trips without dates yet are left out.";

      // A search that finds nothing shows every trip, the closest first, with a message on top.
      var help = helpFor(asked), result = searchTrips(help.rest, options, vocab, places), base = result.options, missed = result.kind === "none";
      var place = new Map(); // where the search puts each trip in the list
      if (missed) base.forEach(function (o, i) { if (!place.has(o.card)) place.set(o.card, i); });
      var fitText = new Map();
      if (dates) base = base.filter(function (o) { var s = dateFit(o); fitText.set(o, s); return s; });
      function pass(skip) {
        return base.filter(function (o) {
          return BOXES.every(function (n) { return n === skip || !on[n].length || on[n].some(function (v) { return has[n](o, v); }); });
        });
      }
      var show = pass(), trips = tripsIn(show);

      // How many trips each box would show
      BOXES.forEach(function (n) {
        var pool = pass(n);
        form.querySelectorAll('[name="' + n + '"]').forEach(function (b) {
          var c = tripsIn(pool.filter(function (o) { return has[n](o, b.value); })).length;
          b.parentNode.querySelector("i").textContent = c;
          b.parentNode.classList.toggle("is-empty", !c && !b.checked);
        });
      });

      options.forEach(function (o) {
        o.el.hidden = show.indexOf(o) < 0;
        var s = o.el.querySelector(".cat-fit"); s.hidden = !dates; s.textContent = fitText.get(o) || "";
      });
      data.trips.forEach(function (t) {
        t.el.hidden = trips.indexOf(t) < 0;
        t.rank = Math.min.apply(null, t.options.filter(function (o) { return !o.el.hidden; }).map(function (o) { return sort.value === "price-high" ? -o.price : sort.value ? o[sort.value] : place.get(t) || 0; }));
      });
      var order = data.trips.slice().sort(function (a, b) { return a.rank === b.rank ? a.order - b.order : a.rank - b.rank; });
      if (order.some(function (t, i) { return list.children[i] !== t.el; })) order.forEach(function (t) { list.appendChild(t.el); });

      count.textContent = !trips.length ? "No Trips" : show.length === options.length ? "All Our Trips" : "Trips That Fit Your Choices"; // no numbers here (owner, 2026-12-31)
      price.value = on.price.length > 1 ? "many" : on.price[0] || ""; // the same choice as the price boxes on the left
      toggle.querySelector("span").textContent = active ? "(" + active + ")" : "";
      showBtn.textContent = trips.length ? "Show " + plural(trips.length, "Trip") : "No Trips Fit";

      chips.textContent = "";
      if (asked && !missed) chip("“" + asked + "”", function () { search.value = asked = ""; });
      BOXES.forEach(function (n) {
        form.querySelectorAll('[name="' + n + '"]').forEach(function (b) {
          if (b.checked) chip(b.parentNode.querySelector("span").textContent, function () { b.checked = false; });
        });
      });
      if (from.value) chip("From " + nice(from.value), function () { from.value = ""; });
      if (to.value) chip("Back by " + nice(to.value), function () { to.value = ""; });
      if (group.value) chip(group.options[group.selectedIndex].text, function () { group.value = ""; });
      if (chips.children.length > 1) {
        var all = document.createElement("button");
        all.type = "button"; all.className = "cat-clear"; all.textContent = "Clear all";
        all.addEventListener("click", clear);
        chips.appendChild(all);
      }
      chips.hidden = !chips.children.length;

      // The owner's messages (2026-12-29). A search shows one across the page, above the search box, whether it found trips
      // or not; filters that leave nothing show theirs where the trips would be, next to the boxes being ticked.
      var matched = result.kind === "match" && trips.length > 0, close = /guess|near|part/.test(result.kind) && trips.length > 0;
      top.hidden = !missed && !matched && !close;
      note.hidden = !(result.note && trips.length);
      note.textContent = result.note || "";
      var pages = help.pages.length || !missed || result.first.length ? help.pages : helpNear(asked);
      helpNote.hidden = !pages.length;
      helpNote.textContent = pages.length > 1 ? "These pages may help: " : "This page may help: ";
      if (pages.length && !help.pages.length) top.hidden = true; // a half-typed or misspelled help word, not a trip we don't have
      pages.forEach(function (h, i) { helpNote.append(i ? (i < pages.length - 1 ? ", " : " and ") : "", link(h.page, h.title)); });
      top.classList.toggle("is-found", matched); // a red line on the left instead of the red outline
      none.hidden = trips.length > 0;
      function reach() { return link("contact", "reach out"); }
      if (matched) message(top, "Our Trips That Match Your Search", [
        [(show.length === 1 ? "We have a trip that matches" : "We have a few trips that match") + " your search for “" + asked + "”. Have a look and ", reach(), " if you have any questions."],
        ["Don't see exactly what you're looking for? We help clients plan customized trips all over the world. Please ", reach(), " and we can help build your dream expedition."]]);
      else message(top, "Sorry, That Trip's Not On Our Map Yet", [
        ["Your search for “" + asked + "” didn't match any of our existing trips, however we'd love to help you plan a customized adventure catered to your goals. Please ", reach(), " and we can begin building this together."],
        ["Alternatively, we think you might love the trips listed below based on your search for “" + asked + "”."]], asked);
      if (result.kind === "guess" && !top.hidden) {
        var yes = document.createElement("button"), title = top.querySelector("h2");
        yes.type = "button"; yes.textContent = result.guess;
        yes.addEventListener("click", function () { search.value = asked = result.guess; changed(); top.focus({ preventScroll: true }); });
        title.textContent = "Did you mean "; title.append(yes, "?");
      }
      var inWay = !trips.length && blocking();
      if (inWay) {
        message(none, "Your Filters Are Hiding Trips", [[inWay.all ? "No trip fits " + (asked ? "your search and " : "") + "all the filters you picked." : "The " + inWay.label + " " + (inWay.many ? "filters hide " : "filter hides ") + plural(inWay.count, "trip") + (asked ? " that " + (inWay.count === 1 ? "fits" : "fit") + " your search for “" + asked + "”." : " that " + (inWay.count === 1 ? "fits" : "fit") + " your other filters.")]]);
        var off = document.createElement("button");
        off.type = "button"; off.className = "btn"; off.textContent = inWay.many ? "Remove These Filters" : "Remove This Filter";
        off.addEventListener("click", function () { inWay.names.forEach(function (n) { if (BOXES.indexOf(n) < 0) form.elements[n].value = ""; else form.querySelectorAll('[name="' + n + '"]').forEach(function (b) { b.checked = false; }); }); changed(); count.focus(); });
        none.querySelector(".btn").replaceWith(off);
      } else message(none, "No Trips Match Your Filters", [["Try removing a filter to see more trips. If we don't have the trip you want, please ", reach(), " and we'd love to help you plan it."]]);
    }
    // When filters leave nothing: the one filter to take away to see trips again, or all of them if one isn't enough.
    function blocking() {
      var on = BOXES.filter(function (n) { return picked(n).length; }), lines = LINES.filter(function (n) { return form.elements[n].value; });
      var found = searchTrips(helpFor(asked).rest, options, vocab, places).options;
      function left(without) {
        var useDates = lines.some(function (n) { return without.indexOf(n) < 0; });
        if (useDates && without.some(function (n) { return LINES.indexOf(n) >= 0; })) return 0; // dates and group size are taken away together
        return tripsIn(found.filter(function (o) {
          return (!useDates || dateFit(o)) && on.every(function (n) { return without.indexOf(n) >= 0 || picked(n).some(function (v) { return has[n](o, v); }); });
        })).length;
      }
      function names(n) { return [].filter.call(form.querySelectorAll('[name="' + n + '"]'), function (b) { return b.checked; }).map(function (b) { return "“" + b.parentNode.querySelector("span").textContent + "”"; }); }
      var tries = on.map(function (n) { var l = names(n); return { names: [n], label: l.join(" and "), many: l.length > 1 }; });
      if (lines.length) tries.push({ names: lines, label: lines.length > 1 || lines[0] !== "group" ? "date" + (lines.indexOf("group") >= 0 ? " and group size" : "") : "group size", many: lines.length > 1 });
      if (tries.length > 1) tries.push({ names: on.concat(lines), many: true, all: true });
      tries.forEach(function (t) { t.count = left(t.names); });
      return tries.filter(function (t) { return t.count; })[0];
    }
    // A title, paragraphs (each a list of text and links) and the Customize button, which carries over what they searched for.
    function message(box, title, paragraphs, wanted) {
      box.textContent = "";
      if (box.hidden) return;
      var text = document.createElement("div"), h = document.createElement("h2"), btn = link(wanted ? customizeLink("customize", wanted) : "customize", "Customize Your Adventure →");
      h.textContent = title;
      text.append(h);
      paragraphs.forEach(function (parts) { var p = document.createElement("p"); p.append.apply(p, parts); text.append(p); });
      btn.className = "btn";
      box.append(text, btn);
    }

    function save() {
      var p = new URLSearchParams();
      if (asked) p.set("q", asked);
      BOXES.forEach(function (n) { if (picked(n).length) p.set(n, picked(n).join(",")); });
      LINES.forEach(function (n) { if (form.elements[n].value) p.set(n, form.elements[n].value); });
      if (sort.value) p.set("sort", sort.value);
      var s = p.toString();
      history.replaceState(null, "", window.location.pathname + window.location.search + (s ? "#" + s : ""));
    }
    function restore() {
      var p = new URLSearchParams(window.location.hash.slice(1));
      search.value = asked = (p.get("q") || "").trim().slice(0, 80);
      BOXES.forEach(function (n) {
        var v = (p.get(n) || "").split(",");
        form.querySelectorAll('[name="' + n + '"]').forEach(function (b) { b.checked = v.indexOf(b.value) >= 0; if (b.checked) b.closest("details").open = true; });
      });
      LINES.forEach(function (n) { form.elements[n].value = p.get(n) || ""; });
      sort.value = p.get("sort") || "";
      if (sort.selectedIndex < 0) sort.value = "";
      if (group.selectedIndex < 0) group.value = "";
      render();
    }
    function changed() { save(); render(); }
    function clear() {
      form.reset(); search.value = asked = "";
      LINES.forEach(function (n) { form.elements[n].value = ""; });
      changed(); count.focus();
    }
    function openPanel(open) { toggle.setAttribute("aria-expanded", String(open)); panel.classList.toggle("open", open); }

    count.tabIndex = -1;
    panel.addEventListener("change", changed);
    sort.addEventListener("change", changed);
    price.addEventListener("change", function () {
      form.querySelectorAll('[name="price"]').forEach(function (b) { b.checked = b.value === price.value; });
      changed();
    });
    toggle.addEventListener("click", function () { openPanel(toggle.getAttribute("aria-expanded") !== "true"); });
    showBtn.addEventListener("click", function () { openPanel(false); main.scrollIntoView(); count.focus({ preventScroll: true }); });
    // Emptying the box (or its ×) brings every trip back straight away; a new search waits for Search or Enter.
    search.addEventListener("input", function () { if (!search.value.trim() && asked) { asked = ""; changed(); } });
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var help = helpFor(search.value);
      if (help.only) { window.location.href = helpLink(help.pages[0], window.location.href); return; }
      asked = search.value.trim(); changed();
      if (window.innerWidth <= 900) { openPanel(false); search.blur(); }
      if (!top.hidden) { top.scrollIntoView(); top.focus({ preventScroll: true }); }
      else if (window.innerWidth <= 900) main.scrollIntoView();
    });
    window.addEventListener("hashchange", function () { if (window.location.hash.indexOf("=") > 0 || !window.location.hash) restore(); });
    restore();
    // Arriving with a search or filters: start at the trips, not at the photo above them. Back and reload keep their place.
    var came = window.performance && performance.getEntriesByType && performance.getEntriesByType("navigation")[0];
    if (window.location.hash.indexOf("=") > 0 && (!came || came.type === "navigate")) {
      var stay = false, start = function () { if (!stay) document.querySelector(".cat-section").scrollIntoView({ behavior: "instant", block: "start" }); };
      ["wheel", "touchstart", "keydown", "pointerdown"].forEach(function (ev) { window.addEventListener(ev, function () { stay = true; }, { passive: true, once: true }); });
      start();
      window.addEventListener("load", start);
    }
  })();
})();
