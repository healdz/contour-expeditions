"""Trip sheet text for the three Anillo de Picos loops (Picos de Europa, Spain). DRAFT for the owner's review.
Shared by content_picos_lakes.py, content_picos_vindio.py and content_picos_grand.py, which call build().

Distances and heights come from picos/route-<loop>.json (picos/route_picos.py: OpenStreetMap trails, Copernicus heights).
Walking times allow for rough ground and are longer than the plain walking formula on the limestone days.
The grades (T3, T4) are the ones OpenStreetMap gives each path; nobody from Contour has checked them on the ground yet."""
import json
import os

from content import SUPPORT_PHONE, EMERGENCY_PHONE, SUPPORT_EMAIL, PLACEHOLDER  # noqa: F401  (shared contact details)

HERE = os.path.dirname(os.path.abspath(__file__))
STOPS_DIR = os.path.join(HERE, "..", "..", "app", "src", "data", "stops")
LC, VRD, ARIO, VBN, URR = "Lagos de Covadonga", "Refugio de Vegarredonda", "Refugio de Vega de Ario", "Refugio de Vegabaño", "Refugio de Vega de Urriellu"
POINTS = {  # passes and villages marked on the map (lat, lon), as in picos/route_picos.py
    "Vega Huerta": (43.19187, -4.96068), "Collado del Burro": (43.17754, -4.96294), "Posada de Valdeón": (43.15247, -4.92058),
    "Collado de Pandébano": (43.23262, -4.78693), "Canal de Trea": (43.22782, -4.89491),
}
NIGHT = {VRD: "1,460 m", ARIO: "1,625 m", VBN: "approx. 1,320 m", URR: "1,953 m", "Caín": "approx. 460 m", "Bulnes": "approx. 650 m", "Poncebos": "approx. 220 m"}
# Notable stops: kind, name, lat, lon, text. Keyed by the day's content.
STOP = {
    "enol": ("sight", "Lago Enol", 43.2716, -4.9925, "The larger of the two glacial lakes of Covadonga, with the first view of the peaks behind. Go early: the lakeshore is busy by late morning."),
    "ordiales": ("sight", "Mirador de Ordiales", 43.22429, -5.01204, "A balcony at 1,750 m with a drop of nearly 1,000 m to the Angón valley. Pedro Pidal, who helped create Spain's first national park here, is buried beside the viewpoint. Keep back from the edge."),
    "ercina": ("sight", "Lago de la Ercina", 43.2685, -4.9800, "The shallow lake below the last descent, with cows on the shore and the peaks behind. A good place to take your boots off; there's no swimming in the lakes, which are protected."),
    "jultayu": ("sight", "Jultayu viewpoint (side trip)", 43.22698, -4.91954, "From Refugio de Vega de Ario, a marked path climbs to the Jultayu (1,939 m), almost 1,500 m straight above Caín and the Cares Gorge. Approx. 5.5 km and +500 m there and back, approx. 2 hours. Only in clear weather."),
    "huerta": ("sight", "Vega Huerta", 43.19187, -4.96068, "A high green hollow beneath the huge south face of Peña Santa de Castilla (2,596 m), with a spring nearby and a tiny unstaffed shelter for emergencies."),
    "posada": ("food", "Lunch in Posada de Valdeón", 43.15147, -4.91896, "The main village of the valley, with bars, a small shop and shady squares. Valdeón is known for its strong blue cheese."),
    "cares": ("sight", "Cares Gorge path", 43.2494, -4.8793, "A path cut into the cliffs to serve a hydroelectric canal, high above the river between the Western and Central Massifs. There are no railings for most of the way: walk on the inside and give others room to pass."),
    "bolin": ("sight", "Puente Bolín", 43.22722, -4.89469, "A footbridge across the deepest part of the Cares Gorge, close to where the Canal de Trea begins."),
    "bulnes": ("food", "Lunch in Bulnes", 43.2352, -4.8197, "A stone village that no road reaches, only the old mule track and an underground funicular. There are several places to eat by the stream."),
    "naranjo": ("sight", "Naranjo de Bulnes view", 43.2035, -4.8205, "From the refuge terrace, the 500 m west face of the Picu Urriellu (2,518 m) fills the sky. It turns orange at sunset, which gives the peak its Spanish name."),
    "terenosa": ("sight", "La Terenosa", 43.22709, -4.79278, "Shepherds' huts and a small refuge on the pastures above Pandébano, with the first full view of the Naranjo de Bulnes."),
}

# --- the days, shared between loops: title, time, sections, stops
START = dict(
    title="Covadonga Lakes to Refugio de Vegarredonda", time="5–6 h", stops=["enol", "ordiales"],
    sections=[
        ("The route", [
            "From the bus stop at Buferrera, walk past Lago Enol (approx. 1,070 m) and follow the track across the pastures to Pandecarmen. The path then climbs steadily through beech trees and open meadows with shepherds' huts to Refugio de Vegarredonda (1,460 m).",
            "Leave what you don't need at the refuge and carry on up the marked path to the Mirador de Ordiales (1,750 m), approx. 3.5 km further. The ground falls away for nearly 1,000 m at your feet. Return the same way for dinner.",
        ]),
        ("Terrain", ["Farm track, then a clear mountain path. Nothing exposed on the way, but the viewpoint itself is on the edge of a cliff."]),
        ("Short of time", ["Skip the Mirador de Ordiales: the walk to the refuge is then approx. 8 km and 2.5–3 hours."]),
        ("Food and water", ["There are cafés near the lakes. Carry 1.5 litres of water, and fill up at the refuge before Ordiales."]),
    ])
TO_ARIO = dict(
    title="Refugio de Vegarredonda to Refugio de Vega de Ario", time="5–6 h", stops=[],
    sections=[
        ("The route", [
            "Retrace yesterday's path down through the meadows to the pastures above Lago Enol, then turn east on the trail that rises past the Lago de la Ercina side of the massif.",
            "The path climbs through grassy hollows and pale limestone, past shepherds' huts, to the open pastures of Vega de Ario. Refugio de Vega de Ario (1,625 m) looks straight across the Cares Gorge to the Central Massif.",
        ]),
        ("Terrain", ["Tracks and clear mountain paths, rockier towards the end. In mist the limestone plateau is confusing, so follow the paint marks and cairns and check the route on your phone."]),
        ("Don't take the direct route", ["Maps show a shorter, direct line of approx. 7–8 km across the massif. It is rough, hard to see and partly graded alpine. Stay on the route shown here."]),
        ("Food and water", ["Order a packed lunch at Refugio de Vegarredonda the evening before. Carry 2 litres of water; the limestone is dry."]),
    ])
END = dict(
    title="Refugio de Vega de Ario to the Covadonga Lakes", time="2.5–3 h", stops=["jultayu", "ercina"],
    sections=[
        ("The route", [
            "With clear skies, start with the side trip up the Jultayu (1,939 m) for the best view down into the Cares Gorge: approx. 5.5 km and +500 m there and back, approx. 2 hours extra.",
            "Then follow the path north-west across the limestone and down through the pastures to the Lago de la Ercina. A short, easy walk brings you back to Buferrera and the bus to Cangas de Onís.",
        ]),
        ("Terrain", ["Clear mountain path, downhill most of the way, stony in places and slippery when wet. The Jultayu path is steeper and rockier, with big drops near the top."]),
        ("Finishing up", ["Check the time of the last bus down to Cangas de Onís before you leave the refuge."]),
    ])
HIGH = dict(
    title="Refugio de Vegarredonda to Refugio de Vegabaño", time="8–9 h", stops=["huerta"],
    sections=[
        ("The route", [
            "The big day, across the wild heart of the Western Massif. From the refuge, climb south into the limestone and cross a series of high passes and stony hollows to Vega Huerta (approx. 2,000 m), a green basin beneath the south face of Peña Santa de Castilla.",
            "Climb again to the Collado del Burro (2,133 m), the highest point of the loop, beside the Altos de la Canal. A steep, loose descent brings you to the El Frade shelter, and an easier path leads through pastures and old oak and beech woods to Refugio de Vegabaño in its meadow.",
        ]),
        ("Terrain", ["The hardest ground of the trip. Most of the day is graded demanding (T3), with approx. 2 km around the Collado del Burro graded alpine (T4): steep, loose and partly pathless. There is one short, easy scramble where you need your hands. You need a steady head for heights and to be confident following a GPS track."]),
        ("When not to go", ["Don't set out in mist, rain or thunderstorms, or if snow lies on the passes. There is no easy way off between Vegarredonda and El Frade. Ask the refuge staff the evening before and call us if it looks doubtful: we'll help you change the plan, for example by taking a taxi round to the Valdeón valley."]),
        ("Food and water", ["Order a packed lunch the evening before and leave by 7:30 am. Carry 2–3 litres: there is almost no water on the way, and the spring at Vega Huerta can be hard to find."]),
    ])
VALLEY = dict(
    title="Refugio de Vegabaño to Caín", time="6–7 h", stops=["posada"],
    sections=[
        ("The route", [
            "An easier, greener day. A forest path climbs gently over a wooded shoulder (approx. 1,550 m) and drops into the Valdeón valley. Tracks lead past Soto de Valdeón to Posada de Valdeón, a good stop for lunch.",
            "Follow the old track down the valley below Cordiñanes, then a path beside the river through the woods of Corona. The last 2.5 km are on the narrow valley road into Caín (approx. 460 m), at the head of the Cares Gorge. Tonight is a guesthouse, with a real bed and a shower.",
        ]),
        ("Terrain", ["Good paths and farm tracks, and two stretches of quiet road (approx. 4 km in all). Long, with almost 1,300 m of descent. Walk facing the traffic on the road."]),
        ("Food and water", ["Buy supplies in Posada de Valdeón: there is very little in Caín. Dinner in Caín is not included."]),
    ])
TREA_TERRAIN = ("The Canal de Trea is graded alpine (T4): very steep, stony and loose, with approx. 1,150 m of ascent in 4 km and a few places where you use your hands. "
                "Good footing and a head for heights are essential. Don't attempt it in rain or when the rock is wet, and don't descend it.")
TREA = dict(
    title="Caín to Refugio de Vega de Ario by the Canal de Trea", time="5–6 h", stops=["bolin"],
    sections=[
        ("The route", [
            "Walk into the Cares Gorge through the tunnels below the Caín dam, on the path cut into the cliff. After approx. 2 km, just after Puente Bolín, the Canal de Trea turns off to the left.",
            "The path climbs straight up this steep gully in the gorge wall, through trees and then over rock and grass, to the pastures of Vega de Ario. It's hard work and very beautiful. Refugio de Vega de Ario (1,625 m) sits just above.",
        ]),
        ("Terrain", [TREA_TERRAIN]),
        ("Easier option", ["The Canal de Culiembro, approx. 2.5 km further along the gorge, also climbs to Vega de Ario. It is longer (approx. 9.5 km for the day) but on an easier path (mostly T2, a short part T3)."]),
        ("Food and water", ["Buy lunch in Caín before you leave. Start early to climb in the shade, with 2–3 litres of water each: there is none on the way."]),
    ])
CARES = dict(
    title="Caín to Bulnes through the Cares Gorge", time="5–6 h", stops=["cares"],
    sections=[
        ("The route", [
            "Today you walk the whole Cares Gorge. From Caín the path runs through short tunnels and along a ledge high above the river, almost level for 8 km, then crosses the shoulder of Los Collados (approx. 510 m) and drops to the road at Poncebos.",
            "Cross the bridge and climb the old mule track through the Canal del Texu to Bulnes (approx. 650 m), a village that no road reaches. Tired legs can take the underground funicular from Poncebos instead (not included).",
        ]),
        ("Terrain", ["A wide, clear path, but with long drops and no railing for most of the way. Stones can fall, especially in rain and wind. The climb to Bulnes is a steep, well-made path."]),
        ("Timing", ["Start by 8 am: the gorge is the busiest walk in the Picos, and day visitors come in from Poncebos from mid-morning."]),
        ("Food and water", ["Carry 1.5–2 litres and lunch from Caín. There is a café at Poncebos and places to eat in Bulnes. Dinner in Bulnes is not included."]),
    ])
URRIELLU = dict(
    title="Bulnes to Refugio de Vega de Urriellu", time="5–6 h", stops=["terenosa", "naranjo"],
    sections=[
        ("The route", [
            "Climb from Bulnes through woods and meadows to the Collado de Pandébano (1,219 m). The broad path continues past the shepherds' huts of La Terenosa and traverses high above the valley, with the Naranjo de Bulnes growing ahead of you.",
            "A last set of zigzags leads to Refugio de Vega de Urriellu (1,953 m), right at the foot of the 500 m west face. Watch the climbers from the terrace before dinner.",
        ]),
        ("Terrain", ["Clear, well-used mountain paths (T2), steep at the start and the end. Snow can lie near the refuge into June."]),
        ("Don't take the direct route", ["A shorter path climbs from Bulnes by Camburero. It is much steeper and rougher. Keep to the Pandébano path."]),
        ("Food and water", ["Carry 2 litres and a packed lunch from Bulnes."]),
    ])
DOWN = dict(
    title="Refugio de Vega de Urriellu to Poncebos", time="4.5–5.5 h", stops=["bulnes"],
    sections=[
        ("The route", [
            "Enjoy the morning light below the Naranjo, then go back the way you came: down to La Terenosa and the Collado de Pandébano, and through the meadows to Bulnes, in time for lunch.",
            "From Bulnes, follow the mule track down the Canal del Texu to Poncebos (approx. 220 m) and your guesthouse. The funicular from Bulnes saves your knees the last 400 m (not included).",
        ]),
        ("Terrain", ["Clear paths, but 1,800 m of descent: use poles and take your time."]),
        ("Food and water", ["Lunch in Bulnes. Buy or order food for tomorrow this evening: there is no shop on tomorrow's route. Dinner in Poncebos is not included."]),
    ])
BACK_UP = dict(
    title="Poncebos to Refugio de Vega de Ario by the Canal de Trea", time="7–8 h", stops=["bolin"],
    sections=[
        ("The route", [
            "Back into the Cares Gorge, this time from the north and in the quiet of the early morning. Climb to Los Collados and follow the ledge path for approx. 8 km to the foot of the Canal de Trea, just before Puente Bolín.",
            "Turn right and climb the steep gully through the gorge wall to the pastures of Vega de Ario and the refuge (1,625 m).",
        ]),
        ("Terrain", ["The gorge path is clear but has long drops and no railing. " + TREA_TERRAIN]),
        ("Easier option", ["The Canal de Culiembro leaves the gorge approx. 2.5 km before the Canal de Trea and also climbs to Vega de Ario. It is shorter today (approx. 11 km) and on an easier path (mostly T2, a short part T3). We recommend it if the rock is wet or you're tired."]),
        ("Food and water", ["Start by 7:30 am with lunch and 3 litres of water: there is none on the climb."]),
    ])
LOOPS = {
    "lakes": dict(days=[START, TO_ARIO, END], name="Covadonga Lakes Loop", price="$695", difficulty="Moderate to challenging (3 of 5): rocky mountain paths, patchy waymarks, no climbing",
                  lead="Three days in the Western Massif of the Picos de Europa, from the glacial lakes of Covadonga to a cliff-top balcony and the high pastures above the Cares Gorge.",
                  high="Refugio de Vega de Ario approach, approx. 1,700 m (Mirador de Ordiales 1,750 m; optional Jultayu 1,939 m)", season="Mid-June to the end of September"),
    "vindio": dict(days=[START, HIGH, VALLEY, TREA, END], name="Vindio Ring", price="$1,150", difficulty="Challenging (4 of 5): long days on rough limestone, two sections graded alpine (T4), short easy scrambling",
                   lead="The classic circuit of the Western Massif: high limestone passes, a green valley, and a steep climb out of the Cares Gorge.",
                   high="Collado del Burro, 2,133 m", season="Mid-June to the end of September; the high passes are best from July"),
    "grand": dict(days=[START, HIGH, VALLEY, CARES, URRIELLU, DOWN, BACK_UP, END], name="Grand Ring", price="$1,950", difficulty="Challenging (4 of 5): eight days in a row, two sections graded alpine (T4), short easy scrambling",
                  lead="A full week around the Western and Central Massifs: the high passes, the whole Cares Gorge, the village of Bulnes and a night below the Naranjo de Bulnes.",
                  high="Collado del Burro, 2,133 m", season="Late June to mid-September"),
}
HUTS = {VRD, ARIO, VBN, URR}


def _near(v, step):
    return int(round(v / step) * step)


def _km(v):
    r = round(v * 2) / 2
    return f"{int(r)}" if r == int(r) else f"{r:.1f}"


def build(loop):
    """Everything the trip sheet, GPX and app tools read from a content module, for one loop."""
    L = LOOPS[loop]
    route_file = os.path.join(HERE, "picos", f"route-{loop}.json")
    route = json.load(open(route_file, encoding="utf-8"))
    slug = f"picos-de-europa-{loop}"
    nd = len(route)
    nights = [r["names"][-1] for r in route[:-1]]
    refuges = list(dict.fromkeys(n for n in nights if n in HUTS))
    houses = [n for n in nights if n not in HUTS]
    up, down, km = (sum(r[k] for r in route) for k in ("ascent_filtered", "down_filtered", "km"))
    days, rows, stops = [], [], []
    for i, (d, r) in enumerate(zip(L["days"], route), 1):
        dist_, a, b = _km(r["km"]) + " km", f"+{_near(r['ascent_filtered'], 50):,} m", f"−{_near(r['down_filtered'], 50):,} m"
        end = r["names"][-1]
        kind = end if end in HUTS else f"Guesthouse in {end}"
        last = ("Finish", "Lagos de Covadonga, approx. 1,035 m") if i == nd else ("Overnight", f"{kind}, {NIGHT[end]}")
        days.append({"n": i, "title": d["title"], "stats": [("Distance", dist_), ("Ascent", a), ("Descent", b), ("Walking time", d["time"]), last], "sections": d["sections"]})
        rows.append((str(i), " → ".join(r["names"]), dist_, f"{a[:-2]} / {b}", d["time"], "—" if i == nd else f"{kind}\n{NIGHT[end]}"))
        for k in d["stops"]:
            kd, name, la, lo, text = STOP[k]
            best, at, s = 1e9, 0, 0.0
            prev = None
            for c in r["coords"]:
                if prev:
                    s += (((c[0] - prev[0]) * 111) ** 2 + ((c[1] - prev[1]) * 81) ** 2) ** .5
                prev = c
                q = ((c[0] - la) * 111) ** 2 + ((c[1] - lo) * 81) ** 2
                if q < best - 1e-5:
                    best, at = q, s
            stops.append({"day": i, "kind": kd, "name": name, "lat": la, "lon": lo, "km": round(at, 1), "text": text})
    total_up, total_down = _near(up, 100), _near(down, 100)
    rows.append(("", "Total", f"Approx. {round(km)} km", f"+{total_up:,} / −{total_down:,} m", "", f"{nd - 1} nights"))
    stay = f"{len([n for n in nights if n in HUTS])} nights in mountain refuges with half board (dinner and breakfast): " + ", ".join(refuges)
    if houses:
        stay += f"; {len(houses)} night{'s' if len(houses) > 1 else ''} in {'village guesthouses' if len(houses) > 1 else 'a village guesthouse'} ({', '.join(houses)}), dinner not included"
    hard = loop != "lakes"
    packing_lunch = ["Lunch for Day 1 — buy it in Cangas de Onís before you take the bus",
                     "Lunches on the trail — order a packed lunch at the refuge the evening before"]
    if hard:
        packing_lunch.append("Lunch after a guesthouse night — buy it in the village the evening before")
    packing_lunch.append(f"Trail snacks for {nd} days — bars, nuts, chocolate; half board covers dinner and breakfast only")
    out = dict(
        SLUG=slug, TITLE=f"Anillo de Picos: {L['name'].replace('Covadonga ', '')}",
        SUBTITLE=f"Refuge to Refuge in the Picos de Europa  ·  {nd} Days / {nd - 1} Nights from Lagos de Covadonga",
        APP_SUBTITLE=f"{nd}-Day Loop in the Picos de Europa", HEADER="CONTOUR EXPEDITIONS  ·  ANILLO DE PICOS TRIP SHEET",
        DOC=os.environ.get("CE_DOC", f"/tmp/ce-doc-picos-{loop}"), ROUTE_FILE=route_file, LEAD=L["lead"],
        BEFORE_TITLE="Before: Cangas de Onís and Covadonga", AFTER_TITLE="After: Asturias and Cantabria",
        PROFILE_NOTE="Elevation profile. All days use the same scale.",
        MAP_CREDIT="Map © OpenStreetMap contributors; elevation: Copernicus DEM; map style: Contour Expeditions.",
        STOPS=stops, DAYS=days, OVERVIEW_ROWS=rows,
        GPX_NAME=f"Anillo de Picos: {L['name']}", GPX_LOOP=True, GPX_PASSES={}, GPX_EXTRA=POINTS if hard else {},
        GPX_DESC=(f"Contour Expeditions, Anillo de Picos: {L['name']} ({nd} days / {nd - 1} nights). Support: {SUPPORT_PHONE}. "
                  "Emergency: call 112 first. Route is a planning guide: always follow the marked trail and local conditions."),
        GPX_START=("Start and finish: Lagos de Covadonga", "Buferrera, where the bus from Cangas de Onís stops. The loop starts and ends here."),
        GLANCE=[
            ("Trip style", "Self-guided refuge-to-refuge trek"), ("Duration", f"{nd} days / {nd - 1} nights"),
            ("Start / finish", "Lagos de Covadonga (Buferrera bus stop), reached by bus from Cangas de Onís"),
            ("Distance", f"Approx. {round(km)} km ({round(km / 1.609)} miles)"), ("Total ascent / descent", f"Approx. {total_up:,} m up / {total_down:,} m down"),
            ("Highest point", L["high"]), ("Difficulty", L["difficulty"]), ("Season", L["season"]), ("Accommodation", stay),
            ("Group size", "2–6 people recommended"), ("Bookings", "Every night is booked for you by Contour Expeditions; confirmations are sent before you travel"),
            ("Support", "General support " + SUPPORT_PHONE + "  ·  24/7 emergency line " + EMERGENCY_PHONE),
        ],
        GETTING=[
            ("Arriving in Spain", ["Fly into Asturias (OVD), Santander (SDR) or Bilbao (BIO). Buses run from Oviedo to Cangas de Onís in approx. 1.5 hours; from Santander and Bilbao, change on the way or rent a car."]),
            ("To the start: Lagos de Covadonga", [
                "Spend the night before in Cangas de Onís and leave your bags at the hotel. In summer, buses run from Cangas de Onís and the Covadonga car parks up to the lakes.",
                "The road to the lakes is closed to private cars during the day in summer, so plan on the bus. Get off at Buferrera, the last stop, where the walk starts. Check the times and buy tickets ahead for busy weekends.",
            ]),
            ("From the finish", ["The loop ends where it began. Take the bus from Buferrera back to Cangas de Onís, and check the time of the last one before you set off that morning."]),
            ("Luggage", ["Carry only what you need on the trail. Leave the rest at your hotel in Cangas de Onís and collect it after the trek."]),
            ("Tickets", ["The bus between Cangas de Onís and the lakes is not included" + (", and neither is the Bulnes funicular" if loop == "grand" else "") + ". All times are approximate. Check current timetables before you travel."]),
        ],
        PACKING=[
            ("Lunch and snacks for each day", packing_lunch),
            ("Refuge essentials", [
                "Sleeping bag liner (silk or cotton) — needed in the refuges; blankets are provided", "Earplugs and eye mask — expect shared bunk rooms, snoring and early risers", "Headlamp",
                "Small quick-dry towel and minimal toiletries (hot showers, where there are any, can cost a little extra)",
                "Euros in cash — for drinks, packed lunches and showers; not every refuge takes cards", "Hut shoes — bring flip-flops, light slippers or a spare pair of shoes; boots stay at the entrance"]),
            ("Clothing", ["Waterproof jacket with hood", "Waterproof overtrousers", "Insulated jacket (down or synthetic)", "Fleece or midlayer", "2 hiking tops (merino or synthetic)",
                          "Hiking trousers or shorts, plus leggings", "Warm hat and sun hat", "Light gloves", "2–3 pairs of hiking socks", "Underwear", "Light change of clothes for the evenings"]),
            ("Footwear", ["Broken-in hiking boots with very good grip — the limestone is sharp, and slippery when wet", "Gaiters (early season or after fresh snow)"]),
            ("Gear", ["Backpack, 30–40 litres, with a rain cover or liner", "Trekking poles"]
             + (["Helmet — recommended for the Canal de Trea and the Cares Gorge, where stones can fall"] if hard else [])
             + ["Microspikes (June or after fresh snow — we'll advise)", f"Water bottles or bladder, {'3' if hard else '2'} litres total — the limestone is dry", "Sunglasses (category 3–4)", "Sunscreen (SPF 50) and lip balm",
                "Phone with offline maps and the GPX route loaded, plus a paper hiking map as backup"]),
            ("Health and safety", ["First aid kit: blister care, painkillers, personal medication", "Emergency blanket and whistle", "Fully charged phone and a power bank", "Travel insurance details, including mountain rescue cover"]),
            ("Documents and money", ["Passport or ID", "Booking confirmations (we'll send these)", "Credit card and euros"]),
            ("Optional", ["Binoculars for chamois and griffon vultures", "Camera", "A book or cards for evenings in the refuge"]),
        ],
        BEFORE=[
            ("Cangas de Onís", "The gateway town, with a famous humpbacked 'Roman' bridge, good food shops and cider bars. Spend the night before your trek here."),
            ("Covadonga", "The pink basilica and the cave chapel above a waterfall are on the way to the lakes, and well worth an hour."),
            ("Train for it", "In the weeks before you travel, build up to back-to-back days of " + ("7–8 hours' hiking with 1,200 m" if hard else "5–6 hours' hiking with 800 m") + " of ascent, carrying your loaded pack."),
        ],
        AFTER=[
            ("The coast", "Ribadesella and Llanes have sandy beaches and old harbours, less than an hour from Cangas de Onís."),
            ("The River Sella", "Rent a canoe in Arriondas and paddle the easy stretch down towards Ribadesella."),
            ("Oviedo", "Finish with a night in the old town of Oviedo, with its early medieval churches and streets of cider houses."),
            ("Eat like a local", "Fabada (bean and sausage stew), cachopo, Cabrales and Valdeón blue cheese, rice pudding, and natural cider poured from a height."),
        ],
        SAFETY=[
            ("Emergency numbers", "In a mountain emergency anywhere in Spain, call 112 first (the single emergency number for ambulance, mountain rescue and police). Then call the Contour Expeditions 24/7 emergency line on " + EMERGENCY_PHONE + " (call or WhatsApp)."),
            ("Phone signal", "There is little or no signal in the gorges and in much of the high limestone. Tell the refuge staff where you're heading each morning, and keep your phone charged."),
            ("Contacting Contour Expeditions", "For questions before or during your trip (bookings, changes, travel), call general support on " + SUPPORT_PHONE + " or email " + SUPPORT_EMAIL + ". Keep the emergency line for urgent problems on the trek, such as an injury, a missed refuge or a route closure."),
            ("Mist", "Cloud rolls in from the Atlantic quickly and can stay all day. On the limestone it hides the path within minutes. Check the forecast with the refuge staff each morning, follow the route on your phone, and turn back early rather than guess."),
        ] + ([("The hard sections", "The route includes ground graded alpine (T4): the area around the Collado del Burro on Day 2, and the Canal de Trea on Day " + ("4" if loop == "vindio" else "7") + ". Both need dry rock and clear weather. Call us if conditions look doubtful, and we'll help you change the plan.")] if hard else []) + [
            ("Snow", "Snow can linger on the high passes into June, and sometimes July. We check conditions before you depart and will tell you whether microspikes are needed."),
            ("Refuge etiquette", "Arrive by approx. 6 pm. Boots off at the door; change into your own hut shoes. Sleeping is in shared bunk rooms, so keep noise and headlamp use to a minimum after lights out. Carry out all your rubbish."),
            ("Trail markings", "Main paths have paint marks and signposts, but marks are patchy on the high limestone, where small stone cairns show the way. Always follow the GPX route on your phone as well."),
            ("In the national park", "Camping, fires, drones and swimming in the lakes are not allowed. Keep away from cattle with calves and from the large sheepdogs that guard the flocks."),
        ],
        CONTACT=[
            ("General support", SUPPORT_PHONE + "  ·  " + SUPPORT_EMAIL), ("Emergency line, 24/7", EMERGENCY_PHONE + " (call or WhatsApp). Urgent problems on the trek only."), ("Website", "contour-expeditions.com"),
        ],
        DISCLAIMER="Distances, heights and walking times are approximate and assume fit hikers without long breaks. Conditions in the mountains change; always check the weather and trail conditions and follow local signage.",
        EMERGENCY={"rescue": "112", "rescueName": "Emergency and mountain rescue (Spain)", "europe": "112"},
    )
    return out
