"""Trip sheet text for the Dolomites: Vajolet Towers hut to hut (3 days / 2 nights). DRAFT for the owner's review
(2026-12-17). Same shape as content.py; pick it with CE_CONTENT=content_vajolet.

Route (owner, 2026-12-18): Nova Levante, gondolas up to the Kölner Hütte, over the Passo delle Coronelle to Rifugio
Vajolet (night 1); over Passo Principe and Passo d'Antermoia to Rifugio Antermoia (night 2); over Passo Dona down to
Mazzin, then buses back to Nova Levante. Distances and heights come from vajolet/route.json (BRouter, OpenStreetMap
trails, Copernicus heights)."""
import json as _json
import os

from content import SUPPORT_PHONE, EMERGENCY_PHONE, SUPPORT_EMAIL, PLACEHOLDER  # noqa: F401  (shared contact details)

_HERE = os.path.dirname(os.path.abspath(__file__))
DOC = os.environ.get("CE_DOC", "/tmp/ce-doc-vajolet")  # working folder with map.jpg, daymap-N.jpg, profile-N.png
COVER = os.path.join(_HERE, "..", "..", "assets", "img", "photos", "dolomites-hut-to-hut-towers.jpg")
ROUTE_FILE = os.path.join(_HERE, "vajolet", "route.json")

TITLE = "Dolomites: Vajolet Towers"
SUBTITLE = "Hut to Hut in the Catinaccio  ·  Nova Levante → Mazzin"
HEADER = "CONTOUR EXPEDITIONS  ·  DOLOMITES: VAJOLET TOWERS TRIP SHEET"
LEAD = ("Three days through the heart of the Catinaccio (Rosengarten), over four high passes beneath the famous Vajolet Towers, "
        "with nights in two classic Dolomites rifugi.")
BEFORE_TITLE = "Before: Nova Levante, Carezza and Bolzano"
AFTER_TITLE = "After: Val di Fassa and Beyond"
PROFILE_NOTE = "Elevation profile. All three days use the same scale."
MAP_CREDIT = "Map © OpenStreetMap contributors; elevation: Copernicus DEM; map style: Contour Expeditions."
STOPS = _json.load(open(os.path.join(_HERE, "..", "..", "app", "src", "data", "stops", "dolomites-hut-to-hut.json"), encoding="utf-8"))

LIFT_NOTE = "Black dashes: the gondolas. "

# GPX file (make_gpx.py)
GPX_NAME = "Vajolet Towers: Nova Levante to Mazzin"
GPX_DESC = (f"Contour Expeditions, Dolomites: Vajolet Towers (3 days / 2 nights). Support: {SUPPORT_PHONE}. "
            "Emergency: call 112 first. Route is a planning guide: always follow the marked trail and local conditions.")
GPX_START = ("Start: Nova Levante", "Valley station of the gondola. Ride up to the Kölner Hütte (changing on the way), where the walking starts.")
GPX_EXTRA = {"Kölner Hütte": (46.4428, 11.61189), "Passo delle Coronelle": (46.43984, 11.61934),
             "Passo Principe": (46.47425, 11.63916), "Passo Dona": (46.47617, 11.66957)}
GPX_PASSES = {2: "Passo d'Antermoia"}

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
    ("Duration", "3 days / 2 nights"),
    ("Start / finish", "Nova Levante (gondolas to the Kölner Hütte) → Mazzin (buses back to Nova Levante)"),
    ("Distance", "Approx. 16 km (10 miles)"),
    ("Total ascent / descent", "Approx. 1,050 m up / 2,000 m down (after the gondolas)"),
    ("Highest point", "Passo d'Antermoia, 2,770 m"),
    ("Difficulty", "Moderate (2 of 5): rocky mountain paths, four passes, short cable-protected sections on the Passo delle Coronelle"),
    ("Season", "The rifugi open from mid/late June to late September; best conditions from early July"),
    ("Accommodation", "2 Dolomites rifugi (Rifugio Vajolet and Rifugio Antermoia), half board (dinner and breakfast)"),
    ("Group size", "2–8 people recommended"),
    ("Rifugio bookings", "Both rifugi are booked for you by Contour Expeditions; confirmations are sent before you travel"),
    ("Support", "General support " + SUPPORT_PHONE + "  ·  24/7 emergency line " + EMERGENCY_PHONE),
]

OVERVIEW_ROWS = [
    ("1", "Nova Levante → gondolas to the Kölner Hütte → Passo delle Coronelle → Rifugio Vajolet", "4 km", "+350 / −450 m", "2–2.5 h", "Rifugio Vajolet\n2,243 m"),
    ("2", "Rifugio Vajolet → Passo Principe → Passo d'Antermoia → Rifugio Antermoia", "5 km", "+550 / −300 m", "3–3.5 h", "Rifugio Antermoia\n2,497 m"),
    ("3", "Rifugio Antermoia → Passo Dona → Mazzin", "6.5 km", "+100 / −1,250 m", "3–4 h", "—"),
    ("", "Total", "Approx. 16 km", "+1,050 / −2,000 m", "", "2 nights"),
]

DAYS = [
  {
    "n": 1, "title": "Nova Levante to Rifugio Vajolet over the Passo delle Coronelle",
    "stats": [("Distance", "4 km"), ("Ascent", "+350 m"), ("Descent", "−450 m"), ("Walking time", "2–2.5 h"), ("Overnight", "Rifugio Vajolet, 2,243 m")],
    "sections": [
      ("The route", [
        "Let the gondolas do the early climbing. From Nova Levante (Welschnofen, approx. 1,190 m), ride the village gondola up, then change to the König Laurin gondolas (two sections) "
        "to the Kölner Hütte (Rifugio Fronza alle Coronelle, 2,337 m), on a terrace beneath the west walls of the Catinaccio.",
        "The walking starts straight away with the climb of the day: a steep, rocky path with short cable-protected sections and wooden walkways, up to the Passo delle Coronelle (2,630 m), a notch in the ridge. "
        "Behind you are the forests of the Val d'Ega; ahead, the whole inner Catinaccio opens up.",
        "The far side drops on rock and scree, then traverses north above the Vajolet valley. A last short climb brings you to Rifugio Vajolet (2,243 m), beneath the Vajolet Towers.",
      ]),
      ("This afternoon", ["It's a short day, so there is time to climb approx. 45 minutes from Rifugio Vajolet to Rifugio Re Alberto (2,621 m), at the foot of the Vajolet Towers. "
                          "The path is steep with short cable-protected sections; leave enough time to be back for dinner."]),
      ("Terrain", ["Short but serious mountain ground. The climb to the Passo delle Coronelle is steep and rocky, with cables and walkways in places, and the far side is on loose scree. You need a steady head for heights. "
                   "Don't cross in thunderstorms or when snow lies on the pass."]),
      ("Bad-weather option", ["To avoid the pass, take the bus from Nova Levante to Vigo di Fassa, ride the Catinaccio cable car to Ciampedie and walk to Rifugio Vajolet via Gardeccia (approx. 5 km, +300 m, 1.5–2 hours). Call us if conditions look doubtful."]),
      ("Food and water", ["Nova Levante has shops and cash machines. The Kölner Hütte serves drinks and lunch at the top of the gondola. Fill your bottles there before you start the climb."]),
    ],
  },
  {
    "n": 2, "title": "Rifugio Vajolet to Rifugio Antermoia",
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
    "n": 3, "title": "Rifugio Antermoia to Mazzin via Passo Dona",
    "stats": [("Distance", "6.5 km"), ("Ascent", "+100 m"), ("Descent", "−1,250 m"), ("Walking time", "3–4 h"), ("Finish", "Mazzin, 1,370 m")],
    "sections": [
      ("The route", [
        "A short climb from the rifugio brings you to Passo Dona (2,516 m). The views open out east to the Sassolungo, the Sella group and the Marmolada glacier.",
        "From the pass the path follows grassy ridges and then drops steadily through the Val de Dona, past summer pastures and into the forest, to the village of Mazzin (1,370 m) in the Val di Fassa.",
      ]),
      ("Terrain", ["Good paths, but a long descent of approx. 1,250 m: knees will feel it. Poles are strongly recommended."]),
      ("Finishing up", ["Take the valley bus from Mazzin to Vigo di Fassa, then the Bolzano bus (line 180) over the Passo di Costalunga to Nova Levante. Check the connection before you set off in the morning, as buses over the pass can be infrequent."]),
    ],
  },
]

GETTING = [
  ("Arriving in Italy", [
    "Fly into Venice (VCE), Verona (VRN), Innsbruck (INN) or Munich (MUC). From all of them, trains run to Bolzano or Trento.",
  ]),
  ("To the start: Nova Levante", [
    "From Bolzano bus station, the line 180 bus towards the Val di Fassa stops in Nova Levante (Welschnofen). Allow approx. 45 minutes.",
    "We recommend spending the night before in Nova Levante or Carezza so you can start early.",
    "Three gondola sections take you from the village to the Kölner Hütte: the Nova Levante gondola, then König Laurin 1 and 2. In summer they usually run from approx. 8:30 am to 5:30 pm. Check current dates and times before you travel.",
  ]),
  ("From the finish: Mazzin", [
    "To go back to Nova Levante, take the valley bus from Mazzin to Vigo di Fassa, then line 180 over the Passo di Costalunga. The same bus continues to Bolzano for trains home.",
  ]),
  ("Luggage", [
    "Carry only what you need on the trail. Leave the rest at your hotel in Nova Levante and collect it after the trek.",
  ]),
  ("Tickets", [
    "Buy gondola tickets at the valley station in Nova Levante (ask for a one-way ticket to the Kölner Hütte). Bus tickets can be bought on board or in the local transport app. Many hotels in the valley give guests a card with free local buses.",
    "All times are approximate. Check current timetables before you travel.",
  ]),
]

PACKING = [
  # Half board covers dinner and breakfast only, so lunches come first (owner's rule for the Via Alpina sheet).
  ("Lunch and snacks for each day", [
    "Day 1 lunch — buy it in Nova Levante, or eat at the Kölner Hütte at the top of the gondola",
    "Day 2 lunch — packed lunch from Rifugio Vajolet (order it the evening before), or coffee and strudel at Rifugio Passo Principe",
    "Day 3 lunch — packed lunch from Rifugio Antermoia (order the evening before), or lunch in Mazzin after the descent",
    "Trail snacks for 3 days — bars, nuts, chocolate; half board covers dinner and breakfast only",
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
  ("Settle into Nova Levante", "Spend a night in Nova Levante (Welschnofen), a quiet village beneath the Catinaccio and the Latemar. Most people here speak German first, so you'll see every name in both languages."),
  ("Lago di Carezza", "The small emerald lake below the Latemar, a short bus ride up the road from Nova Levante, is one of the most photographed in the Dolomites. Go early in the morning for still water."),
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
    ("Website", "contour-expeditions.com"), ("Instagram", "@contourexpeditions"),
]
DISCLAIMER = "Distances, heights and walking times are approximate and assume fit hikers without long breaks. Conditions in the mountains change; always check the weather and trail conditions and follow local signage."
