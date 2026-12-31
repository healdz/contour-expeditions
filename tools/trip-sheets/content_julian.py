"""Trip sheet and app text for the Julian Alps treks (Triglav National Park, Slovenia). DRAFT for the owner's review.
Shared by content_julian_<trek>.py, which call build(<trek>). Only the Triglav Summit trek (6 days) so far (owner,
2026-12-22: start with the longer route). Distances and heights come from julian/route-<trek>.json
(julian/route_julian.py: OpenStreetMap trails, Copernicus heights). Nobody from Contour has walked it yet."""
import json
import os

from content import SUPPORT_PHONE, EMERGENCY_PHONE, SUPPORT_EMAIL, PLACEHOLDER  # noqa: F401  (shared contact details)

HERE = os.path.dirname(os.path.abspath(__file__))
HUTS = {"Vodnikov dom": "Vodnikov dom na Velem polju, 1,817 m", "Dom Planika": "Dom Planika pod Triglavom, 2,401 m",
        "Tržaška koča na Doliču": "Tržaška koča na Doliču, 2,151 m", "Koča pri Triglavskih jezerih": "Koča pri Triglavskih jezerih, 1,685 m",
        "Dom na Komni": "Dom na Komni, 1,520 m"}
# Notable stops: kind, name, lat, lon, text.
STOP = {
    "voje": ("sight", "Mostnica gorge", 46.29277, 13.88891, "Just above Stara Fužina the Mostnica stream has cut a narrow gorge with clear green pools and a natural stone arch. A short, worthwhile look before the long climb (small entry fee in summer)."),
    "velopolje": ("sight", "Velo polje (side trip)", 46.35759, 13.85404, "A wide high pasture with shepherds' huts, a short walk down from Vodnikov dom, with the south face of Triglav filling the view. Cows and their bells for company."),
    "aljaz": ("sight", "Aljaž tower on Triglav", 46.37830, 13.83658, "The little metal shelter on the summit of Triglav (2,864 m), put up in 1895 by the priest Jakob Aljaž, who bought the summit for one florin. Slovenians say you're only truly Slovenian once you've stood here."),
    "hribarice": ("sight", "Hribarice plateau", 46.35507, 13.81590, "A bare, white limestone plateau at approx. 2,350 m, cracked into grooves and sinkholes. In mist it's easy to lose the way: follow the red-and-white marks closely."),
    "dvojno": ("swim", "Dvojno jezero", 46.31720, 13.77840, "The 'Double Lake' beside the hut, the largest of the Seven Triglav Lakes. Swimming isn't allowed (the park protects the lakes), but the shore is a lovely place to rest."),
    "komna": ("sight", "Komna plateau", 46.29517, 13.76741, "A wooded karst plateau that was a supply area behind the Isonzo front in the First World War. Old mule tracks, trenches and stone shelters are still easy to see."),
    "savica": ("sight", "Savica waterfall (side trip)", 46.29266, 13.79732, "Slovenia's most famous waterfall, a 78 m fall into a green pool. From the path down from Komna, a short side path with steps leads to the viewpoint (entry fee, not included)."),
}
DAYS = [
    dict(title="Lake Bohinj to Vodnikov dom", time="5–6 h", stops=["voje", "velopolje"], sections=[
        ("The route", ["From Stara Fužina, above the eastern end of Lake Bohinj, walk up the Voje valley beside the Mostnica stream, then climb through beech and spruce forest to the edge of the high pasture of Velo polje.",
                       "Vodnikov dom (1,817 m) sits on a shoulder above the pasture, right below the south face of Triglav."]),
        ("Terrain", ["Forest track, then a well-made mountain path, steady rather than steep. A long climb: approx. 1,300 m up."]),
        ("Food and water", ["Buy lunch in Bohinj before you start. There's water at the start and at the hut; carry 1.5–2 litres."])]),
    dict(title="Vodnikov dom to Dom Planika", time="2–2.5 h", stops=[], sections=[
        ("The route", ["A short, steep morning: the path climbs the stony slopes above Vodnikov dom to Dom Planika (2,401 m), the highest hut of the trek.",
                       "The afternoon is for resting and getting used to the height. Watch the evening light on Triglav and go to bed early: tomorrow starts before dawn."]),
        ("Terrain", ["Steep, rocky mountain path with a few short cabled sections. Snow can lie here into July."]),
        ("Food and water", ["Order lunch at the hut. Water is scarce at Planika: buy bottled water there and use it sparingly."])]),
    dict(title="Triglav at sunrise, then to Tržaška koča na Doliču", time="6–7 h", stops=["aljaz"], sections=[
        ("The route", ["Leave Planika before first light with a head torch. The route climbs straight up from the hut to the ridge at Mali Triglav, then follows the via ferrata along the exposed summit ridge to Triglav (2,864 m) and the Aljaž tower, in time for sunrise.",
                       "Come back down the same way to Planika for breakfast and your bags, then traverse below the south side of the mountain to Tržaška koča at the Dolič saddle (2,151 m)."]),
        ("Terrain", ["The summit route is a via ferrata: steel cables and pegs on an exposed ridge with big drops on both sides. Wear a harness, via ferrata lanyard and helmet, and clip in. You must be sure-footed and comfortable with heights. The traverse to Dolič is a rough mountain path with scree."]),
        ("When not to go", ["Don't climb in thunderstorms, rain, strong wind or when the cables are icy: lightning strikes the summit ridge often. If the weather is doubtful, skip the summit and walk straight to Dolič (approx. 2 hours). Ask the hut staff the evening before, and call us if you're unsure."]),
        ("Food and water", ["Breakfast at Planika after the summit. Carry 1.5 litres and snacks for the climb."])]),
    dict(title="Across Hribarice to the Triglav Lakes", time="3.5–4.5 h", stops=["hribarice", "dvojno"], sections=[
        ("The route", ["Climb gently from Dolič onto the white limestone plateau of Hribarice, the high point of the day, then descend into the Valley of the Seven Triglav Lakes.",
                       "Koča pri Triglavskih jezerih (1,685 m) stands beside Dvojno jezero, the largest lake."]),
        ("Terrain", ["Stony path across bare karst, with patches of old snow early in the season. In mist the marks are hard to follow: use the route in the app."]),
        ("Food and water", ["No water on the plateau: fill up at Dolič and carry 2 litres. Order a packed lunch the evening before."])]),
    dict(title="Triglav Lakes to Dom na Komni", time="3 h", stops=["komna"], sections=[
        ("The route", ["An easy day. Follow the valley past the lower lakes and the Black Lake (Črno jezero) junction, then cross the wooded Komna plateau to Dom na Komni (1,520 m).",
                       "Spend the afternoon on the hut terrace, or explore the First World War remains around the plateau."]),
        ("Terrain", ["Good mountain paths through larch and beech woods. Gentle."]),
        ("Food and water", ["Lunch at Komna. Water at both huts."])]),
    dict(title="Komna to Lake Bohinj", time="3–4 h", stops=["savica"], sections=[
        ("The route", ["Descend the old military mule track in dozens of zigzags to the Savica hut, with a short side path to the Savica waterfall.",
                       "Walk along the lake shore to Ribčev Laz at the eastern end of Lake Bohinj, where the trek ends. Swim in the lake to celebrate."]),
        ("Terrain", ["A well-made zigzag track, then a lakeside path. Approx. 1,000 m of descent: use poles and take it steady."]),
        ("Finishing up", ["The lakeside walk from the Savica hut to Ribčev Laz is approx. 4 km. Buses run along the lake between Ukanc, Ribčev Laz and Stara Fužina in summer if you'd rather ride it."])]),
]
TREKS = {
    "summit": dict(name="Triglav Summit", price="$1,095",
                   difficulty="Strenuous (5 of 5): long climbs, rough limestone paths and an exposed via ferrata to the summit",
                   lead="Six days hut to hut around Triglav, Slovenia's highest mountain, with a night at the highest hut, a sunrise climb of the summit, the Seven Triglav Lakes and the Komna plateau."),
}


def _km(v):
    r = round(v * 2) / 2
    return f"{int(r)}" if r == int(r) else f"{r:.1f}"


def _near(v, step):
    return int(round(v / step) * step)


def build(key):
    T = TREKS[key]
    route_file = os.path.join(HERE, "julian", f"route-{key}.json")
    route = json.load(open(route_file, encoding="utf-8"))
    nd = len(route)
    km = sum(r["km"] for r in route)
    up, down = (sum(r[k] for r in route) for k in ("ascent_filtered", "down_filtered"))
    days, rows, stops = [], [], []
    for i, (d, r) in enumerate(zip(DAYS, route), 1):
        end = r["names"][-1]
        dist_, a, b = _km(r["km"]) + " km", f"+{_near(r['ascent_filtered'], 50):,} m", f"−{_near(r['down_filtered'], 50):,} m"
        last = ("Finish", "Ribčev Laz, Lake Bohinj, approx. 530 m") if i == nd else ("Overnight", HUTS[end] + ", half board")
        days.append({"n": i, "title": d["title"], "stats": [("Distance", dist_), ("Ascent", a), ("Descent", b), ("Walking time", d["time"]), last], "sections": d["sections"]})
        rows.append((str(i), " → ".join(r["names"]), dist_, f"{a[:-2]} / {b}", d["time"], "—" if i == nd else HUTS[end].replace(", ", "\n")))
        for k in d["stops"]:
            kd, name, la, lo, text = STOP[k]
            best, at, s, prev = 1e9, 0, 0.0, None
            for c in r["coords"]:
                if prev:
                    s += (((c[0] - prev[0]) * 111) ** 2 + ((c[1] - prev[1]) * 77) ** 2) ** .5
                prev = c
                q = ((c[0] - la) * 111) ** 2 + ((c[1] - lo) * 77) ** 2
                if q < best - 1e-5:
                    best, at = q, s
            stops.append({"day": i, "kind": kd, "name": name, "lat": la, "lon": lo, "km": round(at, 1), "text": text})
    rows.append(("", "Total", f"Approx. {round(km)} km", f"+{_near(up, 100):,} / −{_near(down, 100):,} m", "", f"{nd - 1} nights"))
    return dict(
        SLUG=f"slovenia-julian-alps-{key}", TITLE=f"Julian Alps: {T['name']}",
        SUBTITLE=f"Hut to Hut in Triglav National Park  ·  {nd} Days / {nd - 1} Nights from Lake Bohinj",
        APP_SUBTITLE=f"{nd} Days Hut to Hut from Lake Bohinj", HEADER="CONTOUR EXPEDITIONS  ·  JULIAN ALPS TRIP SHEET",
        DOC=os.environ.get("CE_DOC", f"/tmp/ce-doc-julian-{key}"), ROUTE_FILE=route_file, LEAD=T["lead"],
        BEFORE_TITLE="Before: Lake Bohinj and Bled", AFTER_TITLE="After: Slovenia",
        PROFILE_NOTE="Elevation profile. All days use the same scale.",
        MAP_CREDIT="Map © OpenStreetMap contributors; elevation: Copernicus DEM; map style: Contour Expeditions.",
        STOPS=stops, DAYS=days, OVERVIEW_ROWS=rows,
        GPX_NAME=f"Julian Alps: {T['name']}", GPX_PASSES={3: "Triglav"}, GPX_EXTRA={},
        GPX_DESC=(f"Contour Expeditions, Julian Alps: {T['name']} ({nd} days / {nd - 1} nights). Support: {SUPPORT_PHONE}. "
                  "Emergency: call 112 first. Route is a planning guide: always follow the marked trail and local conditions."),
        GPX_START=("Start: Stara Fužina", "Village above the eastern end of Lake Bohinj, at the foot of the Voje valley."),
        GLANCE=[
            ("Trip style", "Self-guided hut-to-hut trek"), ("Duration", f"{nd} days / {nd - 1} nights"),
            ("Start / finish", "Stara Fužina / Ribčev Laz, both at the eastern end of Lake Bohinj"),
            ("Distance", f"Approx. {round(km)} km ({round(km / 1.609)} miles)"), ("Total ascent / descent", f"Approx. {_near(up, 100):,} m up / {_near(down, 100):,} m down"),
            ("Highest point", "Triglav, 2,864 m"), ("Difficulty", T["difficulty"]), ("Season", "July to mid-September, when every hut is open"),
            ("Accommodation", f"{nd - 1} nights in staffed mountain huts with half board (dinner and breakfast): " + ", ".join(h.split(",")[0] for h in HUTS.values())),
            ("Group size", "2–6 people recommended"), ("Bookings", "Every hut is booked for you by Contour Expeditions; confirmations are sent before you travel"),
            ("Support", "General support " + SUPPORT_PHONE + "  ·  24/7 emergency line " + EMERGENCY_PHONE),
        ],
        GETTING=[
            ("Arriving in Slovenia", ["Fly into Ljubljana (LJU). Buses run from Ljubljana to Bohinj (approx. 2 hours, via Bled); a taxi or transfer takes approx. 1 hour. Venice, Trieste and Klagenfurt are further options."]),
            ("To the start", ["Spend the night before in Bohinj. Stara Fužina is a 30-minute walk or short bus ride from Ribčev Laz."]),
            ("From the finish", ["The trek ends at Ribčev Laz, with buses back to Bled and Ljubljana."]),
            ("Luggage", ["No road reaches the huts, so you carry your own pack (aim for 8–10 kg). Leave the rest at your hotel in Bohinj."]),
        ],
        PACKING=[
            ("Lunch and snacks", ["Lunch for Day 1 — buy it in Bohinj", "Lunches on the trail — order a packed lunch at the hut the evening before, or eat at the huts",
                                  f"Trail snacks for {nd} days — half board covers dinner and breakfast only"]),
            ("Via ferrata kit (summit day)", ["Climbing harness", "Via ferrata lanyard (Y-shaped, with energy absorber)", "Climbing helmet", "Light gloves with grip", "We can arrange rental in Bohinj"]),
            ("Hut essentials", ["Sleeping bag liner — sleeping bags aren't allowed in the huts", "Earplugs and eye mask", "Head torch (essential for the pre-dawn start)",
                                "Small quick-dry towel and minimal toiletries (water is scarce at the high huts)", "Euros in cash — not every hut takes cards", "Hut shoes — flip-flops or light slippers"]),
            ("Clothing", ["Waterproof jacket with hood", "Waterproof overtrousers", "Insulated jacket (down or synthetic) — it's cold at the summit at dawn", "Fleece or midlayer", "2 hiking tops (merino or synthetic)",
                          "Hiking trousers", "Warm hat and sun hat", "Gloves", "2–3 pairs of hiking socks", "Underwear", "Light change of clothes for the huts"]),
            ("Footwear", ["Broken-in hiking boots with stiff soles and good grip", "Gaiters (early season)"]),
            ("Gear", ["Backpack, 30–40 litres, with a rain cover or liner", "Trekking poles", "Microspikes (early July or after fresh snow — we'll advise)", "Water bottles, 2 litres total",
                      "Sunglasses (category 3–4)", "Sunscreen (SPF 50) and lip balm", "Phone with the app and offline map, plus a power bank"]),
            ("Health and safety", ["First aid kit: blister care, painkillers, personal medication", "Emergency blanket and whistle", "Travel insurance with mountain rescue cover"]),
            ("Documents and money", ["Passport or ID", "Alpine Club membership card, if you have one (hut discounts)", "Booking confirmations (we'll send these)", "Credit card and euros"]),
        ],
        BEFORE=[
            ("Lake Bohinj", "Quieter than Bled, with clear water for swimming, the church of St John the Baptist on the lake shore and the Vogel cable car for a first view of Triglav."),
            ("Bled", "The lake with the island church and the castle on the cliff, 30 minutes away."),
            ("Train for it", "Build up to back-to-back days of 6 hours' hiking with 1,200 m of ascent, carrying your loaded pack. If you've never done a via ferrata, try one at home or book a partner guide for the summit day."),
        ],
        AFTER=[
            ("The Soča valley", "On the other side of the mountains: emerald river, rafting and the Isonzo front museum in Kobarid."),
            ("Ljubljana", "A small, friendly capital with a castle, a green riverbank and good food."),
            ("Eat like a local", "Jota (bean and sauerkraut stew), štruklji (rolled dumplings), Mohant cheese from Bohinj, and a slice of kremšnita (cream cake) in Bled."),
        ],
        SAFETY=[
            ("Emergency numbers", "In a mountain emergency in Slovenia, call 112 first (mountain rescue, ambulance and police). Then call the Contour Expeditions 24/7 emergency line on " + EMERGENCY_PHONE + " (call or WhatsApp)."),
            ("The summit", "The climb to Triglav is a via ferrata on an exposed ridge. Wear a harness, lanyard and helmet and stay clipped in. It is busy in summer: be patient on the cables, and watch for stones knocked down from above. If you're not confident, a partner guide can lead the summit day; ask us."),
            ("Thunderstorms", "Afternoon thunderstorms are common in summer and the summit ridge is often struck by lightning. Start early, be off the summit by mid-morning, and turn back at the first sign of a storm."),
            ("Phone signal", "Signal is patchy in the valleys and on the plateau. Tell the hut staff where you're heading each morning."),
            ("Contacting Contour Expeditions", "For questions before or during your trip (bookings, changes, travel), call general support on " + SUPPORT_PHONE + " or email " + SUPPORT_EMAIL + ". Keep the emergency line for urgent problems on the trek."),
            ("Snow", "Snow can linger on the high paths and the summit into July. We check conditions before you depart and will tell you whether microspikes are needed."),
            ("Hut etiquette", "Arrive by approx. 6 pm. Boots off at the door. Sleeping is in shared rooms or dorms; keep noise and head torch use down after lights out. Water is precious at the high huts. Carry out all your rubbish."),
            ("Trail markings", "Slovenian trails are marked with a red circle with a white centre (the Knafelc mark) and signposts. Always follow the route in the app as well."),
            ("In the national park", "Camping, fires, drones and swimming in the lakes are not allowed. Don't pick flowers, and keep to the paths."),
        ],
        CONTACT=[
            ("General support", SUPPORT_PHONE + "  ·  " + SUPPORT_EMAIL), ("Emergency line, 24/7", EMERGENCY_PHONE + " (call or WhatsApp). Urgent problems on the trek only."), ("Website", "contour-expeditions.com"), ("Instagram", "@contourexpeditions"),
        ],
        DISCLAIMER="Distances, heights and walking times are approximate and assume fit hikers without long breaks. Conditions in the mountains change; always check the weather and trail conditions and follow local signage.",
        EMERGENCY={"rescue": "112", "rescueName": "Emergency and mountain rescue (Slovenia)", "europe": "112"},
    )
