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
        km=39, gain=3500, longest=(1, 13, 1500, "Lauterbrunnen to Rotstockhütte"),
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
        extra=[("Driving", "450 mi <small>(725 km)</small>"), ("Longest Drive", "105 mi <small>(170 km)</small><span class=\"stat-note\">Day 7: back south to Tamraght</span>")],
        daily="2–4 hours in the water", sleep="Surf guesthouses and riads", terrain="Point breaks and beach breaks", estimate=True),
    # Figures from the itinerary
    "balkans-bikepacking": dict(
        km=695, gain=10100, longest=(12, 90, 800, "Žabljak to Foča"),
        daily="4–7 hours in the saddle", sleep="Family guesthouses", terrain="Gravel and quiet roads"),
}


def stats_for(t, v=None):
    return STATS.get(f'{t["slug"]}/{v["key"]}' if v else t["slug"])
