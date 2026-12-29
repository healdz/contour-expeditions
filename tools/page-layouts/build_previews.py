"""Builds the four trip page layout previews for the Fishermen's Trail (owner's choice pending, 2026-12-29).
Nothing here is part of the live site: the page, styles and script come from origin/main (what guests see now). All wording comes from the site generator, so re-running picks up new text.
Run from the repo root: python3 -I tools/page-layouts/build_previews.py <output folder>"""
import json, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.abspath(sys.argv[1])
sys.path.insert(0, os.path.join(REPO, "tools", "site-builder"))
sys.argv = ["build.py", REPO]
import build as B
from trip_stats import stats_for
from trip_summaries import SUMMARIES

e = B.e
LIVE = "https://contour-expeditions.com/"
SLUG = "portugal-fishermens-trail"
t = next(x for x in B.TRIPS if x["slug"] == SLUG)
V = [(v, B.variant_view(t, v)) for v in t["variants"]]
DEF = t["picker"]["default"]


def live(f):
    return subprocess.run(["git", "-C", REPO, "show", "origin/main:" + f], capture_output=True, check=True).stdout


live_html = live(f"trips/{SLUG}.html").decode()


def per(fn, tag="div"):
    return "".join(f'<{tag} class="variant" data-variant="{v["key"]}"{"" if v["key"] == DEF else " hidden"}>{fn(v, tv)}</{tag}>' for v, tv in V)


def short(v):
    return v["label"].split(" · ")


def ph(key, size="sm"):
    return B.photo(t, "", key, size) if key else f"assets/img/photos/{t['image']}"


def shot(i, cls="", big=False):
    key, alt = t["gallery"][i]
    return (f'<button class="gallery-item {cls}" type="button" data-full="{ph(key, "full")}" aria-label="View larger: {e(alt)}">'
            f'<img src="{ph(key, "full" if big else "sm")}" alt="{e(alt)}"></button>')


def stats(v, tv):
    """At a Glance and the itinerary stats in one list, without the repeats."""
    st = stats_for(tv, tv)
    day, km, gain, note = st["longest"]
    rows = [("Duration", e(tv["duration"])), ("Total Distance", B._dist(st["km"])), ("Elevation Gain", B._gain(st["gain"])),
            ("Difficulty", B.difficulty(tv["difficulty"])), ("Each Day", e(st["daily"])),
            ("Longest Day", f'{B._num(round(km * 0.621371, 1))} mi <small>Day {day}</small>'), ("High Point", B._elev(tv["max_elev"])),
            ("Terrain", e(st["terrain"])), ("Group Size", e(tv["group"])), ("Start / End", e(tv["start_end"])),
            ("Accommodation", e(tv["accommodation"])), ("Activities", e(tv["activities"]))]
    return ('<dl class="tl-stats">' + "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in rows) +
            '</dl><p class="tl-fine">Figures are approximate and may change as we finalize the route.</p>')


def days(v, tv):
    return '<div class="accordion tl-days">' + "".join(
        f'<details data-day="{i}"><summary><span class="day">Day {i}</span><span class="tl-dt"><span class="title">{e(a)}</span><span class="meta">{e(b)}</span></span></summary>'
        f'<div class="content"><p>{e(c)}</p></div></details>' for i, (a, b, c) in enumerate(tv["itinerary"], 1)) + "</div>"


def included(v, tv):
    li = lambda xs: "".join(f"<li>{e(x)}</li>" for x in xs)
    return (f'<div class="tl-inc"><div><h3>Included</h3><ul class="checklist">{li(tv["included"])}</ul></div>'
            f'<div><h3>Not Included</h3><ul class="checklist excluded">{li(tv["excluded"])}</ul></div></div>')


def pay(v, tv):
    return B.pay_facts(tv, v["price"], v["deposit"], LIVE)


FAQ = re.search(r'aria-labelledby="faq-h">.*?<div class="accordion">(.*?)</div>\s*</div>\s*</section>', live_html, re.S).group(1).replace('href="../', f'href="{LIVE}')
FAQ = f'<div class="accordion tl-faq">{FAQ}</div>'
WHY = '<div class="tl-why">' + "".join(f"<div><h3>{e(a)}</h3><p>{e(b)}</p></div>" for a, b in t["why"]) + "</div>"
MAP = '<div class="tl-map" role="img" aria-label="Map of the walk"></div><p class="tl-fine tl-mapnote">Tap a day to see its stretch of the coast. © OpenStreetMap contributors · Elevation: Copernicus DEM</p>'
CTA = f'<div class="tl-cta"><h2>Still Have <em>Questions</em>?</h2><p>Want to customize this trip to your needs? Reach out and we\'ll work with you to build your dream trip.</p><a class="btn" href="{LIVE}customize">Customize Your Adventure →</a></div>'
OVERVIEW = f'<p>{e(t["overview"])}</p>'
SUMMARY = per(lambda v, tv: f'<p class="tl-sum"><strong>{e(short(v)[0])}.</strong> {e(SUMMARIES[SLUG + "/" + v["key"]])}</p>')


def seg():
    return '<div class="tl-seg" role="group" aria-label="Choose your walk">' + "".join(
        f'<button type="button" data-pick="{v["key"]}" aria-pressed="{"true" if v["key"] == DEF else "false"}">{e(short(v)[0])}<small>{e(short(v)[1])}</small></button>' for v, _ in V) + "</div>"


def cards():
    return '<div class="tl-cards" role="group" aria-label="Choose your walk">' + "".join(
        f'<button type="button" data-pick="{v["key"]}" aria-pressed="{"true" if v["key"] == DEF else "false"}"><b>{e(short(v)[0])}<i> · </i><u>{e(short(v)[1])}</u></b><span>{e(v["name"])}</span>'
        f'<span class="tl-cp">From {v["price"]} <em>per person</em> <i class="todo">Sample</i></span></button>' for v, _ in V) + "</div>"


PANEL = f'''<section class="tl-panel" aria-label="Book this walk">
  <div class="tl-phead"><div><span class="tl-from">From</span> <strong class="js-price"></strong> <span class="tl-pp">per person</span> <span class="todo">Sample</span></div><span class="js-dep"></span></div>
  {seg()}
  <div class="tl-cal"><div class="tl-calnav"><button type="button" class="js-prev" aria-label="Previous month">‹</button><span class="hut-cal-month js-month" aria-live="polite"></span><button type="button" class="js-next" aria-label="Next month">›</button></div><div class="hut-cal-grid js-grid"></div></div>
  <p class="tl-sel js-sel" aria-live="polite"></p>
  <label class="tl-group">Group size <select class="js-group">{"".join(f'<option value="{n}"{" selected" if n == 2 else ""}>{n} {"person" if n == 1 else "people"}</option>' for n in range(1, 7))}<option value="7">7 or more</option></select></label>
  <a class="btn js-book" href="#">Reserve Your Walk →</a>
  <a class="text-link js-ask" href="#">Not ready to book? Ask a question →</a>
</section>'''


def bar(extra=""):
    return f'''<div class="tl-bar {extra}"><div class="tl-barin"><div><b class="js-name"></b><span>From <strong class="js-price"></strong> per person <i class="todo">Sample</i></span></div><button type="button" class="btn js-dates">Choose Dates</button></div></div>'''


DIALOG = '<dialog class="tl-dialog" aria-label="Choose your dates"><button type="button" class="tl-x" aria-label="Close">×</button><div class="js-slot"></div></dialog>'


def head(h, cls=""):
    return f'<h2 class="{cls}">{h}</h2>'


def layout_a():
    return f'''<main id="main" class="tl tl-a"><div class="tl-wrap">
  <div class="tl-main">
    <div class="tl-hero">{shot(0, "tl-hero-img", True)}<div class="tl-hero-t"><span class="label">Self-Guided Adventure</span><h1>{e(t["name"])}</h1><p>{e(t["subtitle"])}</p></div></div>
    <div class="tl-strip">{"".join(shot(i) for i in range(1, 5))}</div>
    <nav class="tl-nav" aria-label="On this page"><a href="#overview">Overview</a><a href="#days">Itinerary &amp; Map</a><a href="#included">Included</a><a href="#payment">Payment</a><a href="#faq">Questions</a></nav>
    <section id="overview">{head("Overview")}{OVERVIEW}{SUMMARY}{per(stats)}</section>
    <section id="days">{per(lambda v, tv: head(e(short(v)[0]) + " <em>Itinerary</em>"))}<div class="tl-two"><div>{per(days)}</div><div>{MAP}</div></div></section>
    <section id="included">{head("What's <em>Included</em>")}{per(included)}</section>
    <section id="why">{head("What This Trip <em>Is Like</em>")}{WHY}</section>
    <section id="payment">{per(pay)}</section>
    <section id="faq">{head("Common <em>Questions</em>")}{FAQ}</section>
    {CTA}
  </div>
  <aside class="tl-side">{PANEL}</aside>
</div></main>{bar("tl-bar-phone")}{DIALOG}'''


def layout_b():
    tabs = [("overview", "Overview", f'<div class="tl-ov"><div>{OVERVIEW}{SUMMARY}</div>{shot(3)}</div>{per(stats)}{WHY}'),
            ("days", "Itinerary &amp; Map", f'<div class="tl-two"><div>{per(days)}</div><div>{MAP}</div></div>'),
            ("included", "What's Included", per(included)),
            ("dates", "Dates &amp; Prices", f'<div class="tl-two tl-dp"><div>{PANEL}</div><div>{per(pay)}</div></div>'),
            ("faq", "Questions", FAQ + CTA),
            ("photos", "Photos", '<div class="tl-photos">' + "".join(shot(i, big=i == 0) for i in range(5)) + "</div>")]
    return f'''<main id="main" class="tl tl-b">
  <div class="tl-top"><img src="{ph("")}" alt="{e(t["alt"])}"><div class="tl-in"><span class="label">Self-Guided Adventure</span><h1>{e(t["name"])}</h1><p>{e(t["subtitle"])}</p></div></div>
  <div class="tl-in">{cards()}
    <div class="tl-tabs" role="tablist" aria-label="Trip details">{"".join(f'<button type="button" role="tab" id="tab-{k}" aria-controls="p-{k}" aria-selected="{"true" if i == 0 else "false"}"{"" if i == 0 else " tabindex=-1"}>{n}</button>' for i, (k, n, _) in enumerate(tabs))}</div>
    {"".join(f'<div class="tl-tab" role="tabpanel" id="p-{k}" aria-labelledby="tab-{k}"{"" if i == 0 else " hidden"}>{h}</div>' for i, (k, n, h) in enumerate(tabs))}
  </div></main>{bar()}'''


def layout_c():
    fold = lambda title, body: f'<details class="tl-fold"><summary>{title}</summary><div class="tl-foldin">{body}</div></details>'
    return f'''<main id="main" class="tl tl-c">
  <div class="tl-mapside"><div class="tl-map" role="img" aria-label="Map of the walk"></div><button type="button" class="tl-whole" hidden>Show whole walk</button><p class="tl-credit">© OpenStreetMap contributors · Elevation: Copernicus DEM</p></div>
  <div class="tl-info">
    <div class="tl-hero">{shot(0, "tl-hero-img", True)}<div class="tl-hero-t"><span class="label">Self-Guided Adventure</span><h1>{e(t["name"])}</h1><p>{e(t["subtitle"])}</p></div></div>
    <div class="tl-pad">{seg()}{SUMMARY}
    {per(lambda v, tv: head("Day by <em>Day</em>"))}
    {per(days)}
    <div class="tl-folds">
    {fold("Overview", OVERVIEW + WHY)}{fold("Trip Details", per(stats))}{fold("What's Included", per(included))}{fold("How Payment Works", per(pay))}{fold("Common Questions", FAQ)}{fold("Photos", '<div class="tl-photos">' + "".join(shot(i) for i in range(1, 5)) + "</div>")}
    </div>{CTA}</div>
    {bar("tl-bar-in")}
  </div></main>{DIALOG.replace('<div class="js-slot"></div>', '<div class="js-slot">' + PANEL + "</div>")}'''


def layout_d():
    """The current page, with the booking panel beside it, section links on top and the map next to the itinerary."""
    body = re.search(r'<main id="main">(.*)</main>', live_html, re.S).group(1).replace('="../', f'="{LIVE}')
    hero, rest = re.split(r"(?<=</section>)", body, maxsplit=1)
    i = rest.index('<section class="section cta-band')
    rest, cta = rest[:i], rest[i:]

    def swap(pattern, new, text, n):
        out, k = re.subn(pattern, new, text, flags=re.S)
        assert k == n, (pattern, k)
        return out
    n = len(V)

    def option(v, tv):  # the chosen option gets its own heading, text and stats, apart from the general overview (owner, 2026-12-29)
        return (f'<span class="label">Your Selected Option</span><h3>{e(short(v)[0])} <em>Option</em> <small>{e(short(v)[1])}</small></h3>'
                f'<p>{e(SUMMARIES[SLUG + "/" + v["key"]])}</p>{stats(v, tv)}')
    # Owner, 2026-12-29: the walks are cards at the top, as in B, so the title text says so and the Choose Your Walk section goes
    hero = swap(r'<p class="subtitle">.*?</p>', '<p class="subtitle">Choose from three options on Portugal\'s coast</p><p class="tl-herosub">See the best-known part, the southern half, or the whole trail from Porto Covo to Lagos.</p>', hero, 1)
    hero = swap(r'<div class="hero-actions">.*?</div>', "", hero, 1)  # small header: the section links right below do this job
    rest = swap(r'<section class="section" id="choose-trek".*?</section>', "", rest, 1)
    # Overview and At a Glance in one section with one stats box, as in A, keeping the photo (owner, 2026-12-29).
    # The black price box goes too: the panel shows the price and buttons.
    rest = swap(r'<hr class="route-divider">', "", rest, 1)
    rest = swap(r'<section class="section" aria-labelledby="glance-h-.*?</section>', "", rest, n)
    rest = swap(r'<span class="label">Overview</span>\s*<p class="overview">.*?</p>(\s*</div><figure.*?</figure>\s*</div>)',
                lambda m: '<h2>Overview</h2>' + OVERVIEW + m[1] + '<div class="container tl-option">' + per(option) + "</div>", rest, 1)
    rest = swap(r'<div class="trip-stats">.*?</dl>.*?</div>', "", rest, n)
    # Map instead of the itinerary photo; the separate route map section goes
    rest = swap(r'(</div>)<figure class="side-photo">(?:(?!</figure>).)*</figure>(\s*</div>\s*</div>\s*</section>\s*<section class="section" aria-labelledby="map-h-)',
                lambda m: m[1] + '<div class="side-map">' + MAP + "</div>" + m[2], rest, n)
    rest = swap(r'<section class="section" aria-labelledby="map-h-.*?</section>', "", rest, n)
    for anchor, sec, k in (('<section class="section section-panel">', "overview", 1), ('<section class="section section-panel" aria-labelledby="itin-h-', "days", n),
                           ('<section class="section section-panel" aria-labelledby="inc-h-', "included", n), ('<section class="section section-wash" aria-labelledby="dates-h-', "dates", n),
                           ('<section class="section" aria-labelledby="faq-h"', "faq", 1), ('<section class="section" id="gallery"', "photos", 1)):
        assert rest.count(anchor) == k, (sec, rest.count(anchor))
        rest = rest.replace(anchor, anchor.replace("<section", f'<section data-sec="{sec}"'))
    parts = re.split(r'(<div class="accordion itinerary">)', rest)
    for j in range(2, len(parts), 2):
        c = iter(range(1, 99))
        a, b = parts[j].split('<div class="side-map">', 1)
        parts[j] = re.sub("<details>", lambda m: f'<details data-day="{next(c)}">', a) + '<div class="side-map">' + b
    nav = "".join(f'<a href="#{k}">{h}</a>' for k, h in (("overview", "Overview"), ("days", "Itinerary &amp; Map"), ("included", "Included"), ("dates", "Dates &amp; Prices"), ("faq", "FAQ"), ("photos", "Photos")))
    out = "".join(parts)
    # The thing you book is a "trip", not a "walk" (owner, 2026-12-29). Sentences about walking itself stay.
    for a, b in (("Tap a day to see its stretch of the coast.", "Choose a day to see its stretch of the coast. Open the map to zoom in."), ("Common <em>Questions</em>", "FAQ"), ("Which walk should", "Which trip should"), ("This walk is for", "This trip is for"), ("for your walk under", "for your trip under"),
                 ("to the start of the walk", "to the start of your route"), ("what you need for the walk", "what you need for the day"), ("Map of the walk", "Map of the route")):
        assert a in out, a
        out = out.replace(a, b)
    trip = lambda x: x.replace("Choose your walk", "Choose your trip").replace("Book this walk", "Book this trip").replace("Reserve Your Walk", "Reserve Your Trip")
    return f'''<main id="main" class="tl-d">{hero}
<div class="tl-in">{trip(cards())}</div>
<div class="tl-navrow"><nav class="tl-nav tl-in" aria-label="On this page">{nav}</nav></div>
<div class="tl-wrap"><div class="tl-main">{out}</div>
<aside class="tl-side tl">{trip(PANEL)}</aside></div>
{cta}</main>{bar("tl-bar-phone")}{DIALOG.replace('class="tl-dialog"', 'class="tl-dialog tl"')}'''


MAPS = json.load(open(os.path.join(HERE, "maps", "maps.json")))
DATA = {v["key"]: {"name": short(v)[0], "days": short(v)[1], "price": v["price"], "deposit": v["deposit"], "nights": v["nights"], "value": v["value"], "map": MAPS[v["key"]]} for v, _ in V}
if os.path.isdir(OUT):
    shutil.rmtree(OUT)
os.makedirs(OUT)
used = set()


def doc(name, title, body):
    root = LIVE
    s = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex"><title>{title}</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&amp;family=Oswald:wght@400;500;600&amp;display=swap">
<link rel="stylesheet" href="assets/css/styles.css"><link rel="stylesheet" href="layouts.css"></head>
<body data-root="{root}" class="lay-{name}">{B.nav(root, "unguided")}
{body}
{B.footer(root)}
<script id="walks" type="application/json">{json.dumps(DATA, ensure_ascii=False)}</script>
<script src="assets/js/main.js"></script><script src="layouts.js"></script></body></html>'''
    s = s.replace(LIVE + "assets/", "assets/")
    s = re.sub(r'(href="' + re.escape(LIVE) + r'[^"#?]*?)(?:index)?\.html', r"\1", s)
    used.update(re.findall(r'(?:src|data-full)="(assets/[^"?]+)', s))
    open(os.path.join(OUT, name + ".html"), "w").write(s)


doc("a", "Layout A: booking panel", layout_a())
doc("b", "Layout B: tabs", layout_b())
doc("c", "Layout C: map and days", layout_c())
doc("d", "Layout D: current page with booking panel", layout_d())
for f in used | {"assets/js/main.js", "assets/css/styles.css", "assets/img/contours.svg"}:
    os.makedirs(os.path.dirname(os.path.join(OUT, f)), exist_ok=True)
    open(os.path.join(OUT, f), "wb").write(live(f))
for w in DATA:
    shutil.copy(os.path.join(HERE, "maps", f"map-{w}.jpg"), OUT)
    for x in range(16):
        shutil.copy(os.path.join(HERE, "maps", "detail", f"map-{w}-{x % 4}{x // 4}.jpg"), OUT)
for f in ("layouts.css", "layouts.js", "index.html"):
    shutil.copy(os.path.join(HERE, f), OUT)
print(len(used), "files,", OUT)
