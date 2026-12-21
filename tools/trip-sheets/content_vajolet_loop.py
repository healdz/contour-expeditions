"""Trip sheet text for the 4-day Vajolet Towers loop (4 days / 3 nights, $850 pp for now; owner, 2026-12-18). DRAFT.
Same as content_vajolet.py except where set below: it starts and ends in Nova Levante, so no bus is needed, with an
extra night at Rifugio Roda di Vael. Pick it with CE_CONTENT=content_vajolet_loop. Route: vajolet-loop/route.json."""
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
SUBTITLE = "Four-Day Hut to Hut in the Catinaccio  ·  Nova Levante → Nova Levante"
HEADER = "CONTOUR EXPEDITIONS  ·  DOLOMITES: VAJOLET TOWERS LOOP TRIP SHEET"
LEAD = ("Four days around the Catinaccio (Rosengarten), over high passes beneath the famous Vajolet Towers, with nights in "
        "three classic Dolomites rifugi and a finish right where you started.")
AFTER_TITLE = "After: Carezza, Bolzano and Beyond"
PROFILE_NOTE = "Elevation profile. All four days use the same scale."
STOPS = _json.load(open(os.path.join(_HERE, "..", "..", "app", "src", "data", "stops", "vajolet-loop.json"), encoding="utf-8"))

GPX_NAME = "Vajolet Towers Loop: Nova Levante to Nova Levante"
GPX_DESC = (f"Contour Expeditions, Dolomites: Vajolet Towers Loop (4 days / 3 nights). Support: {SUPPORT_PHONE}. "
            "Emergency: call 112 first. Route is a planning guide: always follow the marked trail and local conditions.")
GPX_START = ("Start and finish: Nova Levante", "Valley station of the gondola. Ride up to the Kölner Hütte (changing on the way), where the walking starts. "
             "On Day 4 you ride the same gondolas back down.")
GPX_EXTRA = {"Kölner Hütte": (46.4428, 11.61189), "Passo delle Coronelle": (46.43984, 11.61934),
             "Passo Principe": (46.47425, 11.63916), "Rifugio Gardeccia": (46.44707, 11.64)}
GPX_PASSES = {2: "Passo d'Antermoia"}

GLANCE = [
    ("Trip style", "Self-guided hut-to-hut trek"),
    ("Duration", "4 days / 3 nights"),
    ("Start / finish", "Nova Levante, by gondola to and from the Kölner Hütte"),
    ("Distance", "Approx. 28 km (17.5 miles)"),
    ("Total ascent / descent", "Approx. 2,250 m up and down (not counting the gondolas)"),
    ("Highest point", "Passo d'Antermoia, 2,770 m"),
    ("Difficulty", "Moderate (2 of 5): rocky mountain paths, three high passes, one longer day, short cable-protected sections"),
    ("Season", "The rifugi open from mid/late June to late September; best conditions from early July"),
    ("Accommodation", "3 Dolomites rifugi (Rifugio Vajolet, Rifugio Antermoia and Rifugio Roda di Vael), half board (dinner and breakfast)"),
    ("Group size", "2–8 people recommended"),
    ("Rifugio bookings", "All three rifugi are booked for you by Contour Expeditions; confirmations are sent before you travel"),
    ("Support", "General support " + SUPPORT_PHONE + "  ·  24/7 emergency line " + EMERGENCY_PHONE),
]

OVERVIEW_ROWS = [
    _v.OVERVIEW_ROWS[0],
    _v.OVERVIEW_ROWS[1],
    ("3", "Rifugio Antermoia → Passo d'Antermoia → Passo Principe → Rifugio Vajolet → Gardeccia → Rifugio Roda di Vael", "13.5 km", "+900 / −1,100 m", "5.5–6.5 h", "Rifugio Roda di Vael\n2,283 m"),
    ("4", "Rifugio Roda di Vael → Christomannos eagle → Kölner Hütte → gondolas to Nova Levante", "5.5 km", "+500 / −400 m", "2.5–3 h", "—"),
    ("", "Total", "Approx. 28 km", "+2,250 / −2,250 m", "", "3 nights"),
]

DAYS = [
  _v.DAYS[0],
  _v.DAYS[1],
  {
    "n": 3, "title": "Rifugio Antermoia to Rifugio Roda di Vael",
    "stats": [("Distance", "13.5 km"), ("Ascent", "+900 m"), ("Descent", "−1,100 m"), ("Walking time", "5.5–6.5 h"), ("Overnight", "Rifugio Roda di Vael, 2,283 m")],
    "sections": [
      ("The route", [
        "The big day of the trek, so set off early. Climb back past the Lago d'Antermoia to the Passo d'Antermoia (2,770 m) in the morning light, cross to the Passo Principe (2,601 m) "
        "and follow the rocky valley down to Rifugio Vajolet, approx. 5 km in and a natural lunch stop.",
        "From there a wide track drops to Gardeccia (1,949 m), a meadow ringed by the Catinaccio walls. Leave the passes behind and contour south through larch and spruce forest above the Val di Fassa.",
        "The last part climbs steadily past Malga Vael to Rifugio Roda di Vael (2,283 m), on an open shoulder with a wide view of the Latemar and the Val di Fassa.",
      ]),
      ("Terrain", ["Rocky and sometimes loose as far as Rifugio Vajolet, with a cable or two near the Passo d'Antermoia. After that, easy tracks and forest paths. The final climb of approx. 350 m comes at the end of a long day, so pace yourself."]),
      ("Make it shorter", ["From Gardeccia you can walk to Ciampedie and take the Catinaccio cable car down to Vigo di Fassa. Line 180 buses run from Vigo over the Passo di Costalunga towards Nova Levante. Call us if you need to change your plans for the night."]),
      ("Food and water", ["Have lunch at Rifugio Vajolet or at Gardeccia, or order a packed lunch from Rifugio Antermoia the evening before. Refill your bottles at the rifugi along the way."]),
    ],
  },
  {
    "n": 4, "title": "Rifugio Roda di Vael to the Kölner Hütte and Nova Levante",
    "stats": [("Distance", "5.5 km"), ("Ascent", "+500 m"), ("Descent", "−400 m"), ("Walking time", "2.5–3 h"), ("Finish", "Nova Levante, by gondola")],
    "sections": [
      ("The route", [
        "A gentle start on the balcony path around the southern end of the Catinaccio, to the big bronze eagle of the Christomannos monument. From there the path drops towards Rifugio Paolina (2,125 m).",
        "Turn north along the western foot of the Catinaccio. The path rolls along beneath the cliffs, with views over the forests of Carezza, then climbs to the Kölner Hütte (2,337 m), where you began on Day 1.",
        "Take the gondolas back down to Nova Levante. It's a short day, so you can be in the valley for a late lunch.",
      ]),
      ("Terrain", ["A clear mountain path, rocky in places, with several ups and downs. Nothing as steep as Day 1."]),
      ("Finishing up", ["Check the time of the last gondola before you leave Rifugio Roda di Vael, and allow for both the König Laurin and Nova Levante sections. If you miss it, call us."]),
      ("Food and water", ["Rifugio Paolina and the Kölner Hütte both serve drinks and lunch when open."]),
    ],
  },
]

GETTING = [
  _v.GETTING[0],
  _v.GETTING[1],
  ("From the finish: Nova Levante", [
    "You finish where you started. The gondolas bring you back down to the village, so there is no bus to catch on the last day.",
    "To go on to Bolzano, take the line 180 bus from Nova Levante (approx. 45 minutes) and connect with trains there.",
  ]),
  ("Luggage and parking", [
    "Carry only what you need on the trail. Leave the rest at your hotel in Nova Levante and collect it after the trek. If you are driving, ask your hotel about leaving the car.",
  ]),
  ("Tickets", [
    "Buy gondola tickets at the valley station in Nova Levante (ask for the Kölner Hütte, up on Day 1 and down on Day 4). Bus tickets can be bought on board or in the local transport app.",
    "All times are approximate. Check current timetables before you travel.",
  ]),
]

PACKING = [("Lunch and snacks for each day", [
    "Day 1 lunch — buy it in Nova Levante, or eat at the Kölner Hütte at the top of the gondola",
    "Day 2 lunch — packed lunch from Rifugio Vajolet (order it the evening before), or coffee and strudel at Rifugio Passo Principe",
    "Day 3 lunch — at Rifugio Vajolet or Gardeccia on the way, or a packed lunch from Rifugio Antermoia",
    "Day 4 lunch — at Rifugio Paolina, the Kölner Hütte, or back in Nova Levante",
    "Trail snacks for 4 days — bars, nuts, chocolate; half board covers dinner and breakfast only",
])] + _v.PACKING[1:]

AFTER = [
  ("Lago di Carezza", "If you didn't see it before the trek, the emerald lake below the Latemar is a short bus ride from Nova Levante."),
  ("Bolzano", "Arcaded streets, mountain-view cafés and Ötzi the Iceman, approx. 45 minutes down the valley."),
] + [x for x in _v.AFTER if x[0] in ("Val Gardena", "Verona or Venice", "Eat like a local")]
