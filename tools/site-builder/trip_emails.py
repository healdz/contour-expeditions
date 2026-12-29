"""What the guest emails and the bookings Sheet need to know about each trip (owner, 2026-12-29).

build.py publishes this as assets/data/trips.json. The two Google scripts (tools/booking-email and
tools/trip-confirmation-email) read that file from the live website, so a new name, price, hut or trip sheet
here reaches the emails and the Sheet without anyone touching Google.

The key is the trip's ID: the same value as in trips.py, payments.py and the booking links. NEVER change or reuse an ID:
bookings already made are found by it. Names can change freely. Keep a trip here while anyone still has a booking on it.

Every trip that guests can book needs an entry (the build stops if a trip in payments.py has none). Fields:
- name:   in the emails and the Sheet's Trip list. {option} is the option's current name in trips.py.
- short:  in subject lines, such as "Via Alpina".
- code:   two letters that start the guest's app code. Different for every trip.
- sheet:  the trip sheet PDF in tools/trip-sheets/output/.
- huts:   "We aim to confirm ... within 3 business days".
- meals:  the Meals line.
- nights: where guests sleep, one per night, in order.
- facts:  extra lines under Reservation Details. Must match the trip sheet.
Days come from trips.py; the price and deposit from payments.py (or trips.py for trips booked by request).
The emails say "Trek" and "We book your huts": check that wording before adding a trip that isn't a hut trek.
"""

EMAILS = {
    "swiss-via-alpina": {
        "name": "Swiss Via Alpina, {option}", "short": "Via Alpina",
        "code": "VA", "sheet": "Via Alpina Trip Sheet.pdf",
        "huts": "all three mountain huts", "meals": "Dinner and breakfast at all three mountain huts",
        "nights": ["Rotstockhütte", "Gspaltenhornhütte", "Blüemlisalphütte"],
        "facts": [
            ["Start", "Lauterbrunnen, Switzerland. We recommend spending the night before nearby."],
            ["Finish", "Kandersteg, Switzerland"],
            ["Walking", "Approx. 39 km (24 miles) over 4 days"],
            ["Airports", "Zurich (ZRH) or Geneva (GVA)"],
        ],
    },
    "dolomites-hut-to-hut-vajolet": {
        "name": "{option}, Hut to Hut", "short": "{option}",
        "code": "VT", "sheet": "Vajolet Towers 4-Day Loop Trip Sheet.pdf",
        "huts": "all three rifugios", "meals": "Dinner and breakfast at all three rifugios",
        "nights": ["Rifugio Roda di Vael", "Rifugio Vajolet", "Rifugio Antermoia"],
        "facts": [
            ["Start", "Vigo di Fassa, Italy. We recommend spending the night before here."],
            ["Finish", "Mazzin, a 10-minute bus ride from Vigo di Fassa"],
            ["Walking", "Approx. 25 km (15.5 miles) over 4 days"],
            ["Airports", "Venice (VCE), Verona (VRN), Innsbruck (INN) or Munich (MUC)"],
        ],
    },
}


def trip_list(trips, payments, option_name, usd, sheets_dir, before):
    """The contents of trips.json. Stops the build when something is missing, so the emails never read a broken list.
    before: the trips in the file as it was, to catch an ID that disappears."""
    import os
    out, problems = {}, []
    for t in trips:
        for v in t.get("variants") or [None]:
            tid = v["value"] if v else t["slug"]
            m = EMAILS.get(tid)
            if not m:
                continue
            tv, pay = {**t, **(v or {})}, payments.get(tid)
            price, deposit = usd(tv["price"]), usd(tv["deposit"])
            if pay and (pay["price"], pay["deposit"]) != (price, deposit):
                problems.append(f"{tid}: the price or deposit in payments.py doesn't match trips.py")
            option = option_name(t, v).strip() if v else t["name"]
            out[tid] = {**m, "name": m["name"].format(option=option), "short": m["short"].format(option=option),
                        "days": len(m["nights"]) + 1, "price": price, "deposit": deposit}
            nights = tv.get("nights")
            if nights is not None and nights != len(m["nights"]):
                problems.append(f"{tid}: {len(m['nights'])} nights here, {nights} in trips.py")
            if not os.path.exists(os.path.join(sheets_dir, m["sheet"])):
                problems.append(f"{tid}: no trip sheet called {m['sheet']}")
            if not all(m[k] for k in ("name", "short", "code", "sheet", "huts", "meals", "nights", "facts")):
                problems.append(f"{tid}: a field is empty")
    problems += [f"{x}: guests can pay for it, but it isn't in trip_emails.py" for x in payments if x not in EMAILS]
    problems += [f"{x}: this ID isn't in trips.py. Has it been renamed? IDs must stay the same" for x in EMAILS if x not in out]
    problems += [f"{x}: was in trips.json and is gone. Bookings may still need it (see trip_emails.py)" for x in before if x not in out]
    for field in ("name", "code"):
        if len({x[field] for x in out.values()}) != len(out):
            problems.append(f"two trips have the same {field}")
    if problems:
        raise SystemExit("trip_emails.py: " + "; ".join(problems))
    return {"about": "Read by Contour's guest emails. Made by tools/site-builder/trip_emails.py: edit it there.", "trips": out}
