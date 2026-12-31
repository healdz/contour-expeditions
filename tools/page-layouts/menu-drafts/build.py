"""Drafts of the website's top menu for the owner to choose from (2026-12-31).

    python3 -I tools/page-layouts/menu-drafts/build.py OUT_DIR"""
import html, os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "../../.."))
sys.path.insert(0, os.path.join(REPO, "tools/site-builder"))
from trips import TRIPS

OUT = os.path.abspath(sys.argv[1])
IMG = os.path.join(REPO, "assets/img")
PHOTOS = {"hero.jpg": "dolomites-hut-to-hut-cirque.jpg", "catalog.jpg": "portugal-fishermens-trail-long-beach-card.jpg",
          "self.jpg": "swiss-via-alpina-card.jpg", "guided.jpg": "peru-huayhuash-card.jpg"}
os.makedirs(OUT, exist_ok=True)
for a, b in PHOTOS.items():
    shutil.copy(os.path.join(IMG, "photos", b), os.path.join(OUT, a))
shutil.copy(os.path.join(IMG, "favicon.svg"), os.path.join(OUT, "logo.svg"))
shutil.copy(os.path.join(IMG, "logo-name.svg"), OUT)

e = html.escape
names = lambda kind: "".join(f'<li><a href="#">{e(t["nav"])}<small>{e(t["navsub"])}</small></a></li>' for t in TRIPS if t["type"] == kind)
SELF, GUIDED = names("unguided"), names("guided")
ABOUT = "".join(f'<li><a href="#">{x}</a></li>' for x in ("About Contour Expeditions", "Contour Merchandise", "Photo Gallery"))
CHEV = '<svg class="chev" viewBox="0 0 12 8" aria-hidden="true"><path d="M1 1.5l5 5 5-5"/></svg>'
LENS = '<svg class="ic" viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5L21 21"/></svg>'
BRAND = '<a class="brand" href="#" aria-label="Contour Expeditions"><img src="logo.svg" alt=""><img class="nm" src="logo-name.svg" alt=""></a>'
drop = lambda label, items, cls="": f'<li class="dd {cls}"><button type="button" aria-expanded="false">{label}{CHEV}</button><ul class="drop">{items}</ul></li>'
link = lambda label, cls="": f'<li class="{cls}"><a href="#">{label}</a></li>'

bar1 = f'''<header class="bar b1">{BRAND}<ul class="nav">{link("Trip Catalog")}{drop("Self-Guided", SELF)}{drop("Guided", GUIDED)}{link("Customize")}{drop("About", ABOUT)}</ul>
<div class="end"><a class="round" href="#" aria-label="Search">{LENS}</a><a class="red" href="#">Contact</a></div></header>'''
bar2 = f'''<header class="b2"><div class="bar top">{BRAND}<div class="find">{LENS}<span>Search by trail, country or trip type</span></div><div class="end"><a class="red" href="#">Contact</a></div></div>
<ul class="nav row">{link("Full Trip Catalog")}{drop("Self-Guided Adventures", SELF)}{drop("Guided Expeditions", GUIDED)}{link("Customize Your Adventure")}{drop("About", ABOUT, "last")}</ul></header>'''
panel = f'''<div class="panel"><a class="pic" href="#"><img src="catalog.jpg" alt=""><b>Full Trip Catalog</b><span>See and compare every trip</span></a>
<div><a class="pic" href="#"><img src="self.jpg" alt=""><b>Self-Guided Adventures</b></a><ul>{SELF}</ul></div>
<div><a class="pic" href="#"><img src="guided.jpg" alt=""><b>Guided Expeditions</b></a><ul>{GUIDED}</ul></div></div>'''
bar3 = f'''<header class="bar b3">{BRAND}<ul class="nav"><li class="dd mega open"><button type="button" aria-expanded="true">Our Trips{CHEV}</button>{panel}</li>{link("Customize Your Adventure")}{drop("About", ABOUT)}</ul>
<div class="end"><a class="ghost" href="#">{LENS}Search</a><a class="red" href="#">Contact</a></div></header>'''

OPTIONS = [
    ("one", "Option 1: Shorter names, one row", "The same menu in the same order, with shorter names. That leaves room for bigger letters and wider gaps, so each name is easier to hit. Search becomes a round button, and Contact is red.", bar1, ""),
    ("two", "Option 2: Two rows", "The logo, a search bar and Contact are on top. The five names, unchanged, have a row of their own across the whole page. The bar takes up more of the screen: 120 pixels instead of 72.", bar2, ""),
    ("three", "Option 3: One Our Trips menu with photos", "Only three names. Our Trips opens a wide panel with the catalog, the self-guided trips and the guided trips. It looks the most striking, but the catalog is one step further away.", bar3, " tall"),
]
secs = "".join(f'<section id="{i}"><h2>{t}</h2><p>{d}</p><div class="fit"><div class="stage{c}">{b}<div class="hero"><strong>We Plan the Route,<br>You Make the Memories.</strong></div></div></div></section>' for i, t, d, b, c in OPTIONS)
with open(os.path.join(HERE, "page.html"), encoding="utf-8") as f:
    page = f.read()
with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8") as f:
    f.write(page.replace("<!--OPTIONS-->", secs))
