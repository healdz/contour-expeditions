"""Trip sheet and app text for the Fishermen's Trail (Rota Vicentina, Portugal). DRAFT for the owner's review.
Shared by content_fishermens_<version>.py, which call build(<version>).

Inn to inn: private rooms in guesthouses with breakfast, bags moved by van, private airport transfers. Days are numbered
as on the website: Day 1 is the airport transfer to the first village, so the first walking day is Day 2 (Day 2 on the
full trail is Porto Covo to Milfontes). Distances and heights come from fishermens/route-<version>.json
(fishermens/route_fishermens.py). Nobody from Contour has walked it yet.

VERSIONS sets which walking days each version has (owner, 2026-12-22): Alentejo Coast, Milfontes to Odeceixe (5 days);
Algarve Coast, Aljezur to Lagos (8 days); Full Trail, Porto Covo to Lagos (13 days). DAYS is keyed by the full trail's
day numbers; a shorter walk numbers its days from 2 again."""
import json
import os

from content import SUPPORT_PHONE, EMERGENCY_PHONE, SUPPORT_EMAIL, PLACEHOLDER  # noqa: F401  (shared contact details)

HERE = os.path.dirname(os.path.abspath(__file__))

# Notable stops: kind, name, lat, lon, text.
STOP = {
    "pessegueiro": ("sight", "Ilha do Pessegueiro", 37.8330, -8.7920, "A small island just offshore with the ruins of a 16th-century fort, and a second fort on the mainland opposite. A good first rest on the beach."),
    "milfontes": ("food", "Vila Nova de Milfontes", 37.7240, -8.7830, "The town at the mouth of the Mira river, with the most restaurants on the Alentejo coast. Try grilled fish or a seafood rice by the river."),
    "sardao": ("sight", "Storks at Cabo Sardão", 37.5975, -8.8155, "White storks nest on the sea stacks below the lighthouse, the only place in the world where they nest on sea cliffs. Watch from the path; don't go near the edge. Nesting is from February to July."),
    "lapa": ("food", "Lapa de Pombas", 37.6342, -8.8096, "A tiny fishing harbour cut into the cliffs, with a café above it in season. A good coffee stop early in the day."),
    "azenha": ("food", "Lunch at Azenha do Mar", 37.4657, -8.7955, "A cove with a little fishing harbour and a well-known seafood restaurant: the only lunch stop of the day."),
    "odeceixe": ("swim", "Odeceixe beach", 37.4410, -8.7980, "Where the Seixe river meets the sea: swim in the calm river on the inside of the bend if the Atlantic is rough."),
    "arrifana": ("sight", "Arrifana fortress", 37.2945, -8.8700, "The ruined 17th-century fort on the headland above Arrifana beach, with a view along the whole surf coast."),
    "bordeira": ("sight", "Pontal da Carrapateira (detour)", 37.1950, -8.9150, "An optional cliff-top loop around the headland west of Carrapateira, with the dunes of Bordeira beach on one side and the surf of Amado on the other. The marked trail doesn't go round it: allow approx. 1–1.5 hours extra."),
    "vicente": ("sight", "Cabo de São Vicente", 37.0230, -8.9960, "The southwest tip of mainland Europe, 75 m above the sea, with a lighthouse and stalls selling coffee and the 'last sausage before America'. Windy and busy at sunset."),
    "sagres": ("sight", "Sagres fortress", 37.0010, -8.9480, "The great walled fortress on the Sagres headland, linked to Prince Henry the Navigator. Allow an hour (entry fee, not included)."),
    "zavial": ("swim", "Praia do Zavial", 37.0463, -8.8722, "A sheltered cove on the south coast, warmer and calmer than the west. Seasonal café."),
    "burgau": ("food", "Lunch in Burgau", 37.0720, -8.7740, "A fishing village tumbling down to its beach, with several cafés and restaurants."),
    "rocha": ("sight", "Rocha Negra", 37.0856, -8.7141, "The dark volcanic headland above Praia da Luz, the last climb of the trail, with Lagos bay ahead."),
}
NIGHT = {"Porto Covo": "Porto Covo", "Vila Nova de Milfontes": "Vila Nova de Milfontes", "Almograve": "Almograve", "Zambujeira do Mar": "Zambujeira do Mar",
         "Odeceixe": "Odeceixe", "Aljezur": "Aljezur", "Praia da Arrifana": "Arrifana", "Carrapateira": "Carrapateira", "Vila do Bispo": "Vila do Bispo",
         "Sagres": "Sagres", "Salema": "Salema", "Lagos": "Lagos"}
SAND = "Long stretches of soft sand are tiring: shorten your step and keep a steady pace. Gaiters help keep sand out of your shoes."
# Walking days, by website day number: title, walking time, stops, sections.
DAYS = {
    2: dict(title="Porto Covo to Vila Nova de Milfontes", time="5–6 h", stops=["pessegueiro", "milfontes"], sections=[
        ("The route", ["Leave Porto Covo along the cliff path south, past a string of small coves to the beach opposite the Ilha do Pessegueiro and its fort.",
                       "The trail then follows sandy tracks along the low cliffs and dunes, with long stretches beside the beach at Praia do Malhão, to the Mira river and Vila Nova de Milfontes."]),
        ("Terrain", ["Sandy tracks and paths, almost flat. " + SAND]),
        ("Food and water", ["No shops or cafés between Porto Covo and Milfontes outside summer: buy lunch in Porto Covo and carry 1.5 litres of water."])]),
    3: dict(title="Vila Nova de Milfontes to Almograve", time="4–5 h", stops=[], sections=[
        ("The route", ["Cross the Mira by the road bridge just upstream of town (or by the small seasonal ferry, if it's running). The trail turns back to the sea and follows dunes and dark schist cliffs south.",
                       "The last part runs above a series of coves to Almograve, a quiet village above its beach. A shorter day, with time for a swim."]),
        ("Terrain", ["Sandy tracks, a short stretch of road over the bridge, and paths along the cliff edge. Keep back from the edge, which can be undercut."]),
        ("Food and water", ["Buy lunch in Milfontes. Carry 1.5 litres of water."])]),
    4: dict(title="Almograve to Zambujeira do Mar", time="6–7 h", stops=["lapa", "sardao"], sections=[
        ("The route", ["The finest day of the Alentejo coast: past the fishing harbour of Lapa de Pombas, the trail follows the cliff edge to the lighthouse at Cabo Sardão, where white storks nest on the sea stacks.",
                       "Beyond the cape, a long, wild stretch of cliffs and coves leads to Zambujeira do Mar, perched above its beach."]),
        ("Terrain", ["Sandy paths along the cliff top, with some deep sand. Long and exposed to sun and wind."]),
        ("Food and water", ["Carry lunch from Almograve and 2 litres of water; Cabo Sardão has a café in the village just inland."])]),
    5: dict(title="Zambujeira do Mar to Odeceixe", time="5–6 h", stops=["azenha", "odeceixe"], sections=[
        ("The route", ["South past the little fishing port of Entrada da Barca and along the cliffs to the cove at Azenha do Mar, the lunch stop.",
                       "The trail then leaves the coast and follows the Seixe river valley to Odeceixe, the first village in the Algarve. Odeceixe beach is a short walk or taxi from the village."]),
        ("Terrain", ["Cliff paths and sandy tracks, then farm tracks and quiet lanes along the river."]),
        ("Food and water", ["Lunch at Azenha do Mar. Carry 1.5 litres of water."])]),
    6: dict(title="Odeceixe to Aljezur", time="6–7 h", stops=[], sections=[
        ("The route", ["Climb out of the Seixe valley to the coast at Odeceixe beach, then follow the cliffs past Ponta da Atalaia and the beaches below Rogil.",
                       "From Rogil the trail turns inland on sandy tracks through the pines to Aljezur, a white town below the ruins of a Moorish castle."]),
        ("Terrain", ["Sandy tracks, some deep. A few short climbs in and out of valleys."]),
        ("Food and water", ["Cafés in Rogil, approx. 15 km into the day. Carry 2 litres of water."])]),
    7: dict(title="Aljezur to Praia da Arrifana", time="5–6 h", stops=["arrifana"], sections=[
        ("The route", ["Walk back to the sea along the river to the beach at Monte Clérigo, then follow high cliffs south to Arrifana.",
                       "Arrifana is a surf beach below a ruined fortress, with a tiny fishing harbour at the far end."]),
        ("Terrain", ["Sandy paths with climbs and descents on the cliffs. Exposed in strong wind."]),
        ("Food and water", ["Cafés at Monte Clérigo in season. Carry 2 litres of water."])]),
    8: dict(title="Praia da Arrifana to Carrapateira", time="5–6 h", stops=[], sections=[
        ("The route", ["The wildest stretch of the trail: empty cliffs, pine woods and sandy tracks with almost no buildings, past the beaches of Vale Figueiras.",
                       "Just before Carrapateira the trail crosses the Bordeira river behind the great beach of Bordeira, then climbs to the village."]),
        ("Crossing the Bordeira river", ["After rain or at high tide the river can be too deep to wade. Don't try to cross if it's above your knees or flowing fast: follow the road round to Carrapateira instead (it adds approx. 2 km). Ask at your guesthouse in Arrifana the evening before, or call us."]),
        ("Terrain", ["Sandy tracks, a few steep descents to river mouths and back up. Little shade."]),
        ("Food and water", ["No cafés on the way: buy lunch in Arrifana the day before and carry 2.5 litres of water."])]),
    9: dict(title="Carrapateira to Vila do Bispo", time="4–5 h", stops=["bordeira"], sections=[
        ("The route", ["From Carrapateira the trail heads south to the surf beach at Praia do Amado. With time and energy, first walk the optional loop around the Pontal headland west of the village (approx. 1–1.5 hours extra; the marked trail doesn't go round it).",
                       "From Amado, climb onto the high plateau and cross open heath to Vila do Bispo, a farming town above the coast."]),
        ("Terrain", ["Cliff paths, then farm tracks across the plateau. One steady climb from Amado."]),
        ("Food and water", ["Cafés at Praia do Amado in season. Carry 1.5 litres of water."])]),
    10: dict(title="Vila do Bispo to Sagres via Cape St. Vincent", time="5–6 h", stops=["vicente", "sagres"], sections=[
        ("The route", ["Drop back to the coast and follow the high, flat cliffs south to Cabo de São Vicente, the southwest tip of mainland Europe.",
                       "Turn east along the cliffs to Sagres and its fortress on the next headland."]),
        ("Terrain", ["Rocky, open paths along cliffs up to 75 m high. Very windy at times: keep well back from the edge."]),
        ("Food and water", ["Stalls and a café at the cape. Carry 1.5 litres of water."])]),
    11: dict(title="Sagres to Salema", time="5–6 h", stops=["zavial"], sections=[
        ("The route", ["Onto the gentler south coast: past the beach at Martinhal and along the cliffs to the sheltered coves of Ingrina and Zavial.",
                       "The trail climbs over the headlands and drops into the fishing village of Salema."]),
        ("Terrain", ["Cliff paths with several steep climbs and descents between coves. Warmer and more sheltered than the west coast."]),
        ("Food and water", ["Seasonal cafés at Ingrina and Zavial. Carry 2 litres of water."])]),
    12: dict(title="Salema to Lagos", time="6–7 h", stops=["burgau", "rocha"], sections=[
        ("The route", ["Past the ruined fort at Almádena to the village of Burgau, then on to Praia da Luz.",
                       "The last climb crosses the dark headland of Rocha Negra, and the trail runs along the cliffs and beaches into the old town of Lagos. Celebrate with dinner by the harbour."]),
        ("Terrain", ["Cliff paths with ups and downs, then town streets into Lagos."]),
        ("Food and water", ["Lunch in Burgau or Luz. Carry 1.5 litres of water."])]),
}
VERSIONS = {
    "alentejo": dict(days=[3, 4, 5], transfer="approx. 2 hours from Lisbon, 2.5 from Faro", name="Alentejo Coast", price="$875", difficulty="Moderate (2 of 5): 15–22 km a day on sand and cliff paths, little climbing",
                     lead="The classic Alentejo stretch of the Fishermen's Trail: dunes, dark cliffs, the storks of Cabo Sardão and the fishing coves on the way to Odeceixe."),
    "algarve": dict(days=[7, 8, 9, 10, 11, 12], transfer="approx. 1.5 hours from Faro, 3 from Lisbon", name="Algarve Coast", price="$1,295", difficulty="Moderate to challenging (3 of 5): 15–23 km a day, with climbs in and out of coves",
                    lead="The wild west coast of the Algarve, Cape St. Vincent at the tip of Europe, and the sheltered south coast to Lagos."),
    "full": dict(days=list(range(2, 13)), transfer="approx. 2 hours from Lisbon, 2.5 from Faro", name="Full Trail", price="$1,850", difficulty="Moderate to challenging (3 of 5): long days in a row on sand and cliff paths, no climbing or exposure",
                 lead="The whole Fishermen's Trail: the Alentejo cliffs, the wild west coast of the Algarve, Cape St. Vincent and the sheltered south coast to Lagos."),
}


PHOTO = {"alentejo": "portugal-fishermens-trail-long-beach.jpg", "algarve": "portugal-fishermens-trail-long-beach.jpg", "full": "portugal-fishermens-trail-cliffs-surf.jpg"}  # cover photos (Unsplash, as on the website; the beach is the owner's choice for both shorter walks)


def _km(v):
    r = round(v * 2) / 2
    return f"{int(r)}" if r == int(r) else f"{r:.1f}"


def _near(v, step):
    return int(round(v / step) * step)


def build(key):
    """Everything the trip sheet, GPX and app tools read from a content module, for one version."""
    V = VERSIONS[key]
    route_file = os.path.join(HERE, "fishermens", f"route-{key}.json")
    route = json.load(open(route_file, encoding="utf-8"))  # days numbered from 2, in the order of V["days"]
    first, last = route[0]["names"][0], route[-1]["names"][-1]
    nw = len(route)
    total = nw + 2  # arrival day and transfer day
    km = sum(r["km"] for r in route)
    up, down = (sum(r[k] for r in route) for k in ("ascent_filtered", "down_filtered"))
    days, stops = [], []
    rows = [("1", f"Airport → {first} (private transfer)", "—", "—", "", f"Guesthouse in {NIGHT[first]}")]
    for r in route:
        n, d = r["day"], DAYS[V["days"][r["day"] - 2]]
        end = r["names"][-1]
        dist_, a, b = _km(r["km"]) + " km", f"+{_near(r['ascent_filtered'], 10):,} m", f"−{_near(r['down_filtered'], 10):,} m"
        days.append({"n": n, "title": d["title"], "stats": [("Distance", dist_), ("Ascent", a), ("Descent", b), ("Walking time", d["time"]),
                                                            ("Overnight", f"Guesthouse in {NIGHT[end]}, breakfast included")], "sections": d["sections"]})
        rows.append((str(n), " → ".join(r["names"]), dist_, f"{a[:-2]} / {b}", d["time"], f"Guesthouse in {NIGHT[end]}"))
        for k in d["stops"]:
            kd, name, la, lo, text = STOP[k]
            best, at, s, prev = 1e9, 0, 0.0, None
            for c in r["coords"]:
                if prev:
                    s += (((c[0] - prev[0]) * 111) ** 2 + ((c[1] - prev[1]) * 88) ** 2) ** .5
                prev = c
                q = ((c[0] - la) * 111) ** 2 + ((c[1] - lo) * 88) ** 2
                if q < best - 1e-5:
                    best, at = q, s
            stops.append({"day": n, "kind": kd, "name": name, "lat": la, "lon": lo, "km": round(at, 1), "text": text})
    rows.append((str(total), f"{last} → airport (private transfer)", "—", "—", "", "—"))
    rows.append(("", "Total walking", f"Approx. {round(km)} km", f"+{_near(up, 50):,} / −{_near(down, 50):,} m", "", f"{total - 1} nights"))
    # The Word and PDF trip sheet's sections (make_docx.py, make_pdf.py): same order as the other trips.
    sections = [("summary", "Trip Summary"), ("map", "Full Route Map"), ("before-after", "Before and After Your Walk"), ("getting", "Transfers and Bags"),
                ("packing", "Packing List"), ("safety", "Safety on the Trail"), ("days", "Day-by-Day Itinerary")]

    def num(k):
        return next(i for i, (x, _) in enumerate(sections, 1) if x == k)
    hi = max(max(c[2] for c in r["coords"]) for r in route)
    return dict(
        COVER=os.path.abspath(os.path.join(HERE, "..", "..", "assets", "img", "photos", PHOTO[key])),
        COVER_H={"alentejo": None, "algarve": 3.0, "full": 2.2}[key],
        SECTIONS=sections, num=num, heading=lambda k: f"{num(k)}. {dict(sections)[k]}", TRIP_NOUN="walk", MAP_PORTRAIT=key != "full",
        CONFIRM_NOTE="Your GPX route file, guesthouse bookings and transfer times are sent separately.",
        # The QR code is a placeholder (owner, 2026-12-25): app-qr.png opens the app section of the website until the app can be downloaded.
        APP_NOTE=("Use the live map in our app",
                  "The maps in this trip sheet are here for planning and as a backup. For each day on the trail, we strongly recommend using the live map in the Contour Expeditions app: it shows where you are on the route, even without phone signal.",
                  PLACEHOLDER + " Scan to download the app. The final code will be added when the app launches."),
        MAP_LEGEND=("Red line: the route on marked trails. Red dots: overnight villages. White dots: places on the way. Black dots: start and finish. Red circles: notable stops."
                    + (" North half on the left, south half on the right." if key == "full" else "")),
        PACK_LEAD="Your main bag travels by van, so you only carry a day pack of 20–25 litres.",
        DAYS_NOTE=f"Day 1 (airport pickup) and Day {total} (transfer home) are travel days: see section {num('getting')}. Walking starts on Day 2.",
        SLUG=f"portugal-fishermens-trail-{key}", TITLE=f"Fishermen's Trail: {V['name']}",
        SUBTITLE=f"Inn to Inn on Portugal's Atlantic Coast  ·  {total} Days / {total - 1} Nights, {first} to {last}",
        APP_SUBTITLE=f"Inn to Inn, {first} to {last}", HEADER="CONTOUR EXPEDITIONS  ·  FISHERMEN'S TRAIL TRIP SHEET",
        DOC=os.environ.get("CE_DOC", f"/tmp/ce-doc-fishermens-{key}"), ROUTE_FILE=route_file, LEAD=V["lead"],
        BEFORE_TITLE="Before: Lisbon", AFTER_TITLE="After: The Algarve",
        PROFILE_NOTE="Elevation profile. All days use the same scale.",
        MAP_CREDIT="Map © OpenStreetMap contributors; elevation: Copernicus DEM; map style: Contour Expeditions.",
        STOPS=stops, DAYS=days, OVERVIEW_ROWS=rows,
        GPX_NAME=f"Fishermen's Trail: {first} to {last}", GPX_PASSES={}, GPX_EXTRA={},
        GPX_DESC=(f"Contour Expeditions, Fishermen's Trail: {V['name']} ({total} days / {total - 1} nights). Support: {SUPPORT_PHONE}. "
                  "Emergency: call 112 first. Route is a planning guide: always follow the blue-and-green trail markings and local conditions."),
        GPX_START=(f"Start: {first}", f"Start of Day {route[0]['day']}, the first walking day. Our driver brings you here from the airport on Day 1."),
        GLANCE=[
            ("Trip style", "Self-guided inn-to-inn coastal walk, bags moved for you"), ("Duration", f"{total} days / {total - 1} nights ({nw} walking days)"),
            ("Start / finish", f"Private transfer from Lisbon or Faro airport to {first}; from {last} back to the airport"),
            ("Distance", f"Approx. {round(km)} km ({round(km / 1.609)} miles) of walking"), ("Total ascent / descent", f"Approx. {_near(up, 50):,} m up / {_near(down, 50):,} m down"),
            ("Highest point", f"Approx. {_near(hi, 10)} m: sea cliffs, no mountains"), ("Difficulty", V["difficulty"]),
            ("Season", "March to June and September to November are best; July and August are hot and busy"),
            ("Accommodation", "Private rooms with their own bathroom in guesthouses and small hotels, breakfast included. Lunches and dinners are not included: every village has restaurants"),
            ("Luggage", "Moved to your next guesthouse every walking day"),
            ("Group size", "2–6 people recommended"), ("Bookings", "Every night, your bags and your transfers are booked by Contour Expeditions; confirmations are sent before you travel"),
            ("Support", "General support " + SUPPORT_PHONE + "  ·  24/7 emergency line " + EMERGENCY_PHONE),
        ],
        GETTING_LABEL="Transfers & bags", SAFETY_LABEL="Safety",
        GETTING=[
            ("Your airport pickup", [f"Your driver meets you at arrivals at Lisbon or Faro airport (or at your Lisbon hotel) and drives you to {first}: {V['transfer']}. Send us your flight details when you have them, and we'll confirm the meeting time."]),
            ("Your drop-off", [f"On the last morning, after breakfast, your driver collects you in {last} and takes you to Faro or Lisbon airport, or to a hotel in Lisbon or the Algarve. Book flights that leave after early afternoon if you fly from Lisbon."]),
            ("Your bags", ["Your luggage is moved to your next guesthouse every walking day and is waiting when you arrive. We'll send you the details before you travel."]),
            ("Day pack", ["You carry only what you need for the day: water, lunch, a layer, sun protection and your phone."]),
        ],
        PACKING=[
            ("Each day", ["Lunch — buy it in the village before you set off; many stretches have no cafés", "Water, 1.5–2.5 litres — little shade and few taps on the trail", "Trail snacks"]),
            ("Clothing", ["Light windproof and waterproof jacket", "Fleece or light insulated jacket for windy cliff tops and evenings", "2–3 quick-dry walking tops", "Walking shorts or light trousers", "Sun hat with a strap (it's windy)", "Swimwear", "Clothes for the evenings"]),
            ("Footwear", ["Light walking shoes or trail runners with good grip, broken in", "Sandals or comfortable shoes for the evenings", "Good walking socks, 3–4 pairs"]),
            ("Gear", ["Day pack, 20–25 litres", "Trekking poles (optional; " + ("handy in soft sand" if key == "alentejo" else "useful on the steep descents of the Algarve days") + ")", "Sunglasses", "Sunscreen (SPF 50) and lip balm", "Phone with the app and offline map, plus a power bank"]),
            ("Health and safety", ["Blister care — sand and heat make blisters more likely", "Painkillers and personal medication", "Travel insurance details"]),
            ("Documents and money", ["Passport", "Booking confirmations (we'll send these)", "Credit card and some euros in cash for small cafés"]),
        ],
        BEFORE=[
            ("Lisbon", "If you have time, spend a day or two in Lisbon before your pickup: the Alfama, Belém and a tram ride up to the castle."),
            ("Train for it", f"Build up to back-to-back days of 5–6 hours' walking, ideally on sand or soft ground. This walk has {nw} walking days in a row."),
        ],
        AFTER=[
            ("The Algarve", ("Carry on south to Lagos" if key == "alentejo" else "Stay on in Lagos") + " for its beaches, boat trips to the Ponta da Piedade grottoes and kayaking along the cliffs."),
            ("Eat like a local", "Grilled sardines and sea bream, cataplana (seafood stew), percebes (goose barnacles), and pastéis de nata with your coffee."),
        ],
        SAFETY=[
            ("Emergency numbers", "In any emergency in Portugal, call 112 first. Then call the Contour Expeditions 24/7 emergency line on " + EMERGENCY_PHONE + " (call or WhatsApp)."),
            ("Cliff edges", "The cliffs are high, crumbly and often undercut. Stay on the path, keep well back from the edge, especially in wind, and never stand on overhangs for photos."),
            ("Sun and heat", "There is very little shade. Start early, cover up, drink more than you think, and avoid walking through the middle of hot days in summer."),
            ("The sea", "Atlantic waves and currents are strong. Swim only at beaches with lifeguards in season, and never alone. Don't walk around headlands at the foot of the cliffs: the tide can cut you off."),
            ("Trail markings", "The Fishermen's Trail is marked with blue-and-green paint stripes and wooden posts. A red-and-white mark is the inland Historical Way. Follow the route in the app as well."),
            ("Contacting Contour Expeditions", "For questions before or during your trip (bookings, bags, transfers), call general support on " + SUPPORT_PHONE + " or email " + SUPPORT_EMAIL + "."),
            ("Nature park", "The whole coast is a nature park. Keep to the trail to protect the dunes and nesting birds, take your rubbish with you, and don't disturb the storks."),
        ],
        CONTACT=[
            ("General support", SUPPORT_PHONE + "  ·  " + SUPPORT_EMAIL), ("Emergency line, 24/7", EMERGENCY_PHONE + " (call or WhatsApp). Urgent problems on the trail only."), ("Website", "contour-expeditions.com"), ("Instagram", "@contourexpeditions"),
        ],
        DISCLAIMER="Distances, heights and walking times are approximate. Paths along the cliffs can move as the coast erodes; always follow the current waymarks and local signs.",
        EMERGENCY={"rescue": "112", "rescueName": "Emergency (Portugal)", "europe": "112"},
    )
