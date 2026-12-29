"""Trip summary stats: the "Trip at a Glance" numbers shown at the top of each itinerary.

Keyed by trip slug, or "slug/version key" for trips with versions. Fields (all optional):
  km, gain      total distance (km) and total ascent (m); shown in miles/feet with metric beside
  longest       (day, km, gain_m, note) for the longest or hardest day; km/gain may be None
  daily         typical time on the trail each day
  sleep         short accommodation summary
  terrain       one line on what underfoot is like
  extra         list of (label, value) for trips where distance isn't the point (climbs, surf); value is HTML
  estimate      True while the figures are our own estimates, waiting for a trip sheet or partner check
High point and difficulty come from the trip itself (max_elev, difficulty).
"""

STATS = {
    # Figures from the trip sheet (tools/trip-sheets/content.py)
    "swiss-via-alpina/classic": dict(
        km=39, gain=3350, longest=(1, 12.5, 1350, "Lauterbrunnen to Rotstockhütte"),
        daily="4–6 hours", sleep="Mountain huts, half board", terrain="Alpine trails over two passes above 2,600 m"),
    # Distances from the itinerary; ascent for the longer treks is still to confirm, so it isn't shown
    "swiss-via-alpina/bernese": dict(
        km=70, longest=(3, 18, None, "Alpiglen to Rotstockhütte"), extra=[("High Passes", "4")],
        daily="4–7 hours", sleep="Mountain inns and huts, half board", terrain="Alpine trails, steep and exposed on the last two passes", estimate=True),
    "swiss-via-alpina/full": dict(
        extra=[("Passes", "14")], daily="5–8 hours most days", sleep="Mountain inns, huts and village hotels, half board",
        terrain="Mountain paths over a pass most days, with steep, exposed sections in the Bernese Oberland", estimate=True),

    # Figures from the Vajolet Towers loop trip sheet (content_vajolet_loop.py)
    "dolomites-hut-to-hut/vajolet": dict(
        km=25, gain=1950, longest=(2, 9.5, 900, "Over the Coronelle pass"),
        daily="2–5 hours", sleep="Rifugios, half board", terrain="Rocky mountain trails, cables in places"),
    "dolomites-hut-to-hut/alta-via-1": dict(
        km=120, longest=None, daily="5–7 hours", sleep="Rifugios, half board", terrain="Well-marked mountain trails", estimate=True),
    "dolomites-hut-to-hut/alta-via-2": dict(
        km=160, longest=None, daily="6–8 hours", sleep="Rifugios, half board", terrain="Rough, exposed trails with via ferrata sections", estimate=True),

    # Figures from the Picos trip sheets (content_picos_*.py)
    "picos-de-europa/lakes": dict(
        km=36, gain=1700, longest=(2, 15, 750, "Across the massif to Vega de Ario"),
        daily="3–6 hours", sleep="Mountain refuges, half board", terrain="Rocky limestone paths, patchy waymarks"),
    "picos-de-europa/vindio": dict(
        km=62, gain=3500, longest=(2, 15.5, 1180, "High passes to Vegabaño"),
        daily="5–9 hours", sleep="Refuges, half board, and a village guesthouse", terrain="Rough limestone, short easy scrambles"),
    "picos-de-europa/grand": dict(
        km=105, gain=5700, longest=(2, 15.5, 1180, "High passes to Vegabaño"),
        daily="4–9 hours", sleep="Refuges, half board, and village guesthouses", terrain="Rough limestone, short easy scrambles"),

    # Distances from the itinerary; ascent estimated (mostly flat cliff-top paths)
    "portugal-fishermens-trail/alentejo": dict(
        km=57, gain=600, longest=(3, 22, None, "Almograve to Zambujeira do Mar"),
        daily="4–7 hours", sleep="Guesthouses and small hotels, breakfast", terrain="Sandy cliff-top paths and beaches", estimate=True),
    "portugal-fishermens-trail/algarve": dict(
        km=118, gain=2400, longest=(7, 22.5, None, "Salema to Lagos"),
        daily="4–6 hours", sleep="Guesthouses and small hotels, breakfast", terrain="Cliff paths, sandy tracks and coves", estimate=True),
    "portugal-fishermens-trail/full": dict(
        km=217, gain=3200, longest=(6, 23, None, "Odeceixe to Aljezur"),
        daily="4–7 hours", sleep="Guesthouses and small hotels, breakfast", terrain="Sandy cliff-top paths, beaches and coves", estimate=True),

    # Our estimates from the route notes; to check with the partner
    "peru-huayhuash/5-day": dict(
        km=50, gain=2300, longest=(2, 15, 700, "Siula Pass"),
        daily="5–8 hours", sleep="Full-service camping, 1 village night", terrain="High passes above 4,800 m", estimate=True),
    "peru-huayhuash/8-day": dict(
        km=70, gain=3500, longest=(5, 15, 700, "Siula Pass"),
        daily="5–8 hours", sleep="Full-service camping, 1 village night", terrain="High passes above 4,600 m", estimate=True),
    "peru-huayhuash/14-day": dict(
        km=130, gain=6500, longest=(13, 16, None, "Walk out to Llamac"),
        daily="5–8 hours", sleep="Hotel in Huaraz, full-service camping", terrain="Seven high passes, up to 5,050 m", estimate=True),

    "ecuador-mountaineering/chimborazo": dict(
        gain=1450, extra=[("Summit Night", "+3,150 ft · 10–12 hours")],
        sleep="High camp", terrain="Glacier: crampons, ice axe and rope", estimate=True),
    "ecuador-mountaineering/cotopaxi": dict(
        gain=1300, extra=[("Summit Night", "+3,400 ft · 7–9 hours")],
        sleep="Mountain refuge", terrain="Glacier: crampons, ice axe and rope", estimate=True),
    "ecuador-mountaineering/combined": dict(
        gain=2750, extra=[("Summits", "Cotopaxi and Chimborazo"),
               ("Longest Day", "Chimborazo summit night, 10–12 hours")],
        sleep="Hotel, refuge, lodge and high camp", terrain="Glacier: crampons, ice axe and rope", estimate=True),

    "dolomites-multisport": dict(
        longest=(5, 55, None, "Sella Ronda by bike"),
        extra=[("Active Days", "6: hiking, via ferrata, climbing and biking")],
        daily="4–7 hours", sleep="Alpine hotels, 1 rifugio night", terrain="Trails, via ferrata and mountain roads", estimate=True),
    "morocco-surf-safari": dict(
        extra=[("Surf Days", "6"), ("Longest Drive", "1–1.5 hours <small>each way</small><span class=\"stat-note\">Day 4: Imsouane</span>")],
        daily="2–4 hours in the water", sleep="Surf guesthouse, same place every night", terrain="Point breaks and beach breaks", estimate=True),
    # Figures from the itinerary
    "balkans-bikepacking": dict(
        km=695, gain=10100, longest=(12, 90, 800, "Žabljak to Foča"),
        daily="4–7 hours in the saddle", sleep="Family guesthouses", terrain="Gravel and quiet roads"),
}


# Rooms and meals, first in the stats box (owner, 2026-12-29): it must be clear at a glance whether you sleep in a dorm,
# a private room or both, and which meals the price covers. Every trip and version needs an entry, or the build stops.
# (accommodation, small line below, meals, small line below, "Where You Stay" or None). Say "private" only when it's confirmed.
_HALF = ("Breakfast and dinner", "Half board. Lunch is on your own")
_BB = ("Breakfast", "Lunch and dinner are on your own")
_ALL = "All meals"
STAY = {
    "swiss-via-alpina/classic": ("Shared dorms", "3 nights in mountain huts", *_HALF, "Rotstockhütte, Gspaltenhornhütte and Blüemlisalphütte"),
    "swiss-via-alpina/bernese": ("Inn rooms and shared dorms", "2 nights in mountain inns, 3 in huts", *_HALF, "Grosse Scheidegg, Alpiglen, Rotstockhütte, Gspaltenhornhütte and Blüemlisalphütte"),
    "swiss-via-alpina/full": ("Hotel and inn rooms, some shared dorms", "Dorms in the mountain huts", *_HALF, "Mountain inns and huts where the route allows, village hotels elsewhere"),
    "dolomites-hut-to-hut/vajolet": ("Shared rooms or dorms", "3 nights in rifugios (mountain huts)", *_HALF, "Rifugio Roda di Vael, Rifugio Vajolet and Rifugio Antermoia"),
    "dolomites-hut-to-hut/alta-via-1": ("Shared rooms or dorms, 1 hotel night", "Rifugios (mountain huts) after the first night", "Breakfast and dinner", "Half board at the rifugios. Lunch is on your own", "Hotel at Lago di Braies, then rifugios"),
    "dolomites-hut-to-hut/alta-via-2": ("Shared rooms or dorms, 1 hotel night", "Rifugios (mountain huts) after the first night", "Breakfast and dinner", "Half board at the rifugios. Lunch is on your own", "Hotel in Bressanone, then rifugios"),
    "picos-de-europa/lakes": ("Shared bunk rooms", "2 nights in mountain refuges", *_HALF, "Refugio de Vegarredonda and Refugio de Vega de Ario"),
    "picos-de-europa/vindio": ("Shared bunk rooms, 1 guesthouse night", "3 nights in mountain refuges", "Breakfast and dinner", "Half board at the refuges. Lunch, and dinner in Caín, are on your own", "Refugios de Vegarredonda, Vegabaño and Vega de Ario, guesthouse in Caín"),
    "picos-de-europa/grand": ("Shared bunk rooms and guesthouse rooms", "Mountain refuges and village guesthouses", "Breakfast and dinner", "Half board at the refuges. Lunch, and dinner at guesthouses, are on your own", "Four mountain refuges, guesthouses in Caín, Bulnes and Poncebos"),
    "portugal-fishermens-trail/alentejo": ("Private rooms", "4 nights in guesthouses and small hotels", *_BB, "Vila Nova de Milfontes, Almograve, Zambujeira do Mar and Odeceixe"),
    "portugal-fishermens-trail/algarve": ("Private rooms", "7 nights in guesthouses and small hotels", *_BB, "Towns and villages from Aljezur to Lagos"),
    "portugal-fishermens-trail/full": ("Private rooms", "12 nights in guesthouses and small hotels", *_BB, "Towns and villages from Porto Covo to Lagos"),
    "slovenia-julian-alps/lakes": ("Shared rooms or dorms", "2 nights in mountain huts", *_HALF, "Dom na Komni and Koča pri Triglavskih jezerih"),
    "slovenia-julian-alps/traverse": ("Shared rooms or dorms", "4 nights in mountain huts", *_HALF, "Vodnikov dom, Tržaška koča na Doliču, Koča pri Triglavskih jezerih and Dom na Komni"),
    "slovenia-julian-alps/summit": ("Shared rooms or dorms", "5 nights in mountain huts", *_HALF, "Vodnikov dom, Dom Planika, Tržaška koča na Doliču, Koča pri Triglavskih jezerih and Dom na Komni"),
    "peru-huayhuash/5-day": ("Tents", "3 nights camping, 1 in Huayllapa village", _ALL, "From lunch on Day 1 to breakfast on Day 5", None),
    "peru-huayhuash/8-day": ("Tents", "6 nights camping, 1 in Huayllapa village", _ALL, "From lunch on Day 1 to breakfast on Day 8", None),
    "peru-huayhuash/14-day": ("Tents and hotel rooms", "9 nights camping, 4 in a Huaraz hotel", "All meals on the trek", "Breakfast in Huaraz", None),
    "ecuador-mountaineering/chimborazo": ("Tent", "1 night at high camp", _ALL, "Included on the mountain", None),
    "ecuador-mountaineering/cotopaxi": ("Shared mountain refuge", "1 night at the José Rivas refuge", _ALL, "Included on the mountain", None),
    "ecuador-mountaineering/combined": ("Hotel, lodge, refuge and tent", "5 nights", "Most meals", "All meals at the refuge, lodge and high camp. Breakfast in Quito", "Quito, the José Rivas refuge, a mountain lodge and Chimborazo high camp"),
    "dolomites-multisport": ("Hotel rooms, 1 rifugio night", "6 nights in hotels, 1 in a mountain hut", "7 breakfasts and 5 dinners", "Lunch is on your own", "Cortina d'Ampezzo, Rifugio Lagazuoi and Val Gardena"),
    "morocco-surf-safari": ("Guesthouse rooms", "7 nights in Taghazout", "Breakfast and packed lunches", "Lunch on surf days. Dinner is on your own", None),
    "balkans-bikepacking": ("Guesthouse rooms", "13 nights in family guesthouses", *_BB, None),
}


def stats_for(t, v=None):
    return STATS.get(f'{t["slug"]}/{v["key"]}' if v else t["slug"])
