"""FAQ answers that belong to one trip or one version of it (2026-12-30).

ANSWERS is keyed "slug/version": question -> answer. The question must be one the trip already asks (extra_faqs in trips.py,
or one of the shared ones in build.py), and only the picked version's answer shows on the page and in the app.
"How fit do I need to be?" uses the version's own `fitness` by itself, and "What support do I get on the trip?" mentions the
app only when the version's included list has it, so neither needs an entry here.
EXTRA is keyed by slug, for trips without versions: questions shown after "How fit do I need to be?".
Every fact here must match trips.py and trip_stats.py. A version's own "faqs" in trips.py wins over this file.
"""
INC = "What's included in the trip?"
SOLO = "Can I join solo?"
HALF = "What does half board mean?"
WHEN = "When is the best time to go?"
FERRATA = "Do I need via ferrata experience?"
ALTITUDE = "Does the trek include time to get used to the altitude?"
ACCLIMATIZE = "Does the climb include acclimatization days?"
_LIST = " You'll find the full list under What's Included above."
_TENT = "Yes, and it doesn't cost extra. You'll share a tent with another traveller. If you'd rather have your own, you can pay a single supplement."


def _peru(nights, meals, not_covered):
    return (f"The price covers an experienced local partner guide, a cook, donkeys and their handlers to carry the gear, {nights}, {meals}, "
            f"private transfers from Huaraz and back, and camping and park fees. It doesn't cover {not_covered}." + _LIST)


def _ecuador(night, extra="hotel nights in Quito"):
    return ("The price covers experienced local partner mountain guides, with one guide for every two climbers on the summit climb, " + night +
            f", climbing equipment, park fees and permits, and transport from Quito and back. It doesn't cover flights, {extra} or travel insurance." + _LIST)


def _rooms(what, also, not_covered):
    return f"The price covers {what}, {also}route notes, GPX files and a 24/7 support line. It doesn't cover {not_covered} or travel insurance." + _LIST


APP = "the Contour app, "
_HB = "Half board means the price includes breakfast and dinner at {where}. {more}You pay for your own lunches, snacks and drinks. "
_PICOS_HB = "The dinners are simple and filling. "
_PICOS_CASH = "The refuges sell drinks and often packed lunches. Bring cash, because most don't take cards."
_SAND = "Allow an hour for every 3 to 3.5 km. Wear trail shoes or light boots. Gaiters help keep the sand out."
_STORM = "Thunderstorms are common on summer afternoons, so start early each day."

ANSWERS = {
    "peru-huayhuash/5-day": {
        ALTITUDE: "No. You sleep at approx. 4,140 m on the first night, so you need to be used to the altitude before you start. We recommend arriving in Huaraz a few days early. You can also add our arrival and acclimatization package when you book.",
        SOLO: _TENT,
        INC: _peru("3 nights camping and 1 night in Huayllapa", "all meals from the first day's lunch to the last day's breakfast", "flights, hotel nights in Huaraz or travel insurance"),
    },
    "peru-huayhuash/8-day": {
        ALTITUDE: "No. The first camp is above 4,000 m, so we recommend arriving in Huaraz a few days early. You can also add our arrival and acclimatization package when you book. The rest day at Carhuacocha helps your body adjust before the higher passes, but it doesn't replace time in Huaraz.",
        SOLO: _TENT,
        INC: _peru("6 nights camping and 1 night in Huayllapa", "all meals from the first day's lunch to the last day's breakfast", "flights, hotel nights in Huaraz or travel insurance"),
    },
    "peru-huayhuash/14-day": {
        ALTITUDE: "Yes. You spend the first three days in Huaraz, at 3,050 m, and take two hikes to get used to the altitude: Laguna Wilcacocha (3,700 m) and Laguna 69 (4,600 m). Then you drive to the trailhead.",
        SOLO: "Yes, and it doesn't cost extra. You'll share a hotel room in Huaraz and a tent on the trek with another traveller. If you'd rather have your own, you can pay a single supplement.",
        INC: _peru("4 hotel nights in Huaraz and 9 nights camping", "all meals on the trek and breakfasts in Huaraz", "flights, transport between Lima and Huaraz, or travel insurance"),
    },
    "ecuador-mountaineering/chimborazo": {
        ACCLIMATIZE: "No. You sleep at approx. 5,300 m on the first night, so we recommend arriving in Ecuador a few days early. You can also add our four acclimatization days when you book. We see greatly improved chances of summit success with a proper acclimatization plan.",
        SOLO: _TENT, INC: _ecuador("a night at high camp with meals"),
    },
    "ecuador-mountaineering/cotopaxi": {
        ACCLIMATIZE: "No. You sleep at approx. 4,860 m on the first night, so we recommend arriving in Ecuador a few days early. You can also add our four acclimatization days when you book. We see greatly improved chances of summit success with a proper acclimatization plan.",
        SOLO: "Yes, and it doesn't cost extra. You sleep in the José Rivas refuge, which is shared with other climbers.",
        INC: _ecuador("a night at the José Rivas refuge with meals"),
    },
    "ecuador-mountaineering/combined": {
        ACCLIMATIZE: "Only between the two climbs. You climb Cotopaxi first and then have a rest day at approx. 4,000 m, which helps you prepare for Chimborazo. There are no days to get used to the altitude before Cotopaxi. If you're coming from sea level, we recommend adding our four acclimatization days. We see greatly improved chances of summit success with a proper acclimatization plan.",
        SOLO: "Yes, and it doesn't cost extra. You'll share rooms and a tent with another traveller. If you'd rather have your own, you can pay a single supplement. The refuge on Cotopaxi is shared with other climbers.",
        INC: _ecuador("five nights in a Quito hotel, a refuge, a mountain lodge and high camp, meals on the mountains", "other hotel nights in Quito"),
    },
    "dolomites-hut-to-hut/vajolet": {
        HALF: _HB.format(where="all three rifugios", more="Dinner usually has several courses. ") + "Most rifugios sell packed lunches.",
        FERRATA: "No. The climb to Passo delle Coronelle has a few short sections with cables to hold on to. You need to be comfortable with heights.",
        INC: _rooms("three nights in rifugios with half board (breakfast and dinner)", "your cable car ticket up to Ciampedie, " + APP, "flights, the local bus back to Vigo"),
    },
    "dolomites-hut-to-hut/alta-via-1": {
        FERRATA: "No. There are a few short sections with cables to hold on to.",
        INC: _rooms("your first-night hotel at Lago di Braies, and every rifugio with half board (breakfast and dinner)", "", "flights, transport to Braies and from Belluno"),
    },
    "dolomites-hut-to-hut/alta-via-2": {
        FERRATA: "Yes. There are several via ferrata sections, where you clip into a steel cable. You need some experience, and a harness, a lanyard and a helmet. The equipment isn't included, but you can rent it.",
        INC: _rooms("your first-night hotel in Bressanone, and every rifugio with half board (breakfast and dinner)", "", "flights, transport to Bressanone and from Feltre, via ferrata equipment"),
    },
    "picos-de-europa/lakes": {
        HALF: _HB.format(where="both refuges", more=_PICOS_HB) + _PICOS_CASH,
        INC: _rooms("two nights in refuges with half board (breakfast and dinner)", APP, "flights, the bus to the lakes"),
    },
    "picos-de-europa/vindio": {
        HALF: _HB.format(where="all three refuges", more=_PICOS_HB) + "Dinner on your night in Caín isn't included. " + _PICOS_CASH,
        INC: _rooms("three nights in refuges with half board (breakfast and dinner), and a night in a guesthouse in Caín", APP, "flights, the bus to the lakes, dinner in Caín"),
        WHEN: "Go between mid-June and the end of September. There can still be snow on the high passes in June, so July to September is best for this loop. From October, the days are short and the weather is less reliable.",
    },
    "picos-de-europa/grand": {
        HALF: _HB.format(where="all four refuges", more=_PICOS_HB) + "Dinners at the guesthouses in Caín, Bulnes and Poncebos aren't included. " + _PICOS_CASH,
        INC: _rooms("four nights in refuges with half board (breakfast and dinner), and three nights in village guesthouses", APP, "flights, the bus to the lakes, the Bulnes funicular, dinners at the guesthouses"),
        WHEN: "Go between late June and mid-September. There can still be snow on the high passes in June. Later in the autumn, the days are short and the weather is less reliable.",
    },
    "portugal-fishermens-trail/alentejo": {
        "How hard is the walking?": "There's little climbing, but much of the trail is soft sand, which is slow and tiring to walk on. The longest day is approx. 21.5 km, from Almograve to Zambujeira do Mar, and takes 6–7 hours. " + _SAND,
        INC: "The price covers four nights in a private room with breakfast, luggage transfers, private airport transfers, route notes, GPX files, the Contour app and a 24/7 support line. It doesn't cover flights, lunches, dinners or travel insurance." + _LIST,
    },
    "portugal-fishermens-trail/algarve": {
        "How hard is the walking?": "Some of the trail is soft sand, which is slow and tiring to walk on, and the path climbs in and out of valleys and coves. The hardest day is the last one, from Salema to Lagos. It's approx. 22.5 km with approx. 570 m of climbing, and takes 6–7 hours. " + _SAND,
        INC: "The price covers seven nights in a private room with breakfast, luggage transfers, private airport transfers, route notes, GPX files, the Contour app and a 24/7 support line. It doesn't cover flights, lunches, dinners or travel insurance." + _LIST,
    },
    "portugal-fishermens-trail/full": {
        "How hard is the walking?": "Much of the trail is soft sand, which is slow and tiring to walk on. The first half has little climbing. The second half goes in and out of valleys and coves. The two longest days are approx. 22.5 km each, and take 6–7 hours: Odeceixe to Aljezur, and Salema to Lagos. " + _SAND,
        INC: "The price covers twelve nights in a private room with breakfast, luggage transfers, private airport transfers, route notes, GPX files, the Contour app and a 24/7 support line. It doesn't cover flights, lunches, dinners or travel insurance." + _LIST,
    },
    "slovenia-julian-alps/lakes": {
        FERRATA: "No. The path down to the Savica waterfall on the last day is steep and rocky, with steps and cables in places, so you need to be steady on your feet.",
        INC: _rooms("two nights in huts with half board (breakfast and dinner)", "", "flights, luggage transfer"),
        WHEN: "Go between late June and the end of September. " + _STORM,
    },
    "slovenia-julian-alps/traverse": {
        FERRATA: "No. On Day 2, parts of the path below Triglav have big drops beside them, with metal pegs and cables to hold on to. You need to be comfortable with heights. This trek doesn't include the via ferrata to the summit.",
        INC: _rooms("four nights in huts with half board (breakfast and dinner)", "", "flights, luggage transfer"),
        WHEN: "Go between July and mid-September, when every hut is open. There can still be snow on the high paths in July. " + _STORM,
    },
    "slovenia-julian-alps/summit": {
        FERRATA: "Yes, or you can add a local partner guide for the summit day. The route to the top of Triglav is a via ferrata, with big drops on both sides of the last ridge. You need a harness, a via ferrata lanyard and a helmet. They aren't included, but we can arrange rental.",
        INC: _rooms("five nights in huts with half board (breakfast and dinner)", APP, "flights, luggage transfer, via ferrata equipment"),
        WHEN: "Go between July and mid-September, when every hut is open. There can still be snow on the high paths in July. " + _STORM,
    },
}

EXTRA = {
    "morocco-surf-safari": [
        ("Can beginners join?", "This trip isn't planned for beginners. The guide chooses beaches for people who already catch unbroken waves on their own. If you're newer to surfing, contact us before you book and we'll find out whether we can arrange lessons."),
        ("When is the best time to go?", "The trip runs from October to March, when this coast gets its best swell."),
    ],
    "dolomites-multisport": [
        ("Do I need climbing or cycling experience?", "You don't need any climbing or via ferrata experience. Partner guides teach you, and the equipment is included. For the Sella Ronda, you need to be comfortable riding a bike on mountain roads. You can choose a road bike or an e-bike."),
    ],
    "balkans-bikepacking": [
        ("What kind of bike do I need?", "You need a gravel bike with bags, because the route mixes gravel tracks and quiet roads. You can bring your own, or rent a gravel bike and bags from us as an add-on. If your bike breaks on the trip, we can put you in touch with a local mechanic."),
    ],
}


SUPPORT = "What support do I get on the trip?"


def support(x):
    """The support answer on every unguided trip, for a trip or one version of it. It mentions the app only if the included list does."""
    return ("You travel only with the people you came with, and at your own pace. We give you route notes and GPX tracks, which are map files you can follow on a phone or GPS watch. You can also call our 24/7 support line and reach our team. "
            + ("The Contour app, which launches for the 2027 season, also shows your route and where you are on a map that works offline. " if any("Contour app" in i for i in x["included"]) else "")
            + "If something changes, we can rebook accommodation, arrange transfers, or coordinate with local rescue services.")


def answers(t, v):
    """Every answer that is this version's own: its fitness, then this file, then the version's own faqs in trips.py."""
    return {"How fit do I need to be?": v["fitness"], **ANSWERS.get(f'{t["slug"]}/{v["key"]}', {}), **v.get("faqs", {})}
