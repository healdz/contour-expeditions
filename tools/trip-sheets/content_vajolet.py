"""Trip sheet text for the Dolomites: Vajolet Towers (4 days / 3 nights, $850 pp for now). DRAFT for the owner's review.
Same shape as content.py; pick it with CE_CONTENT=content_vajolet.

Route (owner, 2026-12-18): a loop from Vigo di Fassa. Cable car to Ciampedie, walk to Rifugio Roda di Vael (night 1);
past the Christomannos eagle and the Kölner Hütte, over the Passo delle Coronelle to Rifugio Vajolet (night 2); over
Passo Principe and Passo d'Antermoia to Rifugio Antermoia (night 3); over Passo Dona down to Mazzin, then the local bus
back to Vigo di Fassa. Distances and heights come from vajolet/route.json (BRouter, OpenStreetMap trails, Copernicus
heights)."""
import json as _json
import os

from content import SUPPORT_PHONE, EMERGENCY_PHONE, SUPPORT_EMAIL, PLACEHOLDER  # noqa: F401  (shared contact details)

_HERE = os.path.dirname(os.path.abspath(__file__))
DOC = os.environ.get("CE_DOC", "/tmp/ce-doc-vajolet")  # working folder with map.jpg, daymap-N.jpg, profile-N.png
COVER = os.path.join(_HERE, "..", "..", "assets", "img", "photos", "dolomites-hut-to-hut-towers.jpg")
ROUTE_FILE = os.path.join(_HERE, "vajolet", "route.json")

TITLE = "Dolomites: Vajolet Towers"
SUBTITLE = "Hut to Hut in the Catinaccio  ·  A Four-Day Loop from Vigo di Fassa"
HEADER = "CONTOUR EXPEDITIONS  ·  DOLOMITES: VAJOLET TOWERS TRIP SHEET"
LEAD = ("Four days around the Catinaccio (Rosengarten), over four high passes and beneath the famous Vajolet Towers, "
        "with nights in three classic Dolomites rifugi and a short bus ride back to where you started.")
BEFORE_TITLE = "Before: Val di Fassa, Carezza and Bolzano"
AFTER_TITLE = "After: Val di Fassa and Beyond"
PROFILE_NOTE = "Elevation profile. All four days use the same scale."
MAP_CREDIT = "Map © OpenStreetMap contributors; elevation: Copernicus DEM; map style: Contour Expeditions."
STOPS = _json.load(open(os.path.join(_HERE, "..", "..", "app", "src", "data", "stops", "dolomites-hut-to-hut.json"), encoding="utf-8"))

LIFT_NOTE = "Black dashes: the cable car. "

# GPX file (make_gpx.py)
GPX_NAME = "Vajolet Towers: loop from Vigo di Fassa"
GPX_DESC = (f"Contour Expeditions, Dolomites: Vajolet Towers (4 days / 3 nights). Support: {SUPPORT_PHONE}. "
            "Emergency: call 112 first. Route is a planning guide: always follow the marked trail and local conditions.")
GPX_START = ("Start: Vigo di Fassa", "Valley station of the Catinaccio cable car. Ride up to Ciampedie, where the walking starts. "
             "On Day 4 the local bus from Mazzin brings you back to Vigo di Fassa (approx. 10 minutes).")
GPX_EXTRA = {"Ciampedie": (46.43416, 11.66416), "Kölner Hütte": (46.4428, 11.61189), "Passo delle Coronelle": (46.43984, 11.61934),
             "Passo Principe": (46.47425, 11.63916), "Passo Dona": (46.47617, 11.66957)}
GPX_PASSES = {3: "Passo d'Antermoia"}

SECTIONS = [
    ("summary", "Trip Summary"),
    ("map", "Full Route Map"),
    ("before-after", "Before and After Your Trek"),
    ("getting", "Getting There and Back"),
    ("packing", "Packing List"),
    ("safety", "Safety and Rifugio Life"),
    ("days", "Day-by-Day Itinerary"),
]
def num(key): return next(i for i, (k, _) in enumerate(SECTIONS, 1) if k == key)
def heading(key): return f"{num(key)}. " + dict(SECTIONS)[key]

GLANCE = [
    ("Trip style", "Self-guided hut-to-hut trek"),
    ("Duration", "4 days / 3 nights"),
    ("Start / finish", "Vigo di Fassa (cable car to Ciampedie on Day 1; local bus back from Mazzin on Day 4, approx. 10 minutes)"),
    ("Distance", "Approx. 25 km (16 miles)"),
    ("Total ascent / descent", "Approx. 1,700 m up / 2,350 m down (after the cable car)"),
    ("Highest point", "Passo d'Antermoia, 2,770 m"),
    ("Difficulty", "Moderate (2 of 5): rocky mountain paths, four passes, short cable-protected sections on the Passo delle Coronelle"),
    ("Season", "The rifugi open from mid/late June to late September; best conditions from early July"),
    ("Accommodation", "3 Dolomites rifugi (Rifugio Roda di Vael, Rifugio Vajolet and Rifugio Antermoia), half board (dinner and breakfast)"),
    ("Group size", "2–8 people recommended"),
    ("Rifugio bookings", "All three rifugi are booked for you by Contour Expeditions; confirmations are sent before you travel"),
    ("Cable car ticket", "Included: one way, Vigo di Fassa to Ciampedie on Day 1"),
    ("Support", "General support " + SUPPORT_PHONE + "  ·  24/7 emergency line " + EMERGENCY_PHONE),
]

OVERVIEW_ROWS = [
    ("1", "Vigo di Fassa → cable car to Ciampedie → Rifugio Roda di Vael", "4 km", "+400 / −100 m", "Approx. 2 h", "Rifugio Roda di Vael\n2,283 m"),
    ("2", "Rifugio Roda di Vael → Kölner Hütte → Passo delle Coronelle → Rifugio Vajolet", "9.5 km", "+650 / −700 m", "4–5 h", "Rifugio Vajolet\n2,243 m"),
    ("3", "Rifugio Vajolet → Passo Principe → Passo d'Antermoia → Rifugio Antermoia", "5 km", "+550 / −300 m", "3–3.5 h", "Rifugio Antermoia\n2,497 m"),
    ("4", "Rifugio Antermoia → Passo Dona → Mazzin → bus to Vigo di Fassa", "6.5 km", "+100 / −1,250 m", "3–4 h", "—"),
    ("", "Total", "Approx. 25 km", "+1,700 / −2,350 m", "", "3 nights"),
]

DAYS = [
  {
    "n": 1, "title": "Vigo di Fassa to Rifugio Roda di Vael",
    "stats": [("Distance", "4 km"), ("Ascent", "+400 m"), ("Descent", "−100 m"), ("Walking time", "Approx. 2 h"), ("Overnight", "Rifugio Roda di Vael, 2,283 m")],
    "sections": [
      ("The route", [
        "Ride the Catinaccio cable car from Vigo di Fassa up to Ciampedie (1,998 m), a sunny balcony beneath the Catinaccio walls. "
        "Walk past Rifugio Negritella and follow the path south-west through larch woods and meadows, dipping a little before it reaches Malga Vael (2,028 m). "
        "From there a steady climb brings you to Rifugio Roda di Vael (2,283 m), on an open shoulder with wide views across the Val di Fassa to the Marmolada and over to the Latemar.",
        "It's an easy first day, with time to settle into rifugio life before dinner.",
      ]),
      ("Terrain", ["Clear tracks and forest paths, with a rockier mountain path for the last part. Nothing exposed."]),
      ("Timing", ["An early afternoon cable car is fine today, but check the time of the last ride up before you travel."]),
      ("Food and water", ["Vigo di Fassa has shops and cash machines. There are rifugi at Ciampedie for lunch before you set off. Carry 1 litre of water."]),
    ],
  },
  {
    "n": 2, "title": "Rifugio Roda di Vael to Rifugio Vajolet over the Passo delle Coronelle",
    "stats": [("Distance", "9.5 km"), ("Ascent", "+650 m"), ("Descent", "−700 m"), ("Walking time", "4–5 h"), ("Overnight", "Rifugio Vajolet, 2,243 m")],
    "sections": [
      ("The route", [
        "Start on the balcony path around the southern end of the Catinaccio, to the big bronze eagle of the Christomannos monument. The path then drops to Rifugio Paolina (2,125 m).",
        "Turn north along the western foot of the cliffs on the Hirzelweg (Sentiero del Masarè), a high path with views over the forests of Carezza. "
        "It climbs at the end to the Kölner Hütte (Rifugio Fronza alle Coronelle, 2,337 m), a good stop for coffee or an early lunch.",
        "Now comes the big climb: a steep, rocky path with short cable-protected sections and wooden walkways, up to the Passo delle Coronelle (2,630 m), a notch in the ridge. "
        "Above the hut the paths divide: keep right for the Passo delle Coronelle (Tschager Joch). The left-hand path to the Passo Santner is a via ferrata and needs climbing equipment.",
        "The far side drops on rock and scree, then traverses north above the Vajolet valley. A last short climb brings you to Rifugio Vajolet (2,243 m), beneath the Vajolet Towers.",
      ]),
      ("Terrain", ["Good mountain paths as far as the Kölner Hütte. The climb to the Passo delle Coronelle is steep and rocky, with cables and walkways in places, and the far side is on loose scree. You need a steady head for heights. "
                   "Don't cross in thunderstorms or when snow lies on the pass."]),
      ("Bad-weather option", ["To avoid the pass, go back the way you came on Day 1 to just before Ciampedie, then follow the track to Gardeccia and up to Rifugio Vajolet (approx. 8.5 km, +500 m, approx. 3 hours). Call us if conditions look doubtful."]),
      ("Food and water", ["Rifugio Paolina and the Kölner Hütte both serve drinks and lunch when open. Fill your bottles at the Kölner Hütte before you start the climb; carry 1.5 litres."]),
      ("This evening", ["With energy left, climb approx. 45 minutes from Rifugio Vajolet to Rifugio Re Alberto (2,621 m), at the foot of the Vajolet Towers. "
                        "The path is steep with short cable-protected sections; leave enough time to be back for dinner."]),
    ],
  },
  {
    "n": 3, "title": "Rifugio Vajolet to Rifugio Antermoia",
    "stats": [("Distance", "5 km"), ("Ascent", "+550 m"), ("Descent", "−300 m"), ("Walking time", "3–3.5 h"), ("Overnight", "Rifugio Antermoia, 2,497 m")],
    "sections": [
      ("The route", [
        "A short day with the highest point of the trek. From Rifugio Vajolet, follow the rocky valley north between the Catinaccio and the Cima del Vajolet to the Passo Principe (2,601 m), "
        "where a tiny rifugio squeezed against the rock wall serves coffee and strudel.",
        "From the pass, a steeper path climbs to the Passo d'Antermoia (2,770 m), the high point of the trip. Descend through a wild, stony basin to the turquoise Lago d'Antermoia "
        "and on for a few minutes to Rifugio Antermoia (2,497 m) above it. Arrive early and enjoy the afternoon by the lake.",
      ]),
      ("Terrain", ["Rocky, sometimes loose paths. The short climb to the Passo d'Antermoia is steep, with fixed cables in one or two places. Snow can linger in the basin below the pass into early July."]),
      ("Food and water", ["Order a packed lunch at Rifugio Vajolet the evening before, or stop at Rifugio Passo Principe. Carry 1–1.5 litres of water."]),
      ("Bail-out option", ["In poor weather, the Passo d'Antermoia can be avoided by returning from the Passo Principe to Rifugio Vajolet and descending to Gardeccia and the Ciampedie cable car, which runs down to Vigo di Fassa."]),
    ],
  },
  {
    "n": 4, "title": "Rifugio Antermoia to Mazzin via Passo Dona",
    "stats": [("Distance", "6.5 km"), ("Ascent", "+100 m"), ("Descent", "−1,250 m"), ("Walking time", "3–4 h"), ("Finish", "Mazzin, 1,370 m")],
    "sections": [
      ("The route", [
        "A short climb from the rifugio brings you to Passo Dona (2,516 m). The views open out east to the Sassolungo, the Sella group and the Marmolada glacier.",
        "From the pass the path follows grassy ridges and then drops steadily through the Val de Dona, past summer pastures and into the forest, to the village of Mazzin (1,370 m) in the Val di Fassa.",
      ]),
      ("Terrain", ["Good paths, but a long descent of approx. 1,250 m: knees will feel it. Poles are strongly recommended."]),
      ("Finishing up", ["The local bus runs from Mazzin back to Vigo di Fassa in approx. 10 minutes. Check the timetable at the bus stop or in the local transport app."]),
    ],
  },
]

GETTING = [
  ("Arriving in Italy", [
    "Fly into Venice (VCE), Verona (VRN), Innsbruck (INN) or Munich (MUC). From all of them, trains run to Bolzano or Trento.",
  ]),
  ("To the start: Vigo di Fassa", [
    "From Bolzano, regional buses run up to the Val di Fassa (approx. 1–1.5 hours). From Trento, buses run via the Val di Fiemme (approx. 2 hours). In summer, shuttle services also run from the main airports to the Val di Fassa.",
    "We recommend spending the night before in Vigo di Fassa or Pozza di Fassa so you can start relaxed and leave your bags at the hotel.",
    "The Catinaccio cable car runs from Vigo di Fassa to Ciampedie in summer, usually from approx. 8:30 am. Check current times before you travel.",
  ]),
  ("From the finish: Mazzin", [
    "The local bus takes approx. 10 minutes from Mazzin back to Vigo di Fassa. In the other direction it runs up the valley to Canazei. From Vigo di Fassa, buses connect to Bolzano and Trento for trains home.",
  ]),
  ("Luggage", [
    "Carry only what you need on the trail. Leave the rest at your hotel in the Val di Fassa and collect it after the trek.",
  ]),
  ("Tickets", [
    "Your one-way cable car ticket from Vigo di Fassa up to Ciampedie is included in your trip. We send you the details before you travel. The local bus back from Mazzin on Day 4 is not included. Bus tickets can be bought on board or in the local transport app. Many hotels in the valley give guests a card with free local buses.",
    "All times are approximate. Check current timetables before you travel.",
  ]),
]

PACKING = [
  # Half board covers dinner and breakfast only, so lunches come first (owner's rule for the Via Alpina sheet).
  ("Lunch and snacks for each day", [
    "Day 1 lunch — buy it in Vigo di Fassa, or eat at Ciampedie at the top of the cable car",
    "Day 2 lunch — at the Kölner Hütte or Rifugio Paolina on the way, or a packed lunch from Rifugio Roda di Vael (order it the evening before)",
    "Day 3 lunch — packed lunch from Rifugio Vajolet (order it the evening before), or coffee and strudel at Rifugio Passo Principe",
    "Day 4 lunch — packed lunch from Rifugio Antermoia (order the evening before), or lunch in Mazzin after the descent",
    "Trail snacks for 4 days — bars, nuts, chocolate; half board covers dinner and breakfast only",
  ]),
  ("Rifugio essentials", [
    "Sleeping bag liner (silk or cotton) — required in the rifugi; blankets and pillows are provided. Liners can usually be bought at the rifugio",
    "Earplugs and eye mask — expect shared dormitories, snoring and early risers",
    "Headlamp",
    "Small quick-dry towel and minimal toiletries (showers, where there are any, are often paid with tokens)",
    "Euros in cash — not every rifugio takes cards",
    "Hut shoes — slippers aren't always provided, so bring flip-flops, light slippers or a spare pair of shoes; boots stay at the entrance",
  ]),
  ("Clothing", [
    "Waterproof jacket with hood", "Waterproof overtrousers", "Insulated jacket (down or synthetic)", "Fleece or midlayer",
    "2 hiking tops (merino or synthetic)", "Hiking trousers or shorts, plus leggings", "Warm hat and sun hat", "Light gloves",
    "2–3 pairs of hiking socks", "Underwear", "Light change of clothes for evenings in the rifugio",
  ]),
  ("Footwear", [
    "Broken-in hiking boots with good grip (ankle support recommended)",
    "Gaiters (early season or after fresh snow)",
  ]),
  ("Gear", [
    "Backpack, 30–40 litres, with a rain cover or liner", "Trekking poles", "Microspikes (late June to early July or after fresh snow — we'll advise)",
    "Water bottles or bladder, 1.5–2 litres total", "Sunglasses (category 3–4)", "Sunscreen (SPF 50) and lip balm",
    "Phone with offline maps and the GPX route loaded, plus a paper hiking map as backup",
  ]),
  ("Health and safety", [
    "First aid kit: blister care, painkillers, personal medication", "Emergency blanket and whistle", "Fully charged phone and a power bank",
    "Travel insurance details, including mountain rescue cover",
  ]),
  ("Documents and money", [
    "Passport or ID", "Booking confirmations (we'll send these)", "Credit card and euros",
  ]),
  ("Optional", [
    "Swimsuit for a (very cold) dip in the Lago d'Antermoia", "Camera", "A book or cards for evenings in the rifugio",
  ]),
]

BEFORE = [
  ("Settle into the Val di Fassa", "Spend a night in Vigo di Fassa or Pozza di Fassa. The valley is Ladin-speaking: look out for the Ladin names on signs and menus, and the small Ladin museum in San Giovanni (Vigo di Fassa)."),
  ("Lago di Carezza", "The small emerald lake below the Latemar, a short bus ride over the Passo di Costalunga, is one of the most photographed in the Dolomites. Go early in the morning for still water."),
  ("Bolzano", "If you arrive through Bolzano, visit the South Tyrol Museum of Archaeology to see Ötzi, the 5,300-year-old Iceman, and have dinner in the arcaded old town."),
  ("Train for it", "In the weeks before you travel, build up to back-to-back days of 5–6 hours' hiking with 1,000 m or more of ascent, carrying your loaded pack."),
]
AFTER = [
  ("Canazei and the Sass Pordoi", "Take the bus up the valley to Canazei and ride the cable car from Passo Pordoi to the Sass Pordoi (2,950 m), the 'terrace of the Dolomites'."),
  ("The Sella Pass and Sassolungo", "Walk the easy trails around the Sassolungo from the Passo Sella, with views of the peaks you saw from Passo Dona."),
  ("Val Gardena", "Over the Passo Sella, the Val Gardena villages of Selva and Ortisei lead to the Seceda ridge, one of the most famous views in the Dolomites."),
  ("Verona or Venice", "Finish with a night in Verona or Venice on the way to the airport."),
  ("Eat like a local", "Canederli (bread dumplings), polenta with mushrooms or cheese, casunziei (beetroot ravioli), apple strudel and a glass of South Tyrolean wine."),
]

SAFETY = [
  ("Emergency numbers", "In a mountain emergency anywhere in Italy, call 112 first (the single emergency number for ambulance, mountain rescue and police). Then call the Contour Expeditions 24/7 emergency line on " + EMERGENCY_PHONE + " (call or WhatsApp)."),
  ("Contacting Contour Expeditions", "For questions before or during your trip (bookings, changes, travel), call general support on " + SUPPORT_PHONE + " or email " + SUPPORT_EMAIL + ". Keep the emergency line for urgent problems on the trek, such as an injury, a missed rifugio or a route closure."),
  ("Weather", "Check the forecast each morning (the rifugio staff always know the latest). Summer thunderstorms often build in the afternoon, so start early and aim to be over each pass by early afternoon."),
  ("Snow", "Snow can linger on the Passo delle Coronelle and Passo d'Antermoia into early July. We check conditions before you depart and will tell you whether microspikes are needed."),
  ("Rifugio etiquette", "Arrive by approx. 5 pm. Boots off at the door; change into your own hut shoes. Sleeping is in shared rooms or dormitories, so keep noise and headlamp use to a minimum after lights out. Dinner is usually served around 6:30–7 pm and breakfast from approx. 7 am. Carry out all your rubbish, and let the staff know where you're heading next."),
  ("Trail markings", "Paths are marked with red-and-white paint stripes and numbered signposts. Stay on the marked path, especially on scree and near the passes."),
]

CONTACT = [
    ("General support", SUPPORT_PHONE + "  ·  " + SUPPORT_EMAIL),
    ("Emergency line, 24/7", EMERGENCY_PHONE + " (call or WhatsApp). Urgent problems on the trek only."),
    ("Website", "contour-expeditions.com"),
]
DISCLAIMER = "Distances, heights and walking times are approximate and assume fit hikers without long breaks. Conditions in the mountains change; always check the weather and trail conditions and follow local signage."
