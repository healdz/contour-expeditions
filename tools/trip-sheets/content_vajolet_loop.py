"""Trip sheet text for the 4-day Vajolet Towers loop (4 days / 3 nights, $850 pp for now). DRAFT.
Route (owner, 2026-12-21: start in Vigo di Fassa, matching the website): Catinaccio cable car from Vigo di Fassa to
Ciampedie, walk to Rifugio Roda di Vael (night 1); Christomannos eagle, Kölner Hütte, Passo delle Coronelle to Rifugio
Vajolet (night 2); Passo Principe and Passo d'Antermoia to Rifugio Antermoia (night 3); Passo Dona down to Mazzin and
the valley bus back to Vigo. Days 3 and 4 are days 2 and 3 of content_vajolet.py. Pick it with
CE_CONTENT=content_vajolet_loop. Route: vajolet-loop/route.json (BRouter, OpenStreetMap trails)."""
import json as _json
import os

from content_vajolet import *  # noqa: F401,F403
import content_vajolet as _v
from content_vajolet import SUPPORT_PHONE, EMERGENCY_PHONE

_HERE = os.path.dirname(os.path.abspath(__file__))
DOC = os.environ.get("CE_DOC", "/tmp/ce-doc-vajolet-loop")
ROUTE_FILE = os.path.join(_HERE, "vajolet-loop", "route.json")
SLUG = "vajolet-loop"

TITLE = "Dolomites: Vajolet Towers Loop"
SUBTITLE = "Four-Day Hut to Hut in the Catinaccio  ·  Vigo di Fassa → Vigo di Fassa"
HEADER = "CONTOUR EXPEDITIONS  ·  DOLOMITES: VAJOLET TOWERS LOOP TRIP SHEET"
LEAD = ("Four days around the Catinaccio (Rosengarten), over high passes beneath the famous Vajolet Towers, with nights in "
        "three classic Dolomites rifugi and a short bus ride back to where you started.")
BEFORE_TITLE = "Before: Vigo di Fassa and the Val di Fassa"
AFTER_TITLE = "After: Val di Fassa and Beyond"
PROFILE_NOTE = "Elevation profile. All four days use the same scale."
LIFT_NOTE = "Black dashes: the cable car. "
STOPS = _json.load(open(os.path.join(_HERE, "..", "..", "app", "src", "data", "stops", "vajolet-loop.json"), encoding="utf-8"))

GPX_NAME = "Vajolet Towers Loop: Vigo di Fassa to Vigo di Fassa"
GPX_DESC = (f"Contour Expeditions, Dolomites: Vajolet Towers Loop (4 days / 3 nights). Support: {SUPPORT_PHONE}. "
            "Emergency: call 112 first. Route is a planning guide: always follow the marked trail and local conditions.")
GPX_START = ("Start: Vigo di Fassa", "Valley station of the Catinaccio cable car. Ride up to Ciampedie, where the walking starts. "
             "On Day 4 the valley bus from Mazzin brings you back here in approx. 10 minutes.")
GPX_EXTRA = {"Ciampedie": (46.43416, 11.66416), "Kölner Hütte": (46.4428, 11.61189), "Passo delle Coronelle": (46.43984, 11.61934),
             "Passo Principe": (46.47425, 11.63916), "Passo Dona": (46.47617, 11.66957)}
GPX_PASSES = {3: "Passo d'Antermoia"}

GLANCE = [
    ("Trip style", "Self-guided hut-to-hut trek"),
    ("Duration", "4 days / 3 nights"),
    ("Start / finish", "Vigo di Fassa (cable car to Ciampedie) → Mazzin (valley bus back to Vigo, approx. 10 minutes)"),
    ("Distance", "Approx. 25 km (15.5 miles)"),
    ("Total ascent / descent", "Approx. 1,950 m up / 2,650 m down (after the cable car)"),
    ("Highest point", "Passo d'Antermoia, 2,770 m"),
    ("Difficulty", "Moderate (2 of 5): rocky mountain paths, four passes, short cable-protected sections on the Passo delle Coronelle"),
    ("Season", "The rifugi open from mid/late June to late September; best conditions from early July"),
    ("Accommodation", "3 Dolomites rifugi (Rifugio Roda di Vael, Rifugio Vajolet and Rifugio Antermoia), half board (dinner and breakfast)"),
    ("Group size", "2–8 people recommended"),
    ("Rifugio bookings", "All three rifugi are booked for you by Contour Expeditions; confirmations are sent before you travel"),
    ("Support", "General support " + SUPPORT_PHONE + "  ·  24/7 emergency line " + EMERGENCY_PHONE),
]

OVERVIEW_ROWS = [
    ("1", "Vigo di Fassa → cable car to Ciampedie → Rifugio Roda di Vael", "4 km", "+400 / −150 m", "1.5–2 h", "Rifugio Roda di Vael\n2,283 m"),
    ("2", "Rifugio Roda di Vael → Christomannos eagle → Kölner Hütte → Passo delle Coronelle → Rifugio Vajolet", "9.5 km", "+900 / −950 m", "4.5–5.5 h", "Rifugio Vajolet\n2,243 m"),
    ("3", _v.OVERVIEW_ROWS[1][1], *_v.OVERVIEW_ROWS[1][2:]),
    ("4", _v.OVERVIEW_ROWS[2][1] + " → bus to Vigo di Fassa", *_v.OVERVIEW_ROWS[2][2:]),
    ("", "Total", "Approx. 25 km", "+1,950 / −2,650 m", "", "3 nights"),
]

_d3 = dict(_v.DAYS[1], n=3)
_d4 = dict(_v.DAYS[2], n=4, title="Rifugio Antermoia to Mazzin via Passo Dona, and back to Vigo di Fassa")
_d4["sections"] = [s for s in _v.DAYS[2]["sections"] if s[0] != "Finishing up"] + [
    ("Finishing up", ["Take the valley bus from Mazzin back to Vigo di Fassa, approx. 10 minutes up the valley. Buses run regularly in summer; check the time of the last one before you set off in the morning."]),
]

DAYS = [
  {
    "n": 1, "title": "Vigo di Fassa to Rifugio Roda di Vael",
    "stats": [("Distance", "4 km"), ("Ascent", "+400 m"), ("Descent", "−150 m"), ("Walking time", "1.5–2 h"), ("Overnight", "Rifugio Roda di Vael, 2,283 m")],
    "sections": [
      ("The route", [
        "Let the cable car do the climbing. From Vigo di Fassa (approx. 1,390 m), ride the Catinaccio cable car up to Ciampedie (approx. 2,000 m), a sunny shelf of meadows beneath the Catinaccio walls.",
        "Follow the balcony path south-west through larch woods and open meadows, with the Marmolada, the Latemar and the Val di Fassa across the valley. "
        "The last part climbs gently to Rifugio Roda di Vael (2,283 m), on an open shoulder at the southern end of the Catinaccio.",
      ]),
      ("This afternoon", ["An easy first afternoon to settle into hut life. Walk a few minutes along the path toward the Christomannos eagle for the evening light on the Latemar."]),
      ("Terrain", ["A good, clear path with gentle ups and downs. The easiest day of the trek."]),
      ("Food and water", ["Vigo di Fassa has shops and cash machines. Ciampedie has rifugi serving drinks and lunch at the top of the cable car; fill your bottles there."]),
    ],
  },
  {
    "n": 2, "title": "Rifugio Roda di Vael to Rifugio Vajolet over the Passo delle Coronelle",
    "stats": [("Distance", "9.5 km"), ("Ascent", "+900 m"), ("Descent", "−950 m"), ("Walking time", "4.5–5.5 h"), ("Overnight", "Rifugio Vajolet, 2,243 m")],
    "sections": [
      ("The route", [
        "Start on the balcony path to the big bronze eagle of the Christomannos monument, then drop towards Rifugio Paolina (2,125 m) above the forests of Carezza.",
        "Turn north along the western foot of the Catinaccio. The path rolls along beneath the cliffs to the Kölner Hütte (Rifugio Fronza alle Coronelle, 2,337 m), a good place for a coffee on the terrace.",
        "Then comes the climb of the trek: a steep, rocky path with short cable-protected sections and wooden walkways up to the Passo delle Coronelle (2,630 m), a notch in the ridge. "
        "The far side drops on rock and scree, then traverses north above the Vajolet valley to Rifugio Vajolet (2,243 m), beneath the Vajolet Towers.",
      ]),
      ("With energy to spare", ["Climb approx. 45 minutes from Rifugio Vajolet to Rifugio Re Alberto (2,621 m), at the foot of the Vajolet Towers. "
                                "The path is steep with short cable-protected sections; leave enough time to be back for dinner."]),
      ("Terrain", ["A clear mountain path as far as the Kölner Hütte, with several ups and downs. The climb to the Passo delle Coronelle is steep and rocky, with cables and walkways in places, and the far side is on loose scree. "
                   "You need a steady head for heights. Don't cross in thunderstorms or when snow lies on the pass."]),
      ("Bad-weather option", ["To avoid the pass, walk back from Rifugio Roda di Vael towards Ciampedie and on to Gardeccia and Rifugio Vajolet (approx. 7 km, mostly on easy paths and tracks). Call us if conditions look doubtful."]),
      ("Food and water", ["Rifugio Paolina and the Kölner Hütte both serve drinks and lunch when open. Fill your bottles at the Kölner Hütte before the climb."]),
    ],
  },
  _d3,
  _d4,
]

GETTING = [
  _v.GETTING[0],
  ("To the start: Vigo di Fassa", [
    "From Bolzano, the line 180 bus over the Passo di Costalunga runs to Vigo di Fassa (approx. 1 hour). From Trento, buses run up the Val di Fassa via Cavalese and Predazzo.",
    "We recommend spending the night before in Vigo di Fassa so you can start early.",
    "The Catinaccio cable car leaves from the village centre for Ciampedie. In summer it usually runs from approx. 8:30 am to 6 pm. Check current dates and times before you travel.",
  ]),
  ("From the finish: Mazzin", [
    "Take the valley bus from Mazzin back to Vigo di Fassa, approx. 10 minutes. The same line continues to Canazei, and line 180 runs from Vigo to Bolzano for trains home.",
  ]),
  ("Luggage and parking", [
    "Carry only what you need on the trail. Leave the rest at your hotel in Vigo di Fassa and collect it after the trek. If you are driving, ask your hotel about leaving the car.",
  ]),
  ("Tickets", [
    "Your one-way cable car ticket from Vigo di Fassa to Ciampedie is included; we send it, or tell you how to collect it, before you travel. Bus tickets can be bought on board or in the local transport app. Many hotels in the valley give guests a card with free local buses.",
    "All times are approximate. Check current timetables before you travel.",
  ]),
]

PACKING = [("Lunch and snacks for each day", [
    "Day 1 lunch — buy it in Vigo di Fassa, or eat at Ciampedie at the top of the cable car",
    "Day 2 lunch — at Rifugio Paolina or the Kölner Hütte, or a packed lunch from Rifugio Roda di Vael (order it the evening before)",
    "Day 3 lunch — packed lunch from Rifugio Vajolet (order it the evening before), or coffee and strudel at Rifugio Passo Principe",
    "Day 4 lunch — packed lunch from Rifugio Antermoia, or lunch in Mazzin or Vigo after the descent",
    "Trail snacks for 4 days — bars, nuts, chocolate; half board covers dinner and breakfast only",
])] + _v.PACKING[1:]

BEFORE = [
  ("Settle into Vigo di Fassa", "Spend a night in Vigo di Fassa, a village on a sunny terrace above the Val di Fassa, right beneath the Catinaccio. The Ladin language is still spoken here, so you'll see many names in three languages."),
  ("Lago di Carezza", "The small emerald lake below the Latemar is a short bus ride over the Passo di Costalunga. Go early in the morning for still water."),
  ("Bolzano", "If you arrive through Bolzano, visit the South Tyrol Museum of Archaeology to see Ötzi, the 5,300-year-old Iceman, and have dinner in the arcaded old town."),
  _v.BEFORE[3],
]
