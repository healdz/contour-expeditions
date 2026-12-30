"""What the Full Trip Catalog's filters need to know about each trip (owner, 2026-12-29).

Every trip needs an entry in COUNTRIES, and every trip or version ("slug/key") one in KIND, or the build stops.
Length, difficulty, price, dates and the months to go are read from trips.py and trip_stats.py, never written again here.
"""

COUNTRIES = {
    "swiss-via-alpina": ["Switzerland"],
    "dolomites-hut-to-hut": ["Italy"],
    "balkans-bikepacking": ["Bosnia and Herzegovina", "Montenegro"],
    "picos-de-europa": ["Spain"],
    "portugal-fishermens-trail": ["Portugal"],
    "slovenia-julian-alps": ["Slovenia"],
    "peru-huayhuash": ["Peru"],
    "ecuador-mountaineering": ["Ecuador"],
    "dolomites-multisport": ["Italy"],
    "morocco-surf-safari": ["Morocco"],
}

TYPES = [("hut", "Hut to hut"), ("inn", "Inn to inn"), ("camp", "Camping trek"), ("climb", "Mountaineering"),
         ("ferrata", "Via ferrata"), ("bike", "Bikepacking"), ("surf", "Surfing"), ("multi", "Multisport")]
SLEEP = [("hut", "Mountain huts"), ("inn", "Hotels, inns and guesthouses"), ("tent", "Tents")]
LENGTHS = [("a", "2 to 4 days", 1, 4), ("b", "5 to 7 days", 5, 7), ("c", "8 to 14 days", 8, 14), ("d", "15 days or more", 15, 999)]
PRICES = [("a", "Under $1,000", 0, 999), ("b", "$1,000 to $1,999", 1000, 1999), ("c", "$2,000 or more", 2000, 10 ** 9)]

# (trip types, where you sleep). Keep the second list in line with STAY in trip_stats.py.
KIND = {
    "swiss-via-alpina/classic": (["hut"], ["hut"]),
    "swiss-via-alpina/bernese": (["hut", "inn"], ["hut", "inn"]),
    "swiss-via-alpina/full": (["hut", "inn"], ["hut", "inn"]),
    "dolomites-hut-to-hut/vajolet": (["hut"], ["hut"]),
    "dolomites-hut-to-hut/alta-via-1": (["hut"], ["hut", "inn"]),
    "dolomites-hut-to-hut/alta-via-2": (["hut", "ferrata"], ["hut", "inn"]),
    "balkans-bikepacking": (["bike"], ["inn"]),
    "picos-de-europa/lakes": (["hut"], ["hut"]),
    "picos-de-europa/vindio": (["hut"], ["hut", "inn"]),
    "picos-de-europa/grand": (["hut"], ["hut", "inn"]),
    "portugal-fishermens-trail/alentejo": (["inn"], ["inn"]),
    "portugal-fishermens-trail/algarve": (["inn"], ["inn"]),
    "portugal-fishermens-trail/full": (["inn"], ["inn"]),
    "slovenia-julian-alps/lakes": (["hut"], ["hut"]),
    "slovenia-julian-alps/traverse": (["hut"], ["hut"]),
    "slovenia-julian-alps/summit": (["hut", "ferrata"], ["hut"]),
    "peru-huayhuash/5-day": (["camp"], ["tent"]),
    "peru-huayhuash/8-day": (["camp"], ["tent"]),
    "peru-huayhuash/14-day": (["camp"], ["tent", "inn"]),
    "ecuador-mountaineering/chimborazo": (["climb"], ["tent"]),
    "ecuador-mountaineering/cotopaxi": (["climb"], ["hut"]),
    "ecuador-mountaineering/combined": (["climb"], ["hut", "inn", "tent"]),
    "dolomites-multisport": (["multi", "ferrata"], ["inn", "hut"]),
    "morocco-surf-safari": (["surf"], ["inn"]),
}

# Searches for places we don't go to (owner, 2026-12-29). Lower case, no accents; "|" between names, and ? makes a letter optional.
# CLOSEST: the trips the owner wants shown first. Everything in ELSEWHERE shows all trips. Without these lists the search would
# take "Colorado" for "Collado". Take a name out when we start going there.
CLOSEST = [
    ("everest|everest base camp|ebc|annapurna|nepal|himalayas?|kathmandu|manaslu|langtang", ["peru-huayhuash", "ecuador-mountaineering"]),
    ("kilimanjaro|kilamanjaro|kili", ["ecuador-mountaineering"]),
    ("inca trail|inca|mac?hc?u pic?chu|cusco|salkantay|patagonia|torres del paine|w trek|w circuit|fitz ?roy", ["peru-huayhuash"]),
    ("tour du mont blanc|tour de mont blanc|tmb|mont blanc|haute route|chamonix", ["swiss-via-alpina", "dolomites-hut-to-hut"]),
    ("camino de santiago|camino|el camino|santiago de compostela", ["portugal-fishermens-trail", "picos-de-europa"]),
    ("albania|albanian alps|accursed mountains|peaks of the balkans|theth|valbona", ["balkans-bikepacking", "slovenia-julian-alps"]),
    # Added by Claude: places in the same country as one of our trips
    ("lake bled|bled|kranjska gora", ["slovenia-julian-alps"]),
    ("matterhorn|zermatt|st moritz", ["swiss-via-alpina"]),
    ("marrakech|marrakesh|toubkal|atlas mountains|high atlas|sahara|essaouira", ["morocco-surf-safari"]),
]
ELSEWHERE = ("colorado|utah|california|yosemite|yellowstone|grand canyon|zion|alaska|hawaii|montana|wyoming|washington|oregon|usa|united states|north america|canada|banff|rockies|"
             "mexico|costa rica|guatemala|belize|panama|cuba|colombia|chile|bolivia|argentina|brazil|venezuela|galapagos|amazon|"
             "iceland|laugavegur|norway|sweden|finland|lapland|denmark|scotland|west highland way|england|wales|ireland|uk|france|corsica|gr20|pyrenees|germany|austria|"
             "croatia|serbia|greece|crete|turkey|cyprus|romania|bulgaria|poland|tatras|georgia|armenia|"
             "japan|kumano kodo|china|tibet|india|ladakh|bhutan|pakistan|k2|vietnam|thailand|cambodia|laos|indonesia|bali|philippines|sri lanka|mongolia|kyrgyzstan|asia|"
             "tanzania|kenya|uganda|rwanda|south africa|namibia|botswana|madagascar|ethiopia|egypt|jordan|petra|oman|israel|"
             "australia|tasmania|new zealand|milford track|antarctica|greenland")
