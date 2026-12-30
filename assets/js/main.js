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

  /* ---------- Waitlist form (owner, 2026-12-29) ----------
     The page is about the trip in ?trip=, and follows the trip select. Dates start in the first season that isn't on sale. */
  var waitForm = document.getElementById("waitlist-form-el");
  if (waitForm) (function () {
    var trips = JSON.parse(document.getElementById("waitlist-trips").textContent);
    var one = function (q) { return document.querySelector(q); };
    var date1 = one("#f-date1"), date2 = one("#f-date2");
    var tomorrow = new Date(Date.now() + 864e5), pad = function (n) { return ("0" + n).slice(-2); };
    tomorrow = tomorrow.getFullYear() + "-" + pad(tomorrow.getMonth() + 1) + "-" + pad(tomorrow.getDate());
    var season = function (t) { return t.year + " (" + t.when.charAt(0).toLowerCase() + t.when.slice(1) + ")"; };
    var fixMonth = function (x) { return x.replace(/\b(january|february|march|april|may|june|july|august|september|october|november|december)\b/g, function (m) { return m.charAt(0).toUpperCase() + m.slice(1); }); };
    var sync = function () {
      var t = trips[tripField.value], from = t && t.from > tomorrow ? t.from : tomorrow;
      var full = t ? t.name + (t.label ? ", " + t.label.replace(" · ", ", ") : "") : "";
      date1.min = date2.min = from;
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
      var d = date1.value && new Date(date1.value + "T00:00:00").toLocaleDateString("en-US", { month: "long", day: "numeric", year: "numeric" });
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
      if (src && photoIndex(src) === -1) photos.push({ src: src, alt: alt, link: el.parentNode.querySelector("figcaption a") });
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
    if (photos.length < 2) {
      box.querySelector(".lb-prev").hidden = true;
      box.querySelector(".lb-next").hidden = true;
    }

    var showPhoto = function (i) {
      current = (i + photos.length) % photos.length;
      boxImg.src = photos[current].src;
      boxImg.alt = photos[current].alt;
      boxCaption.hidden = !photos[current].link;
      boxCaption.textContent = "";
      if (photos[current].link) boxCaption.appendChild(photos[current].link.cloneNode(true));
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
      one(".tl-ask").href = root + "enquire?" + q + "#enquiry-form";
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

  /* ---------- Trip search: how words are matched (home page and trip catalog) ---------- */
  var SKIP = /^(a|an|and|the|in|on|of|to|for|with|trips?|tours?|holidays?|vacations?|trails?|routes?|adventures?|expeditions?)$/;
  // Lower case, no accents, "self-guided" is "unguided", and "5 days" or "5-day" is one word: "5day".
  function words(s) {
    return s.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f'’]/g, "").replace(/self[\s-]*guided/g, "unguided")
      // Lengths and prices as the catalog's filters write them are one word too: "2to4day", "under1000", "2000up".
      .replace(/\$?(\d+),(\d{3})\b/g, "$1$2").replace(/(\d+)\s*(?:to|-|–)\s*\$?(\d+)/g, "$1to$2").replace(/\bunder \$?(\d+)/g, "under$1")
      .replace(/(\d+)(?:[\s-]*days?)? or more\b/g, "$1up").replace(/(\d+)[\s-]*(day|night)s?\b/g, "$1$2").split(/[^a-z0-9]+/).filter(Boolean);
  }
  // The words that count in what someone typed.
  function searchFor(text) { return words(text).filter(function (w) { return !SKIP.test(w); }); }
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
  function hit(q, list, loose) {
    return list.some(function (w) {
      if (/^\d/.test(q)) return w === q || w === q + "day";
      if (w.indexOf(q) === 0 || (w.length > 3 && q.indexOf(w) === 0 && q.length - w.length < 4)) return true;
      return loose && q.length > 3 && !/\d/.test(q) && typos(q, w) <= (q.length > 7 ? 2 : 1);
    });
  }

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

    var trips = [];
    form.querySelectorAll("li").forEach(function (li) {
      var item = { li: li, words: words(li.getAttribute("data-words")) };
      if (li.hasAttribute("data-version")) trips[trips.length - 1].versions.push(item);
      else { item.versions = []; trips.push(item); }
    });

    // A trip that fits as a whole is one row. If only some of its versions fit, those are the rows.
    function find(q, loose) {
      var out = [];
      trips.forEach(function (t) {
        if (!q.length && t.li.getAttribute("data-trip") === "custom") return; // the full list already ends with a link to it
        function fits(list) { return q.every(function (w) { return hit(w, list, loose); }); }
        if (fits(t.words)) { out.push(t.li); return; }
        var some = t.versions.filter(function (v) { return fits(t.words.concat(v.words)); });
        if (some.length && some.length === t.versions.length) out.push(t.li);
        else some.forEach(function (v) { out.push(v.li); });
      });
      return out;
    }
    function update() {
      var q = searchFor(input.value);
      var found = find(q, false);
      if (!found.length) found = find(q, true);
      form.querySelectorAll("li").forEach(function (li) { li.hidden = found.indexOf(li) < 0; });
      count.textContent = !q.length ? "All our trips" : found.length ? found.length + (found.length === 1 ? " match" : " matches")
        : "We don't have a trip that matches “" + input.value.trim() + "” yet.";
      box.scrollTop = 0;
      // After "#", so what people type never reaches a server.
      all.href = catalog + (q.length ? "#q=" + encodeURIComponent(input.value.trim()) : "");
      all.textContent = q.length && !found.length ? "See all the trips we have →" : "Search and filter in our full trip catalog →";
      return q.length ? found : [];
    }
    // Did they type the name of this trip, not just where it is or what you do there?
    function named(li, q) {
      function typed(w) { return q.some(function (x) { return hit(x, [w], true); }); }
      return li.getAttribute("data-trip") === "custom" || words(li.getAttribute("data-names")).some(typed)
        || searchFor(li.querySelector("strong").textContent).every(typed);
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
      var found = update(), q = searchFor(input.value);
      if (found.length === 1 && named(found[0], q)) { close(); found[0].querySelector("a").click(); return; }
      if (q.length) { all.click(); return; } // a place, activity or length, or nothing fits: the catalog shows the trips and says so (owner, 2026-12-29)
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

  /* ---------- Trip catalog (owner, 2026-12-29) ----------
     Search and filters. Each trip is a card with one row per option (version); only the options that fit are shown.
     The choices are kept in the address after "#", so Back works and a filtered list can be shared. */
  (function () {
    var form = document.querySelector(".cat-side");
    if (!form) return;
    var data = JSON.parse(document.getElementById("catalog-data").textContent);
    var main = document.querySelector(".cat-main"), list = main.querySelector(".cat-list"), none = main.querySelector(".cat-none"), top = document.querySelector(".cat-none-top");
    var count = main.querySelector(".cat-count"), chips = main.querySelector(".cat-chips"), sort = main.querySelector(".cat-sort");
    var search = document.getElementById("cat-q"), toggle = form.querySelector(".cat-toggle"), panel = form.querySelector(".cat-filters");
    var showBtn = form.querySelector(".cat-show"), hint = form.querySelector(".cat-hint");
    var from = form.elements.from, to = form.elements.to, group = form.elements.group;
    var BOXES = ["price", "length", "type", "country", "level", "style", "sleep"], LINES = ["from", "to", "group"];
    var asked = ""; // the search in use: the text when Search was last pressed or typing paused

    data.trips.forEach(function (t, i) {
      t.el = list.children[i]; t.order = i; t.w = words(t.words);
      t.options.forEach(function (o, k) { o.el = t.el.querySelectorAll(".cat-opts > li")[k]; o.w = t.w.concat(words(o.words)); });
    });
    var options = [].concat.apply([], data.trips.map(function (t) { return t.options.map(function (o) { o.trip = t; return o; }); }));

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
      country: function (o, v) { return o.trip.countries.indexOf(v) >= 0; },
      style: function (o, v) { return o.trip.style === v; },
      length: function (o, v) { return within(o.days, data.lengths[v]); },
      price: function (o, v) { return within(o.price, data.prices[v]); },
      level: function (o, v) { return o.level === +v; },
      type: function (o, v) { return o.types.indexOf(v) >= 0; },
      sleep: function (o, v) { return o.sleep.indexOf(v) >= 0; }
    };
    function searched() {
      var q = searchFor(asked);
      if (!q.length) return options;
      function fits(loose) { return options.filter(function (o) { return q.every(function (w) { return hit(w, o.w, loose); }); }); }
      var out = fits(false);
      return out.length ? out : fits(true);
    }
    function tripsIn(opts) { return data.trips.filter(function (t) { return opts.some(function (o) { return o.trip === t; }); }); }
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

      var base = searched(), missed = !base.length; // a search that finds nothing shows every trip, with a message on top
      if (missed) base = options;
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
        t.rank = Math.min.apply(null, t.options.filter(function (o) { return !o.el.hidden; }).map(function (o) { return sort.value ? o[sort.value] : 0; }));
      });
      var order = data.trips.slice().sort(function (a, b) { return a.rank === b.rank ? a.order - b.order : a.rank - b.rank; });
      if (order.some(function (t, i) { return list.children[i] !== t.el; })) order.forEach(function (t) { list.appendChild(t.el); });

      count.textContent = trips.length ? plural(trips.length, "trip") + ", " + plural(show.length, "option") : "No trips";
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
      var matched = !missed && searchFor(asked).length > 0 && trips.length > 0;
      top.hidden = !missed && !matched;
      none.hidden = trips.length > 0;
      if (matched) message(top, "Our Trips That Match Your Search", "Please see the trips below that match your search for “" + asked + "”. Don't see exactly what you're looking for? We help clients plan customized trips all over the world. Please ", " and we can help build your dream expedition.");
      else message(top, "Sorry, That Trip's Not On Our Map Yet", "Your search for “" + asked + "” didn't match any of our existing trips. If you have something in mind, please ", " and we'd love to help you build your dream trip. Otherwise, please see our catalog of trips below:");
      message(none, "No Trips Match Your Filters", "Try removing a filter to see more trips. If we don't have the trip you want, please ", " and we'd love to help you plan it.");
    }
    function message(box, title, before, after) {
      box.textContent = "";
      if (box.hidden) return;
      var text = document.createElement("div"), h = document.createElement("h2"), p = document.createElement("p"), btn = link("customize", "Customize Your Adventure →");
      h.textContent = title;
      p.append(before, link("contact", "reach out"), after);
      btn.className = "btn";
      text.append(h, p);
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
    toggle.addEventListener("click", function () { openPanel(toggle.getAttribute("aria-expanded") !== "true"); });
    showBtn.addEventListener("click", function () { openPanel(false); main.scrollIntoView(); count.focus({ preventScroll: true }); });
    // Emptying the box (or its ×) brings every trip back straight away; a new search waits for Search or Enter.
    search.addEventListener("input", function () { if (!search.value.trim() && asked) { asked = ""; changed(); } });
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      asked = search.value.trim(); changed();
      if (window.innerWidth <= 900) { openPanel(false); search.blur(); }
      if (!top.hidden) { top.scrollIntoView(); top.focus({ preventScroll: true }); }
      else if (window.innerWidth <= 900) main.scrollIntoView();
    });
    window.addEventListener("hashchange", function () { if (window.location.hash.indexOf("=") > 0 || !window.location.hash) restore(); });
    restore();
  })();
})();
