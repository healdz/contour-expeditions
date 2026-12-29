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
      // With hover the menu is already open, so a click keeps it open instead of closing it.
      var open = btn.getAttribute("aria-expanded") === "true" && !(window.matchMedia("(hover: hover) and (min-width: 1024px)").matches);
      closeDropdowns(btn);
      btn.setAttribute("aria-expanded", String(!open));
      menu.classList.toggle("open", !open);
    });
  });

  // Desktop: open on hover as well as click (owner, 2026-12-17). Not used in the mobile menu.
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

  /* Ask About a Trip, for a trip without a calendar: write the group size and date picked on the trip page */
  if (msgField && !msgField.value && msgField.hasAttribute("data-auto") && tripField && tripField.value && params.get("group") &&
      !document.querySelector('.date-fields[data-trip="' + tripField.value + '"]')) {
    var askN = parseInt(params.get("group"), 10) || 2, askDate = params.get("start");
    var askSize = document.getElementById("f-group");
    if (askSize) { askSize.value = askN >= 7 ? "7+" : String(askN); if (!askSize.value) askSize.selectedIndex = 0; }
    msgField.value = "Hi, I'm interested in " + tripField.options[tripField.selectedIndex].text.replace(/\s*\((un)?guided\)$/i, "") + " for " +
      (askN >= 7 ? "7 or more people" : askN + (askN === 1 ? " person" : " people")) +
      (/^\d{4}-\d{2}-\d{2}$/.test(askDate || "") ? " starting on " + new Date(askDate + "T00:00:00").toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric" }) : "") + ". ";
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
    var money = function (n) { return "$" + n.toLocaleString("en-US"); };
    var who = group + (group === 1 ? " person" : " people");
    var when = startDate.toLocaleDateString("en-GB", { weekday: "long", day: "numeric", month: "long", year: "numeric" });
    var ref = tripSel.value + "_" + start + "_g" + group;
    var email = (form.querySelector('[name="email"]') || {}).value || "";
    var url = base + "?client_reference_id=" + encodeURIComponent(ref) + (email ? "&prefilled_email=" + encodeURIComponent(email) : "");
    var due = new Date(startDate); due.setDate(due.getDate() - trip.balance_days);
    var options = choice ? {
      deposit: { amount: money(trip.deposit * group), text: "The balance of " + money(trip.balance * group) + " is charged to the same card or bank account on " +
        due.toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric" }) + "." },
      full: { amount: money(trip.price * group), text: "The full price of your trip, with no balance to pay later." }
    } : null;
    if (kind === "deposit") {
      return {
        kind: "deposit",
        options: options,
        ref: ref,
        url: url,
        amount: money(trip.deposit * group) + " deposit",
        button: "Pay " + money(trip.deposit * group) + " Deposit →",
        summary: trip.name + " for " + who + ", starting " + when + ". Pay a " + money(trip.deposit) + " per person deposit now (" +
          money(trip.deposit * group) + ") to hold your dates. The balance of " + money(trip.balance * group) +
          " is charged to the same card or bank account on " + due.toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric" }) + ".",
        note: "Secure checkout by Stripe. Your deposit is refunded in full if we can't confirm all of the huts for your dates."
      };
    }
    return {
      kind: "full",
      options: options,
      ref: ref,
      url: url,
      amount: money(trip.price * group) + " in full",
      button: "Pay " + money(trip.price * group) + " →",
      summary: trip.name + " for " + who + ", starting " + when + ". " + (early ? "The full " : "Your trip starts within " + trip.balance_days +
        " days, so the full ") + money(trip.price) + " per person (" + money(trip.price * group) + ") is " + (early ? "paid today, with no balance to pay later." : "due now."),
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
    var money = function (n) { return "$" + n.toLocaleString("en-US"); };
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
        row(dl, pay ? "Due today" : "Deposit to book", money((pay && pay.kind === "full" ? per : depositEach) * g.n), "due");
      }
      if (!t.confirmed) note.textContent = "Sample price. We confirm the final price before you pay.";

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

    // "Not ready to book yet?" carries the trip, group and date over to Ask About a Trip
    var syncNotReady = function () {
      var base = document.body.getAttribute("data-root") || "";
      var q = [];
      if (tripField.value) q.push("trip=" + encodeURIComponent(tripField.value));
      if (tripField.value) q.push("group=" + encodeURIComponent(groupSel.value.replace("+", "")));
      var key = startKey();
      if (key && !(noCal && !noCal.hidden)) q.push("start=" + key);
      document.querySelectorAll(".not-ready-link").forEach(function (a) {
        a.href = base + "enquire" + (q.length ? "?" + q.join("&") : "") + "#enquiry-form";
      });
    };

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
          ["access_key", "from_name", "trip", "stripe reference"].forEach(function (key) {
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
      [["Browse Guided Expeditions", "guided-trips", ""], ["Browse Unguided Adventures", "unguided-trips", " btn-outline"]].forEach(function (l) {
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
     one viewer with every photo on the page (gallery first, then any others). */
  var photoTriggers = Array.prototype.slice.call(document.querySelectorAll(".gallery-item, .photo-open"));
  if (photoTriggers.length) {
    var photos = [];
    var photoIndex = function (src) {
      for (var j = 0; j < photos.length; j++) if (photos[j].src === src) return j;
      return -1;
    };
    var addPhoto = function (el) {
      var src = el.getAttribute("data-full");
      var thumb = el.querySelector("img");
      var alt = el.getAttribute("data-alt") || (thumb ? thumb.alt : "");
      if (src && photoIndex(src) === -1) photos.push({ src: src, alt: alt });
    };
    document.querySelectorAll(".gallery-item").forEach(addPhoto);
    document.querySelectorAll(".photo-open").forEach(addPhoto);

    var box = document.createElement("dialog");
    box.className = "lightbox";
    box.setAttribute("aria-label", "Photo viewer");
    box.innerHTML =
      '<figure><img alt=""></figure>' +
      '<button class="lb-prev" type="button" aria-label="Previous photo">&#8249;</button>' +
      '<button class="lb-next" type="button" aria-label="Next photo">&#8250;</button>' +
      '<button class="lb-close" type="button" aria-label="Close">&times;</button>' +
      '<span class="lb-count" aria-live="polite"></span>';
    document.body.appendChild(box);
    var boxImg = box.querySelector("img");
    var boxCount = box.querySelector(".lb-count");
    var current = 0, opener = null;
    if (photos.length < 2) {
      box.querySelector(".lb-prev").hidden = true;
      box.querySelector(".lb-next").hidden = true;
    }

    var showPhoto = function (i) {
      current = (i + photos.length) % photos.length;
      boxImg.src = photos[current].src;
      boxImg.alt = photos[current].alt;
      boxCount.textContent = (current + 1) + " / " + photos.length;
    };

    photoTriggers.forEach(function (item) {
      item.addEventListener("click", function () {
        opener = item;
        showPhoto(Math.max(0, photoIndex(item.getAttribute("data-full"))));
        box.showModal();
      });
    });
    box.querySelector(".lb-prev").addEventListener("click", function () { showPhoto(current - 1); });
    box.querySelector(".lb-next").addEventListener("click", function () { showPhoto(current + 1); });
    box.querySelector(".lb-close").addEventListener("click", function () { box.close(); });
    // clicking anywhere except the photo, its caption or a button closes the viewer
    box.addEventListener("click", function (e) {
      if (!e.target.closest("img, button, .lb-count")) box.close();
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

  document.querySelectorAll(".hut-cal").forEach(function (cal) {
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
          " starting on " + (committed ? fmt(parse(committed), fmtLong) : "___") + ". ";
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

  /* ---------- Route maps ---------- */
  var maps = document.querySelectorAll(".route-map[data-route]");
  if (maps.length && window.L) {
    maps.forEach(function (el) {
      var points = JSON.parse(el.getAttribute("data-route"));
      var latlngs = points.map(function (p) { return [p[0], p[1]]; });
      var loop = el.getAttribute("data-loop");
      var loopLatLngs = loop ? JSON.parse(loop) : null;

      var map = L.map(el, { scrollWheelZoom: false, zoomSnap: el.hasAttribute("data-focus") || el.hasAttribute("data-fit") ? 0.25 : 1 });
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
      map.fitBounds(bounds, { padding: [40, 40] });
      // Maps inside a hidden trek version have no size until it is shown
      el._refit = function () { map.invalidateSize(); map.fitBounds(bounds, { padding: [40, 40] }); };
    });
  }

  /* ---------- Trek picker (trips that come in several lengths) ---------- */
  var picker = document.querySelector(".trek-picker");
  if (picker) {
    var options = Array.prototype.slice.call(picker.querySelectorAll(".trek-option"));
    var panels = document.querySelectorAll(".variant");
    var chooseTrek = function (key, fromUser) {
      options.forEach(function (o) {
        var on = o.getAttribute("data-variant") === key;
        o.setAttribute("aria-checked", on ? "true" : "false");
        o.classList.toggle("is-selected", on);
      });
      panels.forEach(function (p) { p.hidden = p.getAttribute("data-variant") !== key; });
      document.querySelectorAll(".variant:not([hidden]) .route-map").forEach(function (m) { if (m._refit) m._refit(); });
      if (fromUser && window.history && history.replaceState) history.replaceState(null, "", "#" + key);
    };
    var fromHash = function () {
      var h = decodeURIComponent(window.location.hash.slice(1)).toLowerCase();
      var hit = options.filter(function (o) {
        return o.getAttribute("data-variant") === h || (o.getAttribute("data-alias") || "").split(" ").indexOf(h) !== -1;
      })[0];
      return hit ? hit.getAttribute("data-variant") : null;
    };
    options.forEach(function (o, i) {
      o.addEventListener("click", function () { chooseTrek(o.getAttribute("data-variant"), true); });
      o.addEventListener("keydown", function (ev) {
        var step = ev.key === "ArrowRight" || ev.key === "ArrowDown" ? 1 : ev.key === "ArrowLeft" || ev.key === "ArrowUp" ? -1 : 0;
        if (!step) return;
        ev.preventDefault();
        var next = options[(i + step + options.length) % options.length];
        next.focus();
        chooseTrek(next.getAttribute("data-variant"), true);
      });
    });
    chooseTrek(fromHash() || picker.getAttribute("data-default"), false);
    window.addEventListener("hashchange", function () { var k = fromHash(); if (k) chooseTrek(k, false); });
  }

  /* ---------- Trip page with a booking panel on the right (owner, 2026-12-29) ----------
     Walk picker, start date calendar and a map that follows the open day. The panel sits beside the
     page on wide screens and opens from the bar at the bottom on small ones. */
  var sidePage = document.querySelector(".tl-panel");
  if (sidePage) (function () {
    var all = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
    var one = function (s) { return document.querySelector(s); };
    var W = JSON.parse(document.getElementById("side-walks").textContent);
    var root = document.body.getAttribute("data-root") || "";
    var season = +sidePage.getAttribute("data-season");
    var walk = sidePage.getAttribute("data-default"), day = 0, start = null, routes = null;
    var now = new Date(), first = new Date(season, 0, 1);
    if (first < now) first = new Date(now.getFullYear(), now.getMonth(), 1);
    var month = new Date(season, 3, 1); if (month < first) month = first;
    var mapEl = one(".tl-map");

    // Map: a picture of our own map, with the traced route drawn over it (assets/data/maps/<slug>.json)
    function drawMap() {
      if (!routes || !mapEl.clientWidth) return;
      var m = routes[walk], box = { w: mapEl.clientWidth, h: mapEl.clientHeight };
      if (mapEl._walk !== walk) {
        mapEl._walk = walk;
        var d = m.lines.map(function (l) { return "M" + l.map(function (p) { return p[0] + " " + p[1]; }).join("L"); });
        mapEl.innerHTML = '<div class="lay"><img alt="" src="' + root + W[walk].map + '"><svg viewBox="0 0 1000 1250" aria-hidden="true">' +
          d.map(function (x) { return '<path class="casing" d="' + x + '"/>'; }).join("") +
          d.map(function (x, i) { return '<path class="line" data-day="' + m.days[i] + '" d="' + x + '"/>'; }).join("") + "</svg></div>";
        m.pts.forEach(function (p) {
          var pin = document.createElement("div");
          pin.className = "pin" + (p[3] === "start" ? " end" : "");
          var s = document.createElement("span"); s.textContent = p[0]; pin.appendChild(s);
          pin._p = p; mapEl.appendChild(pin);
        });
      }
      var idx = m.days.indexOf(day), pts = idx < 0 ? [].concat.apply([], m.lines) : m.lines[idx];
      mapEl.classList.toggle("has-day", idx >= 0);
      all(".line", mapEl).forEach(function (l) { l.classList.toggle("on", +l.getAttribute("data-day") === day); });
      var xs = pts.map(function (p) { return p[0]; }), ys = pts.map(function (p) { return p[1]; });
      var x0 = Math.min.apply(0, xs), x1 = Math.max.apply(0, xs), y0 = Math.min.apply(0, ys), y1 = Math.max.apply(0, ys);
      var padX = Math.min(110, box.w * .16), padY = Math.min(60, box.h * .1);
      var cover = box.h / 1250; // the west side is open sea, so the map may stop short of the left edge
      var s = Math.min((box.w - 2 * padX) / (x1 - x0), (box.h - 2 * padY) / (y1 - y0));
      s = Math.max(cover, Math.min(s, 2.4));
      var tx = Math.max(box.w - 1000 * s, box.w / 2 - s * (x0 + x1) / 2);
      if (1000 * s >= box.w) tx = Math.min(0, tx); else tx = box.w - 1000 * s;
      var ty = Math.min(0, Math.max(box.h - 1250 * s, box.h / 2 - s * (y0 + y1) / 2));
      mapEl.querySelector(".lay").style.transform = "translate(" + tx + "px," + ty + "px) scale(" + s + ")";
      mapEl.style.setProperty("--s", s);
      var ends = idx < 0 ? null : [pts[0], pts[pts.length - 1]], placed = [];
      var pins = all(".pin", mapEl);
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
        var best = [n._p[4], "left", "right", "bottom", "top"].filter(function (c) { return clear(spot(c)); })[0];
        n.classList.remove("left", "right", "top", "bottom"); n.classList.add(best || "right");
        if (best) placed.push(spot(best)); else n.classList.add("quiet");
      });
    }
    if (mapEl) {
      fetch(mapEl.getAttribute("data-src")).then(function (r) { return r.json(); }).then(function (r) { routes = r; drawMap(); })
        .catch(function (err) { console.error("Route map failed:", err); });
      if (window.ResizeObserver) new ResizeObserver(drawMap).observe(mapEl);
    }

    // One day open at a time, and the map zooms to it
    all(".tl-days details").forEach(function (d) {
      d.addEventListener("toggle", function () {
        var n = +d.getAttribute("data-day");
        if (d.open) {
          all("details[open]", d.parentNode).forEach(function (o) { if (o !== d) o.open = false; });
          day = n; drawMap();
        } else if (day === n) { day = 0; drawMap(); }
      });
    });

    var iso = function (d) { return d.getFullYear() + "-" + ("0" + (d.getMonth() + 1)).slice(-2) + "-" + ("0" + d.getDate()).slice(-2); };
    var plus = function (d, n) { return new Date(d.getFullYear(), d.getMonth(), d.getDate() + n); };
    var fmt = function (d) { return d.toLocaleDateString("en-US", { month: "short", day: "numeric" }); };
    function calendar() {
      var grid = one(".tl-grid"), w = W[walk];
      one(".tl-month").textContent = month.toLocaleDateString("en-US", { month: "long", year: "numeric" });
      one(".tl-prev").disabled = month <= first; one(".tl-next").disabled = month.getFullYear() === season && month.getMonth() === 11;
      grid.innerHTML = ["M", "T", "W", "T", "F", "S", "S"].map(function (x) { return '<span class="dow">' + x + "</span>"; }).join("");
      var pad = (month.getDay() + 6) % 7, n = new Date(month.getFullYear(), month.getMonth() + 1, 0).getDate(), i;
      for (i = 0; i < pad; i++) grid.appendChild(document.createElement("span"));
      for (i = 1; i <= n; i++) (function (d) {
        var ok = d > now, b = document.createElement("button");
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
      all(".tl-price").forEach(function (x) { x.textContent = w.price; });
      all(".tl-name").forEach(function (x) { x.textContent = w.name + " · " + w.days + (start ? " · " + fmt(start) : ""); });
      all(".tl-dates").forEach(function (x) { x.textContent = start ? "Reserve" : "Choose Dates"; });
      all(".tl-dep").forEach(function (x) { x.textContent = w.deposit + " deposit per person"; });
      all("[data-pick]").forEach(function (x) { x.setAttribute("aria-pressed", String(x.getAttribute("data-pick") === walk)); });
      var g = one(".tl-size");
      var q = "trip=" + w.value + "&group=" + g.value + (start ? "&start=" + iso(start) : "");
      var each = +w.price.replace(/\D/g, ""), k = +g.value;
      one(".tl-sel").textContent = !start ? "Choose your preferred start date in " + season + "." :
        fmt(start) + " – " + fmt(plus(start, w.nights)) + ", " + start.getFullYear() + (k < 7 ? " · $" + (each * k).toLocaleString("en-US") + " for " + k + (k === 1 ? " person" : " people") : "");
      one(".tl-book").href = root + "reserve?" + q + "#booking-form";
      one(".tl-ask").href = root + "enquire?" + q + "#enquiry-form";
      calendar();
    }
    if (one(".tl-grid")) {
      one(".tl-prev").addEventListener("click", function () { month = new Date(month.getFullYear(), month.getMonth() - 1, 1); calendar(); });
      one(".tl-next").addEventListener("click", function () { month = new Date(month.getFullYear(), month.getMonth() + 1, 1); calendar(); });
      one(".tl-size").addEventListener("change", panel);
    }


    function pick(key, fromUser) {
      walk = key; day = 0;
      all(".tl-days details[open]").forEach(function (o) { o.open = false; });
      all(".variant").forEach(function (v) { v.hidden = v.getAttribute("data-variant") !== key; });
      panel(); drawMap();
      if (fromUser && window.history && history.replaceState) history.replaceState(null, "", "#" + key);
    }
    all("[data-pick]").forEach(function (b) { b.addEventListener("click", function () { pick(b.getAttribute("data-pick"), true); }); });
    var fromHash = function () {
      var h = decodeURIComponent(window.location.hash.slice(1)).toLowerCase();
      return Object.keys(W).filter(function (k) { return k === h || W[k].alias.indexOf(h) !== -1; })[0];
    };
    window.addEventListener("hashchange", function () { var k = fromHash(); if (k) pick(k, false); });

    // Small screens: the bar opens the panel in a dialog, or goes on to booking once a date is chosen
    var dlg = one(".tl-dialog"), side = one(".tl-side");
    one(".tl-dates").addEventListener("click", function () {
      if (start) { one(".tl-book").click(); return; }
      dlg.appendChild(sidePage);
      dlg.showModal();
    });
    one(".tl-x").addEventListener("click", function () { dlg.close(); });
    dlg.addEventListener("click", function (e) { if (e.target === dlg) dlg.close(); });
    dlg.addEventListener("close", function () { side.appendChild(sidePage); });

    var links = all(".tl-nav a");
    var spy = function () {
      var cur = links[0];
      links.forEach(function (a) { if (one(a.getAttribute("href")).getBoundingClientRect().top < 190) cur = a; });
      links.forEach(function (a) { if (a === cur) a.setAttribute("aria-current", "true"); else a.removeAttribute("aria-current"); });
    };
    window.addEventListener("scroll", spy, { passive: true });
    spy();
    pick(fromHash() || walk, false);
  })();
})();
