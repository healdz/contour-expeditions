"""One-off generator for the Contour Expeditions static HTML. Run: python3 build.py <site_dir>"""
import datetime
import html
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from trips import TRIPS
import payments
from trip_stats import stats_for, STAY, check as check_figures
import trip_faqs
from trip_summaries import SUMMARIES
import trip_emails
import catalog

SITE = sys.argv[1]
# The merchandise shop. False brings back the "coming soon" page.
SHOP_OPEN = True   # on the website since 2026-12-30 (owner); nothing can be ordered until SHOP_ORDERS is filled in
GUIDED = [t for t in TRIPS if t["type"] == "guided"]
# Self-guided order (owner, 2026-12-17): Via Alpina first, then Dolomites, then the rest. Used by the listing, nav and footer columns.
_UNGUIDED_FIRST = ["swiss-via-alpina", "dolomites-hut-to-hut"]
UNGUIDED = sorted((t for t in TRIPS if t["type"] == "unguided"),
                  key=lambda t: _UNGUIDED_FIRST.index(t["slug"]) if t["slug"] in _UNGUIDED_FIRST else len(_UNGUIDED_FIRST))
YEAR = 2026
EMAIL = "info@contour-expeditions.com"
SUPPORT_EMAIL = "support@contour-expeditions.com"  # shown to visitors after a form is sent
PHONE = "+1 (970) 279-3439"  # Google Voice (calls and texts), set 2026-12-17
PHONE_TEL = "+19702793439"
# Our own accounts. Fill in a link and its icon shows on every page (footer, contact, About) and in the search data.
SOCIAL_LINKS = {"Instagram": "https://www.instagram.com/contourexpeditions/", "Facebook": "https://www.facebook.com/profile.php?id=61598448144455", "LinkedIn": "https://www.linkedin.com/company/contourexpeditions/"}
WHATSAPP_TEL = "19704569659"  # owner's original number, WhatsApp link only (owner, 2026-12-17)
# FormSubmit (formsubmit.co) delivers all three site forms to this inbox. After activation, swap the
# address for the random string FormSubmit emails you, so the address isn't exposed to bots.
FORM_KEY = "501e7757-ae7f-4cae-9336-b7fbf7a89f18"  # Web3Forms access key for info@ (public by design)
VER = 180
ICON_VER = 2  # raise when the favicons change, so browsers and bookmarks fetch the new ones
SITE_URL = "https://contour-expeditions.com/"
DEFAULT_OG = "assets/img/photos/home-hero.jpg"
SITEMAP = []
PRIVACY_NOTE = '<p class="field-hint form-privacy">We use your details only to reply and plan your trip. See our <a class="text-link" href="privacy.html">Privacy Policy</a>.</p>\n            '
LEGAL_UPDATED = {  # "Last updated" on each policy page; change a page's date when its wording changes
    "terms": "January 1, 2027",
    "cancellation-policy": "January 1, 2027",
    "privacy": "January 1, 2027",
}


def abs_url(path):
    return SITE_URL + ("" if path == "index.html" else path[:-5] if path.endswith(".html") else path)


def clean_links(doc):
    """Drop .html from internal page links (GitHub Pages serves /about for about.html)."""
    import re
    doc = re.sub(r'href="((?:\.\./)*|/)?index\.html', lambda m: 'href="' + (m.group(1) or "./"), doc)
    return re.sub(r'href="(?!https?:|mailto:)([^"?#]*?)\.html(?=[?#"])', r'href="\1', doc)


def jsonld(data):
    return '\n  <script type="application/ld+json">' + json.dumps(data, ensure_ascii=False, indent=2).replace("</", "<\\/") + '</script>'


PROVIDER = {"@type": "TravelAgency", "@id": SITE_URL + "#organization", "name": "Contour Expeditions", "url": SITE_URL,
            "logo": SITE_URL + "assets/img/favicon-512.png",
            "address": {"@type": "PostalAddress", "addressLocality": "Golden", "addressRegion": "CO", "addressCountry": "US"}}

def img(t, root, size="full"):
    name = t.get("image") if size == "full" else t.get("thumb")
    if name:
        return f'{root}assets/img/photos/{name}'
    return f'{root}assets/img/placeholders/{t["slug"]}.svg'
e = html.escape

# ----------------------------------------------------------------- placeholders
def placeholder(name, label, sky, mist, ground, seed, w=1600, h=1000):
    rnd = random.Random(seed)
    layers = []
    for i, (base, amp, col, op) in enumerate([(0.42, 0.22, ground, 0.45), (0.55, 0.18, ground, 0.7), (0.7, 0.14, ground, 1)]):
        pts, x = [], 0
        y = base * h
        while x <= w:
            pts.append(f"{x},{y:.0f}")
            x += rnd.randint(60, 160)
            y = max(h * 0.15, min(h * 0.92, y + rnd.uniform(-amp, amp) * h * 0.6))
        pts.append(f"{w},{y:.0f}")
        layers.append(f'<polygon points="0,{h} {" ".join(pts)} {w},{h}" fill="{col}" fill-opacity="{op}"/>')
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{sky}"/><stop offset="1" stop-color="{mist}"/></linearGradient></defs>
<rect width="{w}" height="{h}" fill="url(#g)"/>
<circle cx="{rnd.randint(int(w*0.55), int(w*0.85))}" cy="{int(h*0.22)}" r="{int(h*0.07)}" fill="#fff" fill-opacity="0.55"/>
{"".join(layers)}
<text x="{w-40}" y="{h-36}" text-anchor="end" font-family="Arial, sans-serif" font-size="22" letter-spacing="4" fill="#fff" fill-opacity="0.7">PHOTO PLACEHOLDER · {e(label.upper())}</text>
</svg>
'''
    with open(os.path.join(SITE, "assets/img/placeholders", name), "w") as f:
        f.write(svg)

def make_placeholders():
    for i, t in enumerate(TRIPS):
        if "colors" not in t: continue
        placeholder(f"{t['slug']}.svg", t["name"], *t["colors"], seed=i + 1)
    extra = [
        ("home-hero.svg", "Expedition hero", ("#4f5d6a", "#d6dde3", "#222a31")),
        ("guided.svg", "Guided trips", ("#6a5d58", "#e8ddd6", "#2e2522")),
        ("unguided.svg", "Self-guided trips", ("#58706a", "#dbe6e2", "#22302c")),
        ("customize.svg", "Custom expedition", ("#6c6a85", "#e2e0ec", "#2b2a3a")),
        ("about.svg", "Our team in the field", ("#7a6f5c", "#ece6da", "#332d22")),
        ("team-1.svg", "Founder", ("#8b97a1", "#e6eaed", "#3b444b")),
        ("team-2.svg", "Expedition lead", ("#8f9a8a", "#e8ece5", "#3c4537")),
        ("team-3.svg", "Trip designer", ("#9c8f86", "#efe9e4", "#463c35")),
    ]
    for i, (n, lbl, cols) in enumerate(extra):
        placeholder(n, lbl, *cols, seed=100 + i, h=1000 if "team" not in n else 1600)

# ------------------------------------------------------------------- partials
import re as _re
_IDX = open(os.path.join(SITE, "index.html")).read()
LOGO_H, LOGO_F = _re.findall(r'<svg viewBox="0 0 40 40" aria-hidden="true"><defs><clipPath id="logo-hex-[hf]">.*?</svg>', _IDX)[:2]
LOGO_OLD = '''<svg viewBox="0 0 40 40" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="1.6"><path d="M20 3c9 0 17 6 17 16s-7 18-17 18S3 30 3 20 11 3 20 3z"/><path d="M20 9c6 0 11 4 11 10s-5 12-11 12S9 26 9 20s5-11 11-11z" opacity=".75"/><path d="M21 15c3 0 5 2 5 5s-3 6-6 6-5-3-5-6 3-5 6-5z" opacity=".55"/></g><circle cx="21" cy="20.5" r="2" fill="#c8553d"/></svg>'''
CHEV = '<svg class="chev" width="10" height="10" viewBox="0 0 10 10" aria-hidden="true"><path d="M1 3l4 4 4-4" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>'
ICON_IG = '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5" fill="none" stroke="currentColor" stroke-width="1.8"/><circle cx="12" cy="12" r="4" fill="none" stroke="currentColor" stroke-width="1.8"/><circle cx="17.5" cy="6.5" r="1.2" fill="currentColor"/></svg>'
ICON_FB = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14 8h3V4h-3c-2.8 0-4.5 1.8-4.5 4.6V11H7v4h2.5v6h4v-6H17l.5-4h-4V8.8c0-.5.3-.8.5-.8z" fill="currentColor"/></svg>'
ICON_LI = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9h3.6v11H4zM5.8 3.6a2.1 2.1 0 1 1 0 4.2 2.1 2.1 0 0 1 0-4.2zM10 9h3.4v1.5c.6-1 1.8-1.8 3.5-1.8 3 0 4.1 1.9 4.1 5V20h-3.6v-5.6c0-1.6-.5-2.5-1.8-2.5-1.4 0-2 1-2 2.5V20H10z" fill="currentColor"/></svg>'
SOCIAL_ICONS = {"Instagram": ICON_IG, "Facebook": ICON_FB, "LinkedIn": ICON_LI}

# The About menu (owner, 2026-12-29): (row attributes, page, label)
ABOUT_ITEMS = [("", "about.html", "About Contour Expeditions<span>Who we are and how we work</span>"),
               ("", "merchandise.html", "Contour Merchandise<span>Clothing, hats, mugs and stickers</span>" if SHOP_OPEN else "Contour Merchandise<span>Coming soon</span>"),
               ("", "photo-gallery.html", "Photo Gallery<span>Photos from all our trips</span>")]


MAGNIFIER = '<svg width="20" height="20" viewBox="0 0 20 20" aria-hidden="true"><circle cx="8.5" cy="8.5" r="6" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M13 13l5 5" stroke="currentColor" stroke-width="1.8"/></svg>'
ENVELOPE = '<svg width="20" height="20" viewBox="0 0 20 20" aria-hidden="true"><path d="M2 4.5h16v11H2z M2 5l8 6 8-6" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg>'  # in the Contact box (owner, 2026-12-29)

def nav(root, active):
    # Search is written twice: in the menu before Contact on wide screens, and beside the menu button on small ones (styles.css shows one).
    # Clicking the name opens the page; hovering, or the small arrow on touch screens and keyboards, opens the list (owner, 2026-12-29).
    def dd(key, title, href, items):
        cur = ' class="has-dropdown is-current"' if active == key else ' class="has-dropdown"'
        rows = "".join(f'<li{c}><a href="{root}{h}">{a}</a></li>' for c, h, a in items)
        return f'''<li{cur}>
          <a class="nav-top" href="{root}{href}">{title}</a><button class="dropdown-toggle" aria-expanded="false" aria-controls="dd-{key}" aria-label="{title}: show the list">{CHEV}</button>
          <ul class="dropdown" id="dd-{key}">
            {rows}
          </ul>
        </li>'''
    def trip_items(trips, href, label):
        return [(' class="dropdown-all"', href, f"{label} →")] + [("", f'trips/{t["slug"]}.html', f'{e(t["nav"])}<span>{e(t["navsub"])}</span>') for t in trips]
    def link(key, href, label, extra=""):
        cur = ' aria-current="page"' if active == key else ""
        return f'<li{extra}><a href="{root}{href}"{cur}>{label}</a></li>'
    return f'''<a class="skip-link" href="#main">Skip to content</a>
  <header class="site-header">
    <div class="container">
      <a class="brand" href="{root}index.html" aria-label="Contour Expeditions home">
        {LOGO_H}
        <img class="brand-name" src="{root}assets/img/logo-name.svg" width="110" height="38" alt="">
      </a>
      <a class="nav-search" href="{root}trip-catalog.html" aria-label="Search our trips">{MAGNIFIER}<span>Search</span></a>
      <button class="nav-toggle" aria-expanded="false" aria-controls="primary-nav" aria-label="Menu">
        <svg width="22" height="22" viewBox="0 0 22 22" aria-hidden="true"><path d="M2 6h18M2 11h18M2 16h18" stroke="currentColor" stroke-width="1.8"/></svg>
      </button>
      <nav class="primary-nav" id="primary-nav" aria-label="Main">
        <ul>
          {link("catalog", "trip-catalog.html", "Trip Catalog")}
          {dd("unguided", "Self-Guided", "self-guided-trips.html", trip_items(UNGUIDED, "self-guided-trips.html", "About Self-Guided Adventures"))}
          {dd("guided", "Guided", "guided-trips.html", trip_items(GUIDED, "guided-trips.html", "About Guided Expeditions"))}
          {link("customize", "customize.html", "Customize Your Adventure")}
          {dd("about", "About", "about.html", ABOUT_ITEMS)}
          <li class="nav-cta nav-find"><a class="nav-search" href="{root}trip-catalog.html" aria-label="Search our trips">{MAGNIFIER}<span>Search</span></a></li>
          {link("contact", "contact.html", ENVELOPE + "Contact", ' class="nav-cta nav-contact"')}
        </ul>
      </nav>
    </div>
  </header>'''

BASE_CITY = "Golden, Colorado"


def socials():
    """Round icons for the accounts in SOCIAL_LINKS. An account without a link yet doesn't show."""
    icons = "".join(f'\n            <a href="{url}" target="_blank" rel="noopener" aria-label="Contour Expeditions on {name}">{SOCIAL_ICONS[name]}</a>'
                    for name, url in SOCIAL_LINKS.items() if url)
    return f'''<div class="socials">{icons}
          </div>'''


def footer(root):
    tiles = "".join(f'<a href="{root}trips/{t["slug"]}.html"><img src="{img(t, root, "thumb")}" alt="" loading="lazy"><span>{e(t["name"])}</span></a>' for t in UNGUIDED + GUIDED)
    tiles += f'<a class="tile-custom" href="{root}customize.html"><img src="{root}assets/img/photos/home-customize-peak.jpg" alt="" loading="lazy"><span>Customize Your Adventure</span></a>'
    g = "".join(f'<li><a href="{root}trips/{t["slug"]}.html">{e(t["name"])}</a></li>' for t in GUIDED)
    u = "".join(f'<li><a href="{root}trips/{t["slug"]}.html">{e(t["name"])}</a></li>' for t in UNGUIDED)
    return f'''<footer class="site-footer">
    <div class="container">
      <div class="footer-index" aria-label="Expedition index">{tiles}</div>
      <div class="footer-grid">
        <div>
          <a class="brand" href="{root}index.html">{LOGO_F}<img class="brand-name" src="{root}assets/img/logo-name.svg" width="110" height="38" alt="Contour Expeditions"></a>
          <p class="footer-tagline">We Plan the Route,<br>You Make the Memories.</p>
          <p class="footer-base">Based in {BASE_CITY}</p>
          {socials()}
          <p class="footer-app-h">Get the Contour app</p>
          {store_badges(root, "footer-stores")}
        </div>
        <div>
          <h4>Self-Guided Adventures</h4>
          <ul>{u}</ul>
        </div>
        <div>
          <h4>Guided Expeditions</h4>
          <ul>{g}</ul>
        </div>
        <div>
          <h4>Explore</h4>
          <ul>
            <li><a href="{root}customize.html">Customize Your Adventure</a></li>
            <li><a href="{root}trip-catalog.html">Our Full Trip Catalog</a></li>
            <li><a href="{root}about.html">About Contour Expeditions</a></li>
            <li><a href="{root}merchandise.html">Contour Merchandise</a></li>
            <li><a href="{root}photo-gallery.html">Photo Gallery</a></li>
            <li><a href="{root}contact.html">Contact</a></li>
            <li><a href="mailto:{EMAIL}">{EMAIL}</a></li>
            <li><a href="tel:{PHONE_TEL}">{PHONE}</a></li>
          </ul>
        </div>
      </div>
      <div class="footer-bottom">
        <span>© {YEAR} Contour Expeditions • All rights reserved</span>
        <span class="footer-legal"><a href="{root}terms.html">Booking Terms</a> · <a href="{root}cancellation-policy.html">Cancellation Policy</a> · <a href="{root}privacy.html">Privacy</a></span>
        <span class="scale-bar" aria-hidden="true"><span class="bar"><i></i><i></i><i></i><i></i></span> 0 — 10 KM · N ↑</span>
      </div>
    </div>
  </footer>'''

def page(path, title, desc, active, body, head_extra="", scripts_extra="", root=None, og_image=DEFAULT_OG, ld=None, index=True):
    if path in ZOOM_PAGES:
        body = zoom_photos(body)
    # Titles are never in italics, not even one word (owner, 2026-12-29).
    if _re.search(r"<h([1-6])\b[^>]*>(?:(?!</h\1>).)*<(?:em|i)\b", body, _re.S):
        raise SystemExit(f"{path}: a title has italics (<em> or <i>). Take them out.")
    depth = path.count("/")
    root = root if root is not None else "../" * depth
    if not path.startswith("trips/"):
        body += closing_bar(path, root)
    full_title = f"{title} | Contour Expeditions" if title else "Contour Expeditions | Guided & Self-Guided Adventure Travel"
    doc = f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(full_title)}</title>
  <meta name="description" content="{e(desc)}">
  <meta property="og:title" content="{e(full_title)}">
  <meta property="og:description" content="{e(desc)}">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Contour Expeditions">
  <meta property="og:url" content="{abs_url(path)}">
  <meta property="og:image" content="{SITE_URL + og_image}">
  <meta property="og:image:alt" content="{e(full_title)}">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="canonical" href="{abs_url(path)}">{"" if index else chr(10) + '  <meta name="robots" content="noindex">'}{jsonld(ld) if ld else ""}
  <meta name="robots" content="max-image-preview:large">
  <link rel="icon" href="/favicon.ico?v={ICON_VER}" sizes="48x48">
  <link rel="icon" href="/assets/img/favicon-96.png?v={ICON_VER}" type="image/png" sizes="96x96">
  <link rel="icon" href="/assets/img/favicon-192.png?v={ICON_VER}" type="image/png" sizes="192x192">
  <link rel="icon" href="/assets/img/favicon.svg?v={ICON_VER}" type="image/svg+xml">
  <link rel="apple-touch-icon" href="/apple-touch-icon.png?v={ICON_VER}">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&amp;family=Oswald:wght@400;500;600&amp;display=swap">{head_extra}
  <link rel="stylesheet" href="{root}assets/css/styles.css?v={VER}">
</head>
<body data-root="{root}">
  {nav(root, active)}

  <main id="main">
{body}
  </main>

  {footer(root)}
{scripts_extra}
  <script src="{root}assets/js/main.js?v={VER}"></script>
</body>
</html>
'''
    doc = clean_links(doc)
    if index:
        SITEMAP.append(path)
    out = os.path.join(SITE, path)
    os.makedirs(os.path.dirname(out) or SITE, exist_ok=True)
    with open(out, "w") as f:
        f.write(doc)

# ------------------------------------------------------------------- components
DIFFICULTY = {1: "Easy", 2: "Moderate", 3: "Moderate–Challenging", 4: "Challenging", 5: "Strenuous"}


def difficulty(n):
    rings = "".join(f'<circle cx="{6 + i*13}" cy="9" r="5" fill="{"#c8553d" if i < n else "none"}" stroke="{"#c8553d" if i < n else "#b9c0c6"}" stroke-width="1.5"/>' for i in range(5))
    return f'<span class="difficulty"><svg viewBox="0 0 64 18" role="img" aria-label="Difficulty {n} of 5">{rings}</svg>{DIFFICULTY[n]}</span>'

def badge(t):
    return f'<span class="badge badge-{t["type"]}">{"Guided" if t["type"] == "guided" else "Self-Guided"}</span>'

def trip_card(t, root):
    return f'''<a class="trip-card" href="{root}trips/{t["slug"]}.html">
            <div class="media"><img src="{img(t, root, "thumb")}" alt="{e(t["name"])}" loading="lazy">{badge(t)}</div>
            <div class="body">
              <span class="coords">{t["coords"]} · {t["max_elev"]}</span>
              <h3>{e(t["name"])}</h3>
              <p>{e(t["card"])}</p>
              <div class="facts"><span>{t["duration"]}</span><span>Difficulty {t["difficulty"]}/5</span>{"<span>Acclimatization add-on</span>" if t.get("addon") else ""}</div>
              <div class="price"><strong>From {t["price"]} <small>per person</small></strong><span>View trip →</span></div>
            </div>
          </a>'''

def variant_card(t, key, root, heading, image=None):
    """A home-page card for one version of a multi-version trip, linking to its #key."""
    v = next(x for x in t["variants"] if x["key"] == key)
    return f'''<a class="trip-card" href="{root}trips/{t["slug"]}.html#{key}">
            <div class="media"><img src="{root + "assets/img/photos/" + image if image else img(t, root, "thumb")}" alt="{e(heading)}" loading="lazy">{badge(t)}</div>
            <div class="body">
              <span class="coords">{t["coords"]} · {v["max_elev"]}</span>
              <h3>{e(heading)}</h3>
              <p>{e(v["blurb"])}</p>
              <div class="facts"><span>{v["duration"]}</span><span>Difficulty {v["difficulty"]}/5</span>{"<span>Acclimatization add-on</span>" if v.get("addon") else ""}</div>
              <div class="price"><strong>{v["price"]} <small>per person</small></strong><span>View trip →</span></div>
            </div>
          </a>'''


# Home page "Signature Routes" (owner, 2026-12-16): one Huayhuash version, Chimborazo,
# Via Alpina, Morocco, Dolomites Hut to Hut, and the 8-day Fishermen's Trail instead of the
# Huayhuash Full Circuit (owner, 2026-12-29). (slug, version key or None, card heading, card photo)
FEATURED = [
    ("swiss-via-alpina", None, None, None),
    ("dolomites-hut-to-hut", "vajolet", "Vajolet Towers Hut to Hut", None),
    ("portugal-fishermens-trail", "algarve", "Fishermen's Trail, Algarve Coast", None),
    ("morocco-surf-safari", None, None, None),
    ("peru-huayhuash", "5-day", "Huayhuash Highlights Trek", None),
    ("ecuador-mountaineering", "chimborazo", "Chimborazo Climb", "ecuador-mountaineering-chimborazo-sm.jpg"),
]


def faq_intro(t, root):
    """Under the FAQ heading: a short text and a red button to Ask About a Trip, with the picked option filled in (owner, 2026-12-29)."""
    btn = lambda v=None: f'<a class="btn" data-ask href="{root}contact.html?trip={(v or t).get("value") or t["slug"]}#contact-form">Contact Us →</a>'
    return f'''<div class="tl-faq-intro">
          <p>These are some of the common questions we get. If there's something you'd like to know that isn't covered here, or you want to discuss anything in more detail, please reach out.</p>
          {vpanels(t, btn) if t.get("variants") else btn()}
        </div>'''


# The dark bar at the bottom of every page except the trip pages, which have trip_cta() (owner, 2026-12-29).
# A title, then one or two pairs of text and button (link, label); each button sits under its own text (owner). A new page needs a line here, or the build stops.
_CUSTOM = ("customize.html", "Customize Your Adventure")
_ASK = ("contact.html#contact-form", "Get in Touch")
_CATALOG = ("trip-catalog.html", "See the Full Trip Catalog")
_BUILD = "Build your trip from scratch, or customize one of our existing trips to get more out of your travels."
_DREAM = "Have something else in mind? We can customize one of our trips for you, or build a new one from scratch."  # owner, 2026-12-29
CLOSING_BARS = {
    "index": ("Have a Question?", "Ask us about a trip, your dates or anything else.", _ASK),
    "self-guided-trips": ("Have Questions?", "Ask us how a self-guided trip works, what we take care of, or which one would suit you.", _ASK),
    "guided-trips": ("Have Questions?", "Ask us how a guided trip works, what's included, or which one would suit you.", _ASK),
    "trip-catalog": ("Still Have Questions?", "Want to customize a trip to your needs? Reach out and we'll work with you to build your dream trip.", _CUSTOM),
    "photo-gallery": ("Found a Place You Like?", "Search all our trips by country, length, dates and difficulty.", _CATALOG, _DREAM, _CUSTOM),
    "merchandise": ("Planning Your Next Trip?", "Search all our trips by country, length, dates and difficulty.", _CATALOG),  # the catalog, not Customize (owner, 2026-12-31)
    "about": ("Still Have Questions?", "Still have questions about our trips or how we work?", _ASK, _DREAM, _CUSTOM),
    "customize": ("Not Sure Where to Start?", "You don't need a plan yet. Call, email or message us, and we'll talk it through with you.", ("contact.html", "Get in Touch")),
    "contact": ("Have a Trip in Mind?", _BUILD, _CUSTOM),
    "waitlist": ("Hoping to Travel Sooner?", "Tell us when you'd like to go. We can customize one of our other trips, or build a new one from scratch.", _CUSTOM),
    "reserve": ("Questions Before You Book?", "If anything about the trip, the dates or the payment isn't clear, ask us first.", _ASK),
    "booking-confirmed": ("Questions About Your Booking?", "Tell us your name and your trip, so we can find your booking.", _ASK),
    "order": ("Questions About Your Order?", "Tell us your order number, and we'll help you.", _ASK),
    "terms": ("Questions About These Terms?", "If anything on this page isn't clear, ask us before you book.", _ASK),
    "cancellation-policy": ("Need to Change or Cancel a Trip?", "Contact us, or ask us if anything on this page isn't clear.", _ASK),
    "privacy": ("Questions About Your Details?", "Ask us what we keep and how we use it.", _ASK),
    "404": ("Still Can't Find It?", "Tell us what you were looking for, and we'll point you to it.", _ASK),
}


def closing_bar(path, root):
    name = path[:-5]
    if name not in CLOSING_BARS:
        raise SystemExit(f"{path}: add a closing bar for this page to CLOSING_BARS.")
    title, *pairs = CLOSING_BARS[name]
    tab = ' data-booking-ask target="_blank" rel="noopener"' if name == "reserve" else ""  # the booking's trip goes along, and a half-filled booking stays open
    pairs = "".join(f"""
        <p>{e(text)}</p>
        <div class="cta-btns"><a class="btn" href="{root}{href}"{tab}>{label} →</a></div>""" for text, (href, label) in zip(pairs[::2], pairs[1::2]))
    return f'''
    <section class="section cta-band" aria-label="What to do next">
      <div class="container">
        <h2>{e(title)}</h2>{pairs}
      </div>
    </section>'''


def trip_cta(t, root):
    """The dark bar at the bottom of a trip page (owner's wording and format, 2026-12-29). Both buttons carry the picked option along."""
    def links(kind):
        def one(v=None):
            if kind == "ask":
                return f'<a class="btn" data-ask href="{root}contact.html?trip={(v or t).get("value") or t["slug"]}#contact-form">Get in Touch →</a>'
            return f'<a class="btn" data-customize href="{root}customize.html?trip={(v or t).get("value") or t["slug"]}">Customize Your Adventure →</a>'
        return vpanels(t, one) if t.get("variants") else one()
    return f'''    <section class="section cta-band" aria-label="Questions and custom trips">
      <div class="container">
        <h2>Still Have Questions About This Trip?</h2>
        <p>Still have questions about the details?</p>
        <div class="cta-btns">{links("ask")}</div>
        <p>Not exactly what you're dreaming of? Reach out and we can customize this trip to fit what you're looking for or build an entirely new one from scratch.</p>
        <div class="cta-btns">{links("custom")}</div>
      </div>
    </section>'''

# ------------------------------------------------------------------- pages
def photo(t, root, key, size="sm"):
    name = t["slug"] + (f"-{key}" if key else "")
    if not key:
        return f"{root}assets/img/photos/{t['image']}"
    if size != "sm" and not os.path.exists(os.path.join(SITE, "assets/img/photos", name + ".jpg")):
        size = "sm"  # no full-size file for this photo: the viewer opens the smaller one
    return f"{root}assets/img/photos/{name}{'-sm' if size == 'sm' else ''}.jpg"


def side_photo(t, root, section):
    # optional extras: CSS object-position for the crop, then an aspect ratio for tall photos
    key, alt, *extra = t["photos"][section]
    css = [f"{prop}: {val}" for prop, val in zip(("object-position", "aspect-ratio"), extra)]
    style = f' style="{"; ".join(css)}"' if css else ""
    return (f'<figure class="side-photo"><button class="photo-open" type="button" data-full="{photo(t, root, key, "full")}" aria-label="View larger: {e(alt)}">'
            f'<img{style} src="{photo(t, root, key)}" alt="{e(alt)}" loading="lazy"></button></figure>')


def photo_credits(t):
    """Credits for photos used under an open licence (e.g. Wikimedia Commons): title, author, licence, source page, licence link."""
    if not t.get("credits"):
        return ""
    items = "; ".join(f'<a href="{src}" rel="noopener">{e(title)}</a> by {e(by)}, ' + (f'<a href="{lic_url}" rel="license noopener">{lic}</a>' if lic_url else lic)
                      for title, by, lic, src, lic_url in t["credits"])
    return f'    <div class="container"><p class="photo-credits">Photos from Wikimedia Commons, cropped and resized: {items}.</p></div>\n'


def gallery(t, root):
    items = "\n".join(f'''          <button class="gallery-item" type="button" data-full="{photo(t, root, k, "full")}" aria-label="View larger: {e(alt)}">
            <img src="{photo(t, root, k) if k else photo(t, root, "", "full")}" alt="{e(alt)}" loading="lazy">
          </button>''' for k, alt in t["gallery"])
    return f'''    <section class="section" id="gallery" aria-labelledby="gallery-h">
      <div class="container">
        <h2 id="gallery-h">Photos</h2>{vpanels(t, lambda v: option_line(t, v)) if t.get("variants") else ""}
        <div class="gallery">
{items}
        </div>
      </div>
    </section>

'''


def cal_body(closed="Closed", full="Fully booked"):
    return f'''
          <p class="hut-cal-summary" aria-live="polite">Loading availability…</p>
          <div class="hut-cal-nav">
            <button type="button" class="hut-cal-prev" aria-label="Previous month">‹</button>
            <span class="hut-cal-month"></span>
            <button type="button" class="hut-cal-next" aria-label="Next month">›</button>
          </div>
          <div class="hut-cal-grid"></div>
          <ul class="hut-cal-legend">
            <li><i class="available"></i>Available</li>
            <li><i class="full"></i>{full}</li>
            <li><i class="closed"></i>{closed}</li>
          </ul>'''


def departure_av(v):
    """Calendar settings for one trip version: hut beds if it has them, else scheduled (sample) departures."""
    if v.get("availability"):
        return v["availability"]
    return {"data": f"/assets/data/{v['value']}.json", "nights": v["nights"], "short": v["short"]}


def has_calendar(v):
    """Whether a trip version has dates to show in a calendar."""
    return bool(v.get("departures") or v.get("availability"))


def date_fields(t, v=None, checkout=False):
    """Start/end date fields for the booking and enquiry forms, with a pop-up availability calendar.

    The checkout has no message box on this step, so its "Don't see your dates?" lines link to the contact form (owner, 2026-12-23)."""
    av = departure_av(v) if v else t["availability"]
    slug = v["value"] if v else t["slug"]
    days = av["nights"] + 1
    if v and not v.get("availability"):
        note = f'Choose one of the dates our groups leave. This {noun(t)} takes {days} days, so we fill in the end date for you.'
        body = cal_body("No departure", "Fully booked")
    else:
        note = f'Huts are open {av.get("season", "June through September")}. This trip takes {days} days and {av["nights"]} nights, so we fill in the end date for you.'
        if av.get("note"):
            note += f'</p>\n              <p class="date-fields-note">{e(av["note"])}'
        body = cal_body()
    if checkout:
        ask = f'<a class="text-link" data-booking-ask target="_blank" rel="noopener" href="contact.html?trip={slug}#contact-form">Tell us when you&#39;re looking to go</a> and we may be able to help.'
        ask_dialog = ask
    else:
        ask = "Tell us when you're looking to go in your message and we may be able to help."
        ask_dialog = "Close this and tell us when you'd like to go in your message. We may be able to help."
    return f'''
            <div class="date-fields" data-trip="{slug}" data-trip-short="{e(av["short"])}" hidden>
              <div class="form-row">
                <div class="field"><label for="f-start-{slug}">Start date</label>
                  <input class="date-input" id="f-start-{slug}" name="start date" placeholder="Select start date" readonly aria-haspopup="dialog"></div>
                <div class="field"><label for="f-end-{slug}">End date</label>
                  <input class="date-input" id="f-end-{slug}" name="end date" placeholder="Select end date" readonly aria-haspopup="dialog"></div>
              </div>
              <p class="date-fields-note">{note}</p>
              <p class="date-fields-note">Don't see your dates? {ask}</p>
              <dialog class="date-dialog" aria-labelledby="dd-title-{slug}">
                <div class="hut-cal hut-cal-picker" data-src="{av["data"]}" data-trip="{slug}" data-nights="{av["nights"]}">
                  <div class="hut-cal-head">
                    <h3 id="dd-title-{slug}">Available Dates</h3>
                    <button type="button" class="date-dialog-close" aria-label="Close">×</button>
                  </div>{body}
                  <p class="hut-cal-selection" aria-live="polite">Choose an available start date.</p>
                  <p class="cal-help">Don't see your dates? {ask_dialog}</p>
                  <div class="date-dialog-actions">
                    <button type="button" class="btn btn-outline btn-small date-cancel">Cancel</button>
                    <button type="button" class="btn btn-small date-apply" disabled>Select Dates</button>
                  </div>
                </div>
              </dialog>
            </div>'''


import datetime as _dt


def noun(t):
    """Word for one version of a multi-version trip: trek, climb..."""
    return t.get("picker", {}).get("noun", "Trek").lower()


def variant_view(t, v):
    """A trip dict with one trek version's fields laid over it."""
    tv = {**t, **v, "price_confirmed": v.get("price_confirmed", False)}  # confirmed per version, never inherited
    by_label = {}
    for lat, lng, label in t["route"]:
        by_label.setdefault(label, [lat, lng, label])
    tv["route"] = [by_label[l] for l in v["route"]]
    tv["loop"] = None if v.get("no_loop") else [[lat, lng] for lat, lng, _ in t["route"]]
    tv["dates"] = []
    tv["option"] = option_line(t, v)
    return tv


def pp(price):
    """Make sure a price string says it is per person."""
    if price.endswith(" pp"):
        return price[:-3] + " per person"
    return price if "per person" in price or not price.startswith("$") else price + " per person"


def departure_rows(v):
    """(label, price, status, iso start) for each sample departure of a trek version."""
    out = []
    for iso, spots in v["departures"]:
        a = _dt.date.fromisoformat(iso)
        b = a + _dt.timedelta(days=v["nights"])
        label = f'{a:%b} {a.day} – {b:%b} {b.day}, {b.year}'
        out.append((label, v["price"] + " USD per person", "waitlist" if spots == 0 else "limited" if spots <= 3 else "available", iso))
    return out


def _usd(x):
    return int(x.replace("$", "").replace(",", "").replace("+", ""))


def waitlist_href(root, value):
    """The trip's waitlist form (owner, 2026-12-29). No #form at the end, so guests see why there's a waitlist first."""
    return f"{root}waitlist.html?trip={value}"


def booking_options(t, v, root):
    """Booking options for a trek version, like the Via Alpina table: the season, the add-on, and next season."""
    if v.get("dates") is not None:
        return [(e(d), e(pp(p)), st, waitlist_href(root, v["value"]) if st == "waitlist" else f'{root}reserve.html?trip={v["value"]}#booking-form')
                for d, p, st in v["dates"]]
    today = _dt.date.today().isoformat()
    starts = sorted(_dt.date.fromisoformat(d) for d, _ in v["departures"] if d >= today)
    out = []
    if starts:
        a, b = starts[0], starts[-1]
        season = f"{a:%b} – {b:%b} {b.year}" if a.year == b.year else f"{a:%b} {a.year} – {b:%b} {b.year}"
        noun = (t.get("picker") or {}).get("noun", "trek").lower()
        out.append((f"{e(season)}: any group departure",
                    f'{v["price"]} USD per person', "available",
                    f'{root}reserve.html?trip={v["value"]}#booking-form'))
        ad = t.get("addon_info")
        if ad and v.get("addon"):
            total = _usd(v["price"]) + _usd(ad["price"])
            out.append((f'{e(season)}: {noun} plus {e(ad["name"])} ({ad["days"]} extra days)',
                        f"${total:,} USD per person", "available",
                        f'{root}reserve.html?trip={v["value"]}&amp;addon=1#booking-form'))
        nxt = b.year + 1
    else:
        nxt = _dt.date.today().year + 1
    out.append((f"{nxt} season", "TBD", "waitlist", waitlist_href(root, v["value"])))
    return out


def _num(x):
    return f"{x:,.1f}".rstrip("0").rstrip(".") if isinstance(x, float) else f"{x:,}"


def _dist(km):
    return f'{_num(round(km * 0.621371, 1) if km < 20 else round(km * 0.621371))} mi <small>({_num(km)} km)</small>'


def _gain(m):
    return f'+{round(m * 3.28084, -1):,.0f} ft <small>(+{m:,} m)</small>'


def _elev(text):
    """'2,840 m' or 'approx. 150 m' -> feet first, metres beside; anything else unchanged."""
    import re
    m = re.match(r"^(approx\. )?([\d,]+) m$", str(text).strip())
    if not m:
        return e(text)
    metres = int(m.group(2).replace(",", ""))
    return f'{"approx. " if m.group(1) else ""}{round(metres * 3.28084, -1):,.0f} ft <small>({metres:,} m)</small>'


def transport_line(t, root):
    """One line under the itinerary: how to get there, and a link to ask us to arrange transport."""
    g = t.get("getting_there")
    if not g:
        return ""
    return (f'\n        <p class="itin-transport"><strong>Getting there:</strong> {e(g["fly"])} '
            f'<a class="text-link" data-ask href="{root}contact.html?trip={t.get("value") or t["slug"]}&amp;help=transport#contact-form">Ask us to arrange transport →</a></p>')


def pay_facts(t, price, deposit, root):
    """"How Payment Works" on every trip (owner, 2026-12-23): under the prices beside a calendar, or beside the prices when there is none. Mirrors the Terms and the cancellation policy."""
    due = 60 if t["type"] == "guided" else 45
    rows = [("To book", f"{deposit} deposit per person."),
            ("Balance", f"The rest is due {due} days before your start date."),
            ("Discount code", "If you have one, it comes off your balance, not your deposit. If you pay in full, it comes off that payment."),
            ("If you cancel", f'Full refund 90 or more days before you start. After that, see our <a href="{root}cancellation-policy.html">cancellation policy</a>.'),
            ("Change of dates", "If something comes up, we'll work with you to move your dates as availability allows, or push your trip to a future year.")]
    items = "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in rows)
    return f'''        <div class="pay-facts">
          <h3>How Payment Works</h3>
          <dl>{items}</dl>
        </div>
'''


def vspans(t, texts):
    """Inline text that changes with the selected trek version: texts[True] for versions with the add-on, texts[False] for those that include it."""
    default = t["picker"]["default"]
    return "".join(f'<span class="variant" data-variant="{v["key"]}"{"" if v["key"] == default else " hidden"}>{texts[bool(v.get("addon"))]}</span>' for v in t["variants"])


def vblocks(t, texts):
    """Block-level version of vspans: one div per trek version, only the selected one shown."""
    default = t["picker"]["default"]
    return "".join(f'<div class="variant" data-variant="{v["key"]}"{"" if v["key"] == default else " hidden"}>{texts[bool(v.get("addon"))]}</div>' for v in t["variants"])


def vpanels(t, fn):
    """One block per trek version, built by fn(version); only the picked one shows."""
    default = t["picker"]["default"]
    return "".join(f'<div class="variant" data-variant="{v["key"]}"{"" if v["key"] == default else " hidden"}>{fn(v)}</div>' for v in t["variants"])


def addon_section(t, default):
    ad = t["addon"]
    days = "\n".join(f'''          <details>
            <summary><span class="day">Day {i}</span><span class="title">{e(a)}</span><span class="meta">{e(b)}</span></summary>
            <div class="content"><p>{e(c)}</p></div>
          </details>''' for i, (a, b, c) in enumerate(ad["plan"], 1))
    inc = "".join(f"<li>{e(x)}</li>" for x in ad["included"])
    ctas = ""
    for v in t["variants"]:
        hid = "" if v["key"] == default else " hidden"
        if v.get("addon"):
            ctas += f'''
            <div class="variant" data-variant="{v["key"]}"{hid}>
              <p class="addon-price">{ad["price"]} <small>USD per person · {ad["days"]} days before your {ad.get("noun", "trek")}</small> <span class="todo">Sample</span></p>
              <a class="btn" href="../reserve.html?trip={v["value"]}&amp;addon=1#booking-form">Add It When You Book →</a>
            </div>'''
        else:
            ctas += f'''
            <div class="variant" data-variant="{v["key"]}"{hid}>
              <p class="addon-price">Included <small>in the {v["label"].replace(" Days", "-day")} {ad.get("noun", "trek")}. No need to add it.</small></p>
              <a class="btn" href="../reserve.html?trip={v["value"]}#booking-form">Reserve the {v["label"].replace(" Days", "-Day")} {ad.get("noun", "trek").title()} →</a>
            </div>'''
    # Its own section with its own link at the top of the page (owner, 2026-12-29)
    return f'''<section class="section" data-sec="acclimatization" aria-labelledby="accl-h">
      <div class="container">
        <h2 id="accl-h">Acclimatization</h2>{vpanels(t, lambda v: option_line(t, v))}
        <h3>{e(ad["name"])}{vspans(t, {True: " – Optional", False: " – Included"})}</h3>
        {vblocks(t, {True: f'<p class="lead">{e(ad["text"])}</p>', False: f'<p class="lead">{e(ad["text_included"])}</p>'})}
        <div class="grid grid-2 addon-grid">
          <div>
            <h3>Why It Helps</h3>
            <p>{e(ad["why"])}</p>
            <h3>{e(ad.get("plan_title", "The Three Days"))}</h3>
            <div class="accordion itinerary">
{days}
            </div>
            {vblocks(t, {True: f'<p class="map-note">{e(ad["timing"])}</p>', False: ""})}
          </div>
          <aside class="addon-callout addon-box">
            <h3>What the Add-On Includes</h3>
            <ul class="checklist">{inc}</ul>{ctas}
          </aside>
        </div>
      </div>
    </section>'''


def hero_photos_btn(t, root):
    """A "View photos" button on a trip hero that opens the photo viewer (trips with real photos only)."""
    if not t.get("image"):
        return ""
    alt = t.get("alt", t["name"] + " landscape")
    return f'''<button class="hero-photos photo-open" type="button" data-full="{img(t, root)}" data-alt="{e(alt)}"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="9" cy="10" r="1.6"/><path d="M21 16l-5-5-8 8"/></svg>View Photos</button>
'''


def option_names(t, v):
    """(name, length) of a trip version for its card, the panel and the headings: "Lakes Loop", "3 Days"."""
    a, _, b = v["label"].partition(" · ")
    return (a, b) if b else (v["name"], v["label"])


def option_line(t, v):
    """The picked option under every section heading of a trip page (owner, 2026-12-29). Trips without versions have none."""
    name, days = option_names(t, v)
    return f'<h3 class="tl-optname">{e(name)} <small>{e(days)}</small></h3>'


def stats_box(t, root):
    """At a Glance and the itinerary stats in one list (owner, 2026-12-29). Figures in trip_stats.py; rows without a figure are left out."""
    st = stats_for(t, t if t.get("variants") else None) or {}
    extra = dict(st.get("extra", []))
    rooms, rooms_more, meals, meals_more, when = STAY[f'{t["slug"]}/{t["key"]}' if t.get("variants") else t["slug"]]
    small = lambda a, b: f'{e(a)}<span class="stat-note">{e(b)}</span>'
    rows = [("Duration", e(t["duration"])), ("Accommodation", small(rooms, rooms_more)), ("Meals Included", small(meals, meals_more)),
            ("Difficulty", difficulty(t["difficulty"]) + f'<span class="stat-note">{e(st["level"])}</span>')]
    if st.get("km"):
        rows.append(("Total Distance", _dist(st["km"])))
    if st.get("gain"):
        rows.append(("Elevation Gain", _gain(st["gain"])))
    if st.get("daily"):
        rows.append(("Each Day", e(st["daily"])))
    if st.get("longest") and (st["longest"][1] or st["longest"][2]):
        day, km, gain, _ = st["longest"]
        far = f"{_num(round(km * 0.621371, 1))} mi" if km else f"+{round(gain * 3.28084, -1):,.0f} ft"
        rows.append(("Longest Day", f"{far} <small>Day {day}</small>"))
    rows += list(extra.items())
    rows.append(("High Point", _elev(t["max_elev"])))
    if st.get("terrain"):
        rows.append(("Terrain", e(st["terrain"])))
    rows.append(("Start / End", e(t["start_end"])))
    rows.append(("When to Go", e(when)))
    note = "Figures are approximate and may change as we finalize the route." if st.get("estimate") else "Figures are approximate."
    out = '<dl class="tl-stats">' + "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in rows) + f'</dl><p class="tl-fine">{note}</p>'
    if t.get("altitude_note"):
        out += f'<p class="altitude-note"><strong>Altitude:</strong> {e(t["altitude_note"])}</p>'
    return out


def map_data(slug):
    """Traced routes that have our own zoomable map: assets/data/maps/<slug>.json (tools/page-layouts/site_maps.js)."""
    f = os.path.join(SITE, "assets/data/maps", slug + ".json")
    return json.load(open(f)) if os.path.exists(f) else {}


def route_panel(t, root):
    """The map beside the itinerary: our own map if the route is traced, else the approximate one."""
    label = f'Map of the {e(t["name"])} route'
    if t.get("key") in map_data(t["slug"]):
        return (f'<div class="side-map"><div class="tl-map" data-key="{t["key"]}" data-src="{root}assets/data/maps/{t["slug"]}.json" data-img="{root}assets/img/maps/{t["slug"]}-" role="group" aria-label="{label}"></div>'
                '<p class="tl-fine">Choose a day to see it on the map. Open the map to zoom in. The route is approximate, so don\'t use it to find your way. © OpenStreetMap contributors · Elevation: Copernicus DEM</p></div>')
    loop = f' data-loop="{e(json.dumps(t["loop"]))}"' if t.get("loop") else ""
    focus = f' data-focus="{json.dumps(t["map_focus"])}"' if t.get("map_focus") else ""
    fit = ' data-fit="route"' if t.get("map_fit") == "route" else ""
    return (f'<div class="side-map"><div class="route-box"><div class="route-map" data-route="{e(json.dumps(t["route"], ensure_ascii=False))}"{loop}{focus}{fit} role="group" aria-label="{label}"></div>'
            '<div class="tl-zoom"><button type="button" class="tl-big" aria-label="Open a larger map"><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M12 3h5v5M17 3l-6 6M8 17H3v-5M3 17l6-6"/></svg></button></div></div>'
            f'<p class="tl-fine">This map shows the approximate route. Don\'t use it to find your way.{(" " + t.get("loop_note", "The faint line shows the full circuit.")) if loop else ""}</p></div>')


def itinerary_section(t, root, sfx=""):
    ad = t.get("addon_info") if t.get("addon") else None
    book = f'{root}reserve.html?trip={t.get("value") or t["slug"]}&amp;addon=1#booking-form'
    note = (f'<p class="itin-addon"><strong>Optional add-on:</strong> spend {ad["days"]} days getting used to the altitude in {ad.get("place", "Huaraz")} before Day 1 '
            f'({ad["price"]} per person). <a class="text-link" href="{book}">Add it when you book →</a></p>') if ad else ""
    days = "\n".join(f'''          <details data-day="{i}">
            <summary><span class="day">Day {i}</span><span class="title">{e(title)}</span>{f'<span class="meta">{e(meta)}</span>' if meta else ""}</summary>
            <div class="content">{"".join(f"<p>{e(x)}</p>" for x in text.split(chr(10) * 2))}</div>
          </details>''' for i, (title, meta, text) in enumerate(t["itinerary"], 1))
    return f'''    <section class="section" data-sec="itinerary" aria-labelledby="itin-h{sfx}">
      <div class="container">
        <h2 id="itin-h{sfx}">Itinerary</h2>{t.get("option", "")}
        {note}<div class="media-split media-split-wide">
        <div class="accordion itinerary">
{days}
        </div>{route_panel(t, root)}
        </div>{transport_line(t, root)}
      </div>
    </section>'''


def included_section(t, root, photos, sfx=""):
    inc = "".join(f"<li>{e(x)}</li>" for x in t["included"]) + t.get("inc_extra", "")
    exc = "".join(f"<li>{e(x)}</li>" for x in t["excluded"]) + t.get("exc_extra", "")
    return f'''    <section class="section" data-sec="included" aria-labelledby="inc-h{sfx}">
      <div class="container">
        <h2 id="inc-h{sfx}">What's Included</h2>{t.get("option", "")}
        <div class="{"media-split media-split-reverse" if "included" in photos else ""}">{side_photo(t, root, "included") if "included" in photos else ""}
        <div class="grid grid-2">
          <div><h3>Included</h3><ul class="checklist">{inc}</ul></div>
          <div><h3>Not Included</h3><ul class="checklist excluded">{exc}</ul></div>
        </div>
        </div>
      </div>
    </section>'''


def dates_section(t, root, sfx="", variant=None):
    """Prices and how payment works. The calendar itself is in the booking panel."""
    # The photo beside "How Payment Works" (owner, 2026-12-29): every trip needs a "dates" photo
    pics = {**t.get("photos", {}), **((variant or {}).get("photos") or {})}
    value = t.get("value") or t["slug"]
    status_label = {"available": "Available", "limited": "Limited", "waitlist": "Waitlist"}
    if variant:
        options = [(label, e(p), s, href) for label, p, s, href in booking_options(t, variant, root)]
    else:
        options = [(e(d), e(pp(p)), s, waitlist_href(root, value) if s == "waitlist" else f'{root}reserve.html?trip={value}#booking-form') for d, p, s in t["dates"]]
    rows = "".join(f'''
              <tr>
                <td>{label}</td>
                <td>{price}</td>
                <td><span class="status status-{s}">{status_label[s]}</span></td>
                <td><a class="btn btn-small {"btn-outline" if s == "waitlist" else ""}" href="{href}">{"Waitlist" if s == "waitlist" else "Reserve"} →</a></td>
              </tr>''' for label, price, s, href in options)
    av = variant.get("availability") if variant else t.get("availability")
    contact = f'{root}contact.html?trip={value}#contact-form'
    if av:
        when = (f"The huts on this route are open from <strong>{av.get('season', 'June through September')}</strong>. A start date shows as available in the calendar when every hut has enough beds for your group on the nights you need them."
                + (f' {e(av["note"])}' if av.get("note") else ""))
    elif variant and variant.get("departures"):
        when = "The calendar shows the dates our groups leave. Choose your group size, then select a highlighted date to see how many places are left."
    else:
        when = ""
    when = f'<p class="tl-when">{when + " " if when else ""}Don\'t see your dates? <a class="text-link" data-ask href="{contact}">Tell us when you\'re looking to go</a> and we may be able to help.</p>'
    return f'''    <section class="section" data-sec="dates-prices" aria-labelledby="dates-h{sfx}">
      <div class="container">
        <h2 id="dates-h{sfx}">Dates &amp; Prices{"" if t.get("price_confirmed") else ' <span class="todo">Sample dates</span>'}</h2>{t.get("option", "")}
        <div class="dates-layout dates-layout-plain">
        <div class="dates-main">
        <div class="table-wrap">
          <table class="dates-table">
            <thead><tr><th scope="col">Dates</th><th scope="col">Price</th><th scope="col">Availability</th><th scope="col"><span class="visually-hidden">Book</span></th></tr></thead>
            <tbody>{rows}
            </tbody>
          </table>
        </div>
        {when}
        </div>
        <div class="pay-split">
        {side_photo({"slug": t["slug"], "photos": pics}, root, "dates")}
{pay_facts(t, t["price"], t["deposit"], root).rstrip()}
        </div>
        </div>
      </div>
    </section>'''


def panel_calendar(t, v=None):
    """What the booking panel's calendar shows for a trip or version: live beds or places (src), any start date in a
    season (windows) or fixed start dates (starts). None means waitlist only."""
    x = v or t
    if (v and has_calendar(v)) or x.get("availability"):
        av = departure_av(v) if v else t["availability"]
        return {"src": "../" + av["data"].lstrip("/"), **({"note": av["note"]} if av.get("note") else {})}
    return x.get("start_dates")


def booking_panel(t):
    """(panel, bar for small screens, dialog, data) on every trip page (owner, 2026-12-29)."""
    vs = t.get("variants")
    ad = t.get("addon")
    opts = {}
    for v in vs or [t]:
        name, days = option_names(t, v) if vs else (t["name"], t["duration"])
        nights = v.get("nights") or int(_re.match(r"\d+", t["duration"])[0]) - 1
        opts[v["key"] if vs else "trip"] = {
            "name": name, "days": days, "price": v["price"], "deposit": v.get("deposit", t["deposit"]), "nights": nights, "value": v.get("value", t["slug"]), "alias": v.get("alias", []),
            "ok": bool(v.get("price_confirmed")), "cal": panel_calendar(t, v if vs else None),
            **({"soon": v["soon"]} if v.get("soon") else {}), **({"addon": {"price": ad["price"], "days": ad["days"]}} if ad and v.get("addon") else {})}
    default = t["picker"]["default"] if vs else "trip"
    d = opts[default]
    sample = f'<span class="todo tl-sample"{" hidden" if d["ok"] else ""}>Sample</span>'
    seg = ""
    if vs:
        def btn(v):
            a, b = v["label"].split(" · ") if " · " in v["label"] else (v["label"], v["name"])
            return f'<button type="button" data-pick="{v["key"]}" aria-pressed="{"true" if v["key"] == default else "false"}">{e(a)}<small>{e(b)}</small></button>'
        seg = f'<div class="tl-seg" role="group" aria-label="Choose your trip">{"".join(btn(v) for v in vs)}</div>'
    top = t.get("max_group", 10)
    sizes = "".join(f'<option value="{n}"{" selected" if n == 2 else ""}>{n} {"person" if n == 1 else "people"}</option>' for n in range(1, min(top, 6) + 1)) + ('<option value="7">7 or more</option>' if top > 6 else "")
    panel = f'''<section class="tl-panel" aria-label="Book this trip" data-default="{default}">
        <div class="tl-phead"><div><span>From</span> <strong class="tl-price">{d["price"]}</strong> <span>per person</span> {sample}</div><span class="tl-dep">{d["deposit"]} deposit per person</span></div>
        {seg}
        <div class="tl-cal"><div class="tl-calnav"><button type="button" class="tl-prev" aria-label="Previous month">‹</button><span class="hut-cal-month tl-month" aria-live="polite"></span><button type="button" class="tl-next" aria-label="Next month">›</button></div><div class="hut-cal-grid tl-grid"></div>
        <ul class="hut-cal-legend" hidden><li><i class="available"></i>Available</li><li><i class="full"></i>Fully booked</li><li><i class="closed"></i>Closed</li></ul></div>
        <p class="tl-sel" aria-live="polite"></p>
        <details class="tl-nights" hidden><summary></summary><ul></ul></details>
        <label class="tl-group">Group size <select class="tl-size">{sizes}</select></label>
        <label class="tl-check" hidden><input type="checkbox" class="tl-addon"><span></span></label>
        <a class="btn tl-book" href="../reserve.html?trip={d["value"]}#booking-form">Reserve Your Trip →</a>
        <p class="tl-note" hidden></p>
        <a class="text-link tl-ask" data-ask href="../contact.html?trip={d["value"]}#contact-form">Not ready to book? Ask a question →</a>
      </section>'''
    bar = f'''<div class="tl-bar tl-bar-phone"><div class="tl-barin"><div><b class="tl-name">{e(d["name"])} · {e(d["days"])}</b><span>From <strong class="tl-price">{d["price"]}</strong> per person {sample}</span></div><button type="button" class="btn tl-dates">Choose Dates</button></div></div>
    <dialog class="tl-dialog" aria-label="Choose your dates"><button type="button" class="tl-x" aria-label="Close">×</button></dialog>
    <script type="application/json" id="trip-options">{json.dumps(opts, ensure_ascii=False).replace("</", "<\\/")}</script>
    <noscript><style>.variant[hidden]{{display:block}}.tl-cal,.tl-group{{display:none}}</style></noscript>'''
    return panel, bar


def option_cards(t):
    """The trip options, inside the bottom of the header picture, which runs down to the section links."""
    default = t["picker"]["default"]
    out = ""
    for v in t["variants"]:
        name, days = option_names(t, v)
        line = v["name"] if v["name"] != name else v.get("card_line", "")
        sample = "" if v.get("price_confirmed") else ' <i class="todo">Sample</i>'
        out += (f'<button type="button" data-pick="{v["key"]}" aria-pressed="{"true" if v["key"] == default else "false"}"><b>{e(name)}<i> · </i><u>{e(days)}</u></b><span>{e(line)}</span>'
                f'<span class="tl-cp">From {v["price"]} <em>per person</em>{sample}</span></button>')
    return f'<div class="tl-in"><div class="tl-cards" role="group" aria-label="Choose your trip">{out}</div></div>'


def build_trip(t):
    root = "../"
    photos = t.get("photos", {})
    guided = t["type"] == "guided"
    variants = t.get("variants")
    faqs = [
        ("How fit do I need to be?", t["fitness"]),
        ("Can I join solo?" if guided else "Can I do this trip solo?",
         "Yes, and it doesn't cost extra. You'll share a room with another traveller. If you'd rather have your own, you can pay a single supplement." if guided
         else t.get("solo_faq", "Yes, but we recommend going with at least one other person for safety. Solo travellers pay the same price per person as everyone else.")),
    ]
    if variants:
        ex = t["extra_faqs"]
        faqs = [ex[0],
                faqs[0],
                faqs[1],
                ("What's included in the trip?", t.get("included_faq") or "The price covers a certified local partner guide, a cook, donkeys and their handlers to carry the gear, all meals on the trek, private transfers and camping fees. It doesn't cover flights or travel insurance. You'll find the full list for your trek under What's Included above."),
                ] + ex[1:]
    else:
        faqs.append(("What's included in the trip?", "The price includes: " + "; ".join(x[0].lower() + x[1:] for x in t["included"][:3]) + "; and more. It doesn't cover flights or travel insurance. You'll find the full list under What's Included above."))
        faqs[1:1] = trip_faqs.EXTRA.get(t["slug"], [])
    if not guided:
        faqs.append((trip_faqs.SUPPORT, "" if variants else trip_faqs.support(t)))
    faqs += [
        ("What happens after I book?", "We send you a welcome pack with your packing list, travel details and suggestions for training. About 8 weeks before you leave, we also have a planning call with you to go through the trip."),
        ("What's your cancellation policy?", "You get your full deposit back if you cancel 90 days or more before departure. After that, what you get back depends on how close to the start you cancel. If something comes up, we'll work with you to move your dates as availability allows. You can read the details in our Cancellation and Refund Policy."),
    ]
    # A version can answer a question its own way (trip_faqs.py): only the picked version's answer shows
    mine = {v["key"]: {**({} if guided else {trip_faqs.SUPPORT: trip_faqs.support(v)}), **trip_faqs.answers(t, v)} for v in variants or []}
    unknown = {q for a in mine.values() for q in a} - {q for q, _ in faqs}
    if unknown:
        raise SystemExit(f'trip_faqs.py: {t["slug"]} has no question called {", ".join(sorted(unknown))}')
    own = [q for q, _ in faqs if any(q in a for a in mine.values())]
    faq_html = "\n".join(f'''          <details>
            <summary><span class="title">{e(q)}</span></summary>
            <div class="content">{vpanels(t, lambda v: "<p>" + e(mine[v["key"]].get(q, a)) + "</p>") if q in own else "<p>" + e(a).replace("Cancellation and Refund Policy", f'<a class="text-link" href="{root}cancellation-policy.html">Cancellation and Refund Policy</a>') + "</p>"}</div>
          </details>''' for q, a in faqs)

    kind = "Guided Expedition" if guided else "Self-Guided Adventure"
    ad = t.get("addon")

    if variants:
        default = t["picker"]["default"]
        views = []
        for v in variants:
            tv = variant_view(t, v)
            tv["addon_info"] = ad
            if ad and v.get("addon"):
                tv["exc_extra"] = f'<li class="addon-link"><a href="#acclimatization">{e(ad["name"])}: optional add-on, {ad["price"]} per person. See details →</a></li>'
            elif ad:
                tv["inc_extra"] = f'<li class="addon-link"><a href="#acclimatization">{e(ad["name"])} ({ad["days"]} days) is included. See details →</a></li>'
            views.append((v, tv))
        per = lambda fn: "\n".join(f'    <div class="variant" data-variant="{v["key"]}"{"" if v["key"] == default else " hidden"}>\n{fn(v, tv)}\n    </div>' for v, tv in views)
        about = per(lambda v, tv: stats_box(tv, root))
        over_text = per(lambda v, tv: f'{option_line(t, v)}<p>{e(SUMMARIES[t["slug"] + "/" + v["key"]])}</p>')
        days_html = per(lambda v, tv: itinerary_section(tv, root, "-" + v["key"]))
        inc_html = per(lambda v, tv: included_section(tv, root, photos if "photos" not in v else v["photos"], "-" + v["key"]))
        dates_html = per(lambda v, tv: dates_section(tv, root, "-" + v["key"], v))
    else:
        about = stats_box(t, root)
        over_text = f'<p>{e(SUMMARIES[t["slug"]])}</p>'
        days_html, inc_html, dates_html = itinerary_section(t, root), included_section(t, root, photos), dates_section(t, root)
    # The itinerary photo made way for the map, so it goes in the gallery if it wasn't there
    shown = [k for k, _ in t.get("gallery", [])]
    spare = []
    for x in [photos] + [v.get("photos", {}) for v in variants or []]:
        if "itinerary" in x and x["itinerary"][0] not in shown:
            shown.append(x["itinerary"][0]); spare.append(tuple(x["itinerary"][:2]))
    tg = {**t, "gallery": list(t.get("gallery", [])) + spare}
    anchor = lambda i: f'<div id="{i}" class="tl-anchor"></div>'
    nav = "".join(f'<a href="#{k}">{h}</a>' for k, h in (("overview", "Overview"), ("itinerary", "Itinerary &amp; Map"), ("included", "Included"), ("acclimatization", "Acclimatization"), ("dates-prices", "Dates &amp; Prices"), ("faq", "FAQ"), ("gallery", "Photos"))
                  if (k != "gallery" or tg["gallery"]) and (k != "acclimatization" or t.get("addon")))
    panel, bar = booking_panel(t)
    # The picture describes the whole area, the Overview only the picked option (owner, 2026-12-29)
    sub = f'<p class="tl-area">{e(t["overview"])}</p>'
    if variants:
        sub += '\n        <p class="tl-pick">Pick from the following options:</p>'
    body = f'''    <div class="tl-d{"" if variants else " tl-single"}"><section class="hero">
      <img{f' style="object-position: {t["hero_pos"]}"' if t.get("hero_pos") else ""} src="{img(t, root)}" alt="{e(t.get("alt", t["name"] + " landscape"))}">
      <div class="container">
        <span class="label">{kind}</span>
        <h1>{e(t["name"])}</h1>
        <div class="hero-meta coords"><span>{t["coords"]}</span><span>Max elev. {t["max_elev"]}</span><span>{t["duration"]}</span></div>
        {sub}
{hero_photos_btn(t, root)}      </div>
      {option_cards(t) if variants else ""}
    </section>
    <div class="tl-navrow"><nav class="tl-nav tl-in" aria-label="On this page">{nav}</nav></div>
    <div class="tl-wrap"><div class="tl-main">
    {anchor("overview")}<section class="section" data-sec="overview" aria-labelledby="over-h">
      <div class="container{" media-split" if "overview" in photos else ""}">
        <div><h2 id="over-h">Overview</h2>{over_text}</div>{side_photo(t, root, "overview") if "overview" in photos else ""}
      </div><div class="container">{about}</div>
    </section>

    {'<div class="container tl-wide">' + side_photo(t, root, "wide") + "</div>" + chr(10) + "    " if "wide" in photos else ""}{anchor("itinerary")}{days_html}

    {anchor("included")}{inc_html}

    {anchor("acclimatization") + addon_section(t, default) + chr(10) + chr(10) + "    " if t.get("addon") else ""}{anchor("dates-prices")}{dates_html}

    {anchor("faq")}<section class="section" data-sec="faq" aria-labelledby="faq-h">
      <div class="container">
        <h2 id="faq-h">FAQ</h2>{vpanels(t, lambda v: option_line(t, v)) if variants else ""}
        {faq_intro(t, root)}
        <div class="accordion">
{faq_html}
        </div>
      </div>
    </section>

{gallery(tg, root).replace('<section class="section" id="gallery"', '<section class="section" id="gallery" data-sec="gallery"') if tg["gallery"] else ""}{photo_credits(t)}    </div>
    <aside class="tl-side">{panel}</aside></div>
{trip_cta(t, root)}
    {bar}</div>'''
    traced = map_data(t["slug"])
    leaflet = not all(v["key"] in traced for v in variants) if variants else True

    leaflet_css = '\n  <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" integrity="sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY=" crossorigin="">'
    leaflet_js = '  <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js" integrity="sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo=" crossorigin=""></script>'
    url = abs_url(f"trips/{t['slug']}.html")
    seen, stops = set(), []
    for lat, lng, label in t["route"]:
        if label not in seen:
            seen.add(label); stops.append(label)
    ld = {
        "@context": "https://schema.org",
        "@type": "TouristTrip",
        "name": f"{t['name']}: {t['subtitle']}" if ":" not in t["name"] else t["name"],
        "description": t["overview"],
        "url": url,
        "touristType": [a.strip() for a in t["activities"].split("•")],
        "itinerary": {"@type": "ItemList", "itemListElement": [
            {"@type": "ListItem", "position": i, "item": {"@type": "Place", "name": n}} for i, n in enumerate(stops, 1)]},
        "provider": PROVIDER,
    }
    ld["image"] = SITE_URL + ("assets/img/photos/" + t["image"] if t.get("image") else DEFAULT_OG)
    if t.get("price_confirmed"):
        ld["offers"] = {"@type": "Offer", "price": t["price"].strip("$").replace(",", ""), "priceCurrency": "USD",
                        "availability": "https://schema.org/InStock", "url": url}
    title = f"{t['name']} – {t['subtitle']}" if ":" in t["name"] else f"{t['name']}: {t['subtitle']}"
    og = "assets/img/photos/" + t["image"] if t.get("image") else DEFAULT_OG
    page(f"trips/{t['slug']}.html", title, t["card"], t["type"], body, leaflet_css if leaflet else "", leaflet_js if leaflet else "", og_image=og, ld=ld)


# Words people may type in the home page search (owner, 2026-12-29), on top of each trip's name. A new trip needs an entry.
# The last ones are nearby places people know (owner, 2026-12-29); only use places the trip page mentions.
# Place names have a capital: the search counts them as places, and shows them that way in "Did you mean".
# Words that fit only one version (Chimborazo, Alta Via 1, 5 days) come from that version's label, route and length.
SEARCH_WORDS = {
    "peru-huayhuash": "Peru Peruvian South America Andes Huayhuash circuit trek trekking hike hiking walking camping mountains lakes guide Huaraz Lima Cordillera Blanca Huascarán",
    "ecuador-mountaineering": "Ecuador South America Andes volcano volcanoes mountaineering climb climbing summit glacier mountains guide Quito Riobamba",
    "dolomites-multisport": "Dolomites Italy Italian Alps Europe multisport trek trekking hike hiking walking via ferrata bike biking cycling ebike rock climb climbing mountains guide Venice",
    "dolomites-hut-to-hut": "Dolomites Italy Italian Alps Europe hut huts rifugio trek trekking hike hiking walking mountains Fassa Rosengarten",
    "morocco-surf-safari": "Morocco Moroccan Africa Taghazout Agadir Atlantic coast surf surfing beach beaches ocean yoga hammam guide",
    "balkans-bikepacking": "Balkans Bosnia Herzegovina Montenegro Sarajevo Kotor Durmitor Europe bike biking bikepacking cycling gravel mountains",
    "picos-de-europa": "Picos Europa Spain Spanish Asturias Europe hut huts refuge refugio trek trekking hike hiking walking mountains Cangas Onís",
    "portugal-fishermens-trail": "Portugal Portuguese Fishermens fisherman Rota Vicentina Atlantic coast coastal Europe inn inns trek trekking hike hiking walking beach beaches ocean Lisbon Faro",
    "slovenia-julian-alps": "Slovenia Slovenian Julian Alps Triglav Bohinj Europe hut huts trek trekking hike hiking walking mountains lakes Ljubljana",
    "swiss-via-alpina": "Switzerland Swiss Alps via Alpina Europe hut huts trek trekking hike hiking walking backpacking mountains Interlaken Jungfrau Eiger Mönch Wengen Zurich Geneva",
}
SEARCH_PLACE = {
    "peru-huayhuash": "Peru", "ecuador-mountaineering": "Ecuador", "dolomites-multisport": "Italy", "dolomites-hut-to-hut": "Italy",
    "morocco-surf-safari": "Morocco", "balkans-bikepacking": "Bosnia and Montenegro", "picos-de-europa": "Spain",
    "portugal-fishermens-trail": "Portugal", "slovenia-julian-alps": "Slovenia", "swiss-via-alpina": "Switzerland",
}

# Words that name one trip, not just a place or an activity. A home page search with one of these, or with a trip's whole
# title, opens the trip's page. Every other search opens the catalog with the trips that match (owner, 2026-12-29).
SEARCH_NAMES = {
    "peru-huayhuash": "huayhuash", "ecuador-mountaineering": "chimborazo cotopaxi", "dolomites-multisport": "",
    "dolomites-hut-to-hut": "vajolet catinaccio alta", "morocco-surf-safari": "safari", "balkans-bikepacking": "",
    "picos-de-europa": "picos anillo covadonga vindio", "portugal-fishermens-trail": "fishermens fisherman rota vicentina alentejo algarve",
    "slovenia-julian-alps": "julian triglav", "swiss-via-alpina": "alpina bernese oberland",
}


def filter_words(x, key):
    """The names of the catalog filters a trip or version fits, so typing one finds it. Huts and inns to sleep in are left
    out: they would make "hut to hut" find trips that only stay at a hut. Lengths and prices are read as numbers (search_facts)."""
    types, sleep = catalog.KIND[key]
    names = [label for k, label in catalog.TYPES if k in types] + [DIFFICULTY[x["difficulty"]]]
    names += [{"hut": "", "inn": "Hotels guesthouses", "tent": "Tents"}[k] for k in sleep]
    return " " + " ".join(names)


def search_words(t, v=None):
    """What a trip (or one version, on top of its trip) can be found by, on the home page and in the catalog."""
    x = v or t
    words = f'{t["name"]} {SEARCH_WORDS[t["slug"]]} {"Guided" if t["type"] == "guided" else "Self-Guided"}'
    if v:
        words = f'{option_names(t, v)[0]} {v["name"]}'
    if v or not t.get("variants"):
        words += " " + " ".join(p if isinstance(p, str) else p[2] for p in x["route"]) + " " + x["activities"]
        words += filter_words(x, f'{t["slug"]}/{v["key"]}' if v else t["slug"])
    return words


_MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]


def months_of(text):
    """The months in a "When to Go" line from trip_stats.py: "Late June to mid-September" is [6, 7, 8, 9]."""
    if text.startswith("All year"):
        return list(range(1, 13))
    out = []
    for part in _re.split(r", | and ", text):
        found = [_MONTHS.index(m) for m in _re.findall("|".join(_MONTHS), part)]
        if len(found) not in (1, 2):
            raise SystemExit(f'Search: can\'t read the months in "{text}" (trip_stats.py)')
        out += [(found[0] + i) % 12 + 1 for i in range((found[-1] - found[0]) % 12 + 1)]
    return sorted(set(out))


def search_facts(t, v=None):
    """What the search reads as facts, not words: days, price, months, difficulty, group size, private rooms."""
    x, key = v or t, f'{t["slug"]}/{v["key"]}' if v else t["slug"]
    return {"days": int(_re.match(r"\d+", x["duration"])[0]), "price": _usd(x["price"]), "months": months_of(STAY[key][4]), "level": x["difficulty"],
            "max": t.get("max_group", 10), "priv": STAY[key][0].startswith("Private")}


def search_places():
    """Places we don't go to, with the closest trips for them (catalog.py), for the search in main.js."""
    slugs = {t["slug"] for t in TRIPS}
    rows = [{"names": names.split("|"), "trips": trips} for names, trips in catalog.CLOSEST] + [{"names": catalog.ELSEWHERE.split("|"), "trips": []}]
    if any(s not in slugs for r in rows for s in r["trips"]):
        raise SystemExit("Search: CLOSEST in catalog.py names a trip that doesn't exist")
    return f'<script type="application/json" id="search-places">{json.dumps(rows)}</script>'


def season_text(months):
    """[6, 7, 8, 9] is "June to September"; a season over New Year is one season; all twelve are "All year"."""
    if len(months) == 12:
        return "All year"
    starts = [m for m in sorted(months) if (m - 2) % 12 + 1 not in months]
    out = []
    for m in starts:
        end = m
        while end % 12 + 1 in months:
            end = end % 12 + 1
        out.append(_MONTHS[m - 1] + (f" to {_MONTHS[end - 1]}" if end != m else ""))
    return ", ".join(out)


def trip_search(root):
    """The search bar on the home page. Every trip and version is a link in the list; main.js shows the ones that match."""
    def row(t, v=None):
        kind = "Guided" if t["type"] == "guided" else "Self-Guided"
        x, href = v or t, f'{root}trips/{t["slug"]}.html' + (f'#{v["key"]}' if v else "")
        title = t["name"]
        words = search_words(t, v)
        if v:
            title = option_names(t, v)[0]
        sub = [t["name"]] if v else []
        # Length, season and price (owner, 2026-12-29). A trip with versions shows the whole range and its lowest price.
        every = [search_facts(t, v)] if v or not t.get("variants") else [search_facts(t, w) for w in t["variants"]]
        days, prices = [f["days"] for f in every], [f["price"] for f in every]
        sub += [SEARCH_PLACE[t["slug"]], (f"{min(days)} to {max(days)}" if min(days) != max(days) else str(days[0])) + " days", kind]
        sub2 = season_text({m for f in every for m in f["months"]}) + " · " + ("From " if min(prices) != max(prices) else "") + f"${min(prices):,}"
        facts = f' data-facts="{e(json.dumps(search_facts(t, v)))}"' if v or not t.get("variants") else ""
        return (f'<li hidden data-trip="{t["slug"]}"{" data-version" if v else ""}{facts} data-words="{e(words)}" data-names="{e(SEARCH_NAMES[t["slug"]])}"><a href="{href}">'
                f'<strong>{e(title)}</strong><span>{e(" · ".join(sub))}</span><span>{e(sub2)}</span></a></li>')
    rows = "\n            ".join(row(t, v) for t in UNGUIDED + GUIDED for v in [None] + t.get("variants", []))
    return f'''        <form class="trip-search" role="search" action="{root}trip-catalog.html">
          <div class="ts-bar">
            <label class="visually-hidden" for="trip-q">Search our trips</label>
            <input id="trip-q" type="search" placeholder="Search by Trail, Country, or Trip Type e.g. Self-Guided Treks in Switzerland" data-short="Trail, Country, or Trip Type" autocomplete="off" autocapitalize="off" spellcheck="false" enterkeyhint="search">
            <button class="btn" type="submit">Search</button>
          </div>
          <p class="ts-example">e.g. Self-Guided Treks in Switzerland</p>
          <div class="ts-results" hidden>
            <p class="ts-count" role="status"></p>
            <ul>
            {rows}
            </ul>
            <p class="ts-fine">Prices are per person. Some are samples and may change.</p>
            <a class="ts-custom ts-all" href="{root}trip-catalog.html">Search and filter in our full trip catalog →</a>
            <a class="ts-custom" href="{root}customize.html">Have something else in mind? Plan a custom trip →</a>
          </div>
          {search_places()}
        </form>'''


# Rotating photos on the home page header (owner, 2026-12-29): one per featured trip, with the
# trip's name and a link. (slug, version key or None, trip name, place, photo, alt text,
# position on wide screens, position at 900px and under)
HOME_PHOTOS = [
    ("dolomites-hut-to-hut", "vajolet", "Vajolet Towers Hut to Hut", "Dolomites, Italy", "dolomites-hut-to-hut-cirque.jpg",
     "A mountain hut below tall rock walls and scree slopes in the Dolomites",
     "60% min(0px, max(min(82vh, 760px) - 66.7vw, min(72vh, 669px) - 49.3vw))", None),  # keeps the hut just below the search bar
    ("swiss-via-alpina", None, "Swiss Via Alpina", "Switzerland", "swiss-via-alpina-ridges.jpg",
     "Green ridges and a small lake below snowy peaks in Switzerland", "50% 45%", "72% 50%"),
    ("morocco-surf-safari", None, "Moroccan Surf Safari", "Taghazout, Morocco", "morocco-surf-safari.jpg",
     "A surfer on the rocks at Anchor Point, Taghazout, watching a wave", "50% 85%", "88% 50%"),
    ("peru-huayhuash", "5-day", "Huayhuash Highlights Trek", "Peru", "guided-trips-hero.jpg",
     "Two blue-green lakes below snowy peaks in Peru", "50% 70%", "55% 50%"),
    ("portugal-fishermens-trail", "algarve", "Fishermen's Trail", "Algarve Coast, Portugal", "portugal-fishermens-trail-long-beach.jpg",
     "Waves rolling onto a long sandy beach below dark hills on Portugal's Atlantic coast", "50% 60%", "70% 50%"),
    ("ecuador-mountaineering", "chimborazo", "Chimborazo Climb", "Ecuador", "ecuador-mountaineering-summit-light.jpg",
     "Evening light on the snowy summit of Chimborazo", "50% 45%", "45% 50%"),
]


def home_photos(root):
    """The header photos. All but the first are hidden, so they don't load until main.js needs them."""
    slides = ""
    for n, (slug, key, name, place, photo, alt, pos, small) in enumerate(HOME_PHOTOS):
        trip = next(t for t in TRIPS if t["slug"] == slug)
        assert key is None or any(v["key"] == key for v in trip["variants"]), f"HOME_PHOTOS: no version {key} of {slug}"
        load = 'fetchpriority="high"' if n == 0 else 'loading="lazy"'
        slides += f'''
        <div class="hp-slide{" is-on" if n == 0 else ""}"{"" if n == 0 else " hidden"} style="--pos: {pos}; --pos-small: {small or pos}">
          <img src="{root}assets/img/photos/{photo}" alt="{e(alt)}" {load}>
          <a class="hp-trip" href="{root}trips/{slug}.html{"#" + key if key else ""}"><span>{e(name)} <i>→</i></span><small>{e(place)}</small></a>
        </div>'''
    return f'''      <div class="home-photos">{slides}
        <button type="button" class="hp-toggle" aria-label="Pause photos" hidden><svg viewBox="0 0 16 16" aria-hidden="true"><path class="hp-pause" d="M3 2h3.5v12H3zM9.5 2H13v12H9.5z"/><path class="hp-play" d="M4 2l10 6-10 6z"/></svg></button>
      </div>'''


def trip_numbers():
    """Four numbers for the home page and the About page. The last two are typed in: check them when trips change."""
    n_countries = len({c for t in TRIPS for c in catalog.COUNTRIES[t["slug"]]} - {"Liechtenstein"})
    return f'''<div class="stats trips-stats">
          <div><strong>{sum(len(t.get("variants") or [t]) for t in TRIPS)}</strong><span>Trips</span></div>
          <div><strong>{n_countries}</strong><span>Countries</span></div>
          <div><strong>2 to 23</strong><span>Days per Trip</span></div>
          <div><strong>6,263 m</strong><span>Highest Summit</span></div>
        </div>'''


# "Why Travel with Contour": the same on the home page and the About page (owner, 2026-12-31).
WHY = [
    ('Local Experience', 'Certified local guides lead our Guided Expeditions, and we use locally owned lodging.'),
    ('Small Groups', 'Our guided groups are small. On a Self-Guided Adventure, you travel only with the people you came with.'),
    ('Personally Planned', 'While we have some standardized trips, every trip has a life of its own. About 8 weeks before you leave, we call you to go through your route, packing list and questions, so you have everything you need for success.'),
]

# "What Matters to Us" on the About page: the owner's own words (2026-12-31).
VALUES = [
    ("Curiosity", "Curiosity is our guiding principle at Contour Expeditions: curiosity to see the world and grow through experience."),
    ("Local Partnerships", "Working at the local level is the best way to understand a culture and its natural environment. We always work with local partners to create the best experience."),
    ("One of a Kind", "Contour lines are the fingerprints of the mountains, and your journey in them is just as unique. We believe in personalizing every trip to give you the best experience."),
    ("Conservation", "The wild places of our world are slowly disappearing, and it is our responsibility to operate with sustainable practices, both as a business and in the trips we send you on, to help keep our planet wild."),
]


def points_list(points):
    return "".join(f"<li><h3>{h}</h3><p>{t}</p></li>" for h, t in points)


def why_contour():
    return f'''<div class="section-head center">
          <span class="label">Why Contour</span>
          <h2 id="why-h">Why Travel with Contour</h2>
        </div>
        <div class="why-split">
          <img src="assets/img/photos/dolomites-hut-to-hut-summit-break.jpg" alt="Four hikers taking a break together on a grassy summit in the Dolomites" width="1920" height="1280" loading="lazy">
          <ul>
            {points_list(WHY)}
          </ul>
        </div>'''


def build_home():
    root = ""
    featured = featured_cards(FEATURED, root)
    n_countries = len({c for t in TRIPS for c in catalog.COUNTRIES[t["slug"]]} - {"Liechtenstein"})
    n_trips = sum(len(t.get("variants") or [t]) for t in TRIPS)  # the same count as trip_numbers()
    body = f'''    <section class="hero hero-home">
{home_photos(root)}
      <div class="container">
        <h1><span>We Plan the Route,</span> <span>You Make the Memories.</span></h1>
        <p class="home-lead">Contour lines are the fingerprints of the mountains – we believe your experience in them should be just as unique. <span>Choose a self-guided or guided trip in {n_countries} countries, from a two-day climb in Ecuador to a 23-day trek across Switzerland, or work with us to build your own anywhere in the world.</span></p>
{trip_search(root)}
      </div>
    </section>

    <section class="section" id="ways" aria-labelledby="ways-h">
      <div class="container">
        <div class="section-head center">
          <span class="label">How It Works</span>
          <h2 id="ways-h">Three Ways to Travel</h2>
          <p class="lead">Explore at your own pace with one of our self-guided adventures, travel with a local certified guide, or work with us to build a personalized expedition from scratch anywhere in the world. Not sure which fits? <a href="customize.html">Tell us your idea</a> and we'll set up a free 30-minute call.</p>
        </div>
        <div class="grid grid-3">
          <a class="path-card" href="self-guided-trips.html">
            <img src="assets/img/photos/home-unguided.jpg" alt="Two hikers resting on an alpine meadow facing Dolomite peaks" loading="lazy">
            <span class="num">01 · SELF-GUIDED</span>
            <h3>Self-Guided Adventures</h3>
            <p>We plan the trip for you, handle all the bookings, and provide you with a live GPX-backed map to follow the entire way. Travel at your own pace and skip the logistics.</p>
            <span class="text-link">View Self-Guided Adventures →</span>
          </a>
          <a class="path-card" href="guided-trips.html">
            <img style="object-position: 60% 50%" src="assets/img/photos/home-guided.jpg" alt="View from a tent door across a trekking camp to snowy Andean peaks" loading="lazy">
            <span class="num">02 · GUIDED</span>
            <h3>Guided Expeditions</h3>
            <p>More demanding small group trips led by certified guides from our partner organizations across the globe. We arrange the permits, guides, lodging and transport – you challenge your limits.</p>
            <span class="text-link">View Guided Expeditions →</span>
          </a>
          <a class="path-card" href="customize.html">
            <img style="object-position: 45% 40%" src="assets/img/photos/home-customize-peak.jpg" alt="Fluted ice face of a glaciated Andean summit under breaking cloud" loading="lazy">
            <span class="num">03 · CUSTOM</span>
            <h3>Customize Your Own Adventure</h3>
            <p>Start from one of our {n_trips} trips or from a blank map. After a free 30-minute call, we write a draft itinerary and connect you with our certified partner guides from around the globe.</p>
            <span class="text-link">Plan a Custom Trip →</span>
          </a>
        </div>
      </div>
    </section>

    <hr class="route-divider">

    <section class="section section-panel" aria-labelledby="trips-h">
      <div class="container">
        <div class="section-head center trips-head">
          <span class="label">Our Trips</span>
          <h2 id="trips-h">The Trips We Offer</h2>
          <p class="lead">Most of our trips come in more than one length, so you can match the trip to the time you have.</p>
        </div>
        <a class="btn trips-all" href="trip-catalog.html">Full Trip Catalog →</a>
        {trip_numbers()}
        <div class="section-head feat-head">
          <div>
          <h3 id="feat-h">Featured Trips</h3>
          <p class="lead">We've highlighted the following trips, which we think you'll love. If you don't see what you're looking for, take a look at our <a href="trip-catalog.html">full trip catalog</a>.</p>
          </div>
        </div>
        <div class="grid grid-3">
          {featured}
        </div>
      </div>
    </section>

    <section class="section" aria-labelledby="how-h">
      <div class="container">
        <div class="section-head center">
          <span class="label">How We Work</span>
          <h2 id="how-h">How a Trip Comes Together</h2>
        </div>
        <ol class="steps steps-3">
          <li><span class="pin" aria-hidden="true">1</span><div><h3>Choose Your Trip</h3><p>Pick a trip from our catalog, customize one of them, or build your own from scratch with us.</p></div></li>
          <li><span class="pin" aria-hidden="true">2</span><div><h3>We Handle the Logistics</h3><p>We plan the route and book the places you'll stay. On guided trips, we also arrange the guides, permits and transport.</p></div></li>
          <li><span class="pin" aria-hidden="true">3</span><div><h3>You Go Explore</h3><p>Follow the route at your own pace, or travel with a certified local guide. You can call us 24/7.</p></div></li>
        </ol>
      </div>
    </section>

    <section class="section" aria-labelledby="why-h">
      <div class="container">
        <!-- Guest quotes go near here once real guests give them (with permission). Never a placeholder. -->
        {why_contour()}
        <p class="why-more">Want to learn more about Contour? <a class="text-link" href="about.html">Read about us →</a></p>
      </div>
    </section>

    <section class="section section-panel home-app" aria-labelledby="home-app-h">
      <div class="container">
        <div class="section-head center">
          <span class="label">Your Trip on Your Phone</span>
          <h2 id="home-app-h">The Contour Expeditions App</h2>
          <p class="lead">All of the details of your trip in your pocket, with you the whole way.</p>
        </div>
        <div class="home-app-grid">
        <figure class="phone"><img src="assets/img/photos/app-map.jpg" alt="The Map screen of the Contour app: Day 2 of the Via Alpina on the topo map, with the day's elevation profile below" width="390" height="844" loading="lazy"></figure>
        <div>
          <p class="lead"><a href="trip-catalog.html">All of our trips</a> come with all of the details of your trip in the Contour Expeditions App. This includes a live offline GPX-backed topo map showing your daily routes and optional stops, a full packing list for each trip, local emergency numbers and support lines, and all of the booking details you'll need along the way. If you prefer paper, we also include this information as a PDF for every trip.</p>
          <p><a class="btn" href="self-guided-trips.html#app">See How the App Works →</a></p>
          {store_badges("", "app-stores app-stores-left")}
        </div>
        </div>
      </div>
    </section>
'''
    home_ld = {
        "@type": "TravelAgency",
        "@id": SITE_URL + "#organization",
        "name": "Contour Expeditions",
        "url": SITE_URL,
        "logo": SITE_URL + "assets/img/favicon-512.png",
        "image": SITE_URL + DEFAULT_OG,
        "email": EMAIL,
        "telephone": PHONE_TEL,
        "sameAs": [url for url in SOCIAL_LINKS.values() if url],
        "address": {"@type": "PostalAddress", "addressLocality": "Golden", "addressRegion": "CO", "addressCountry": "US"},
        "description": "Guided expeditions, self-guided adventures, and custom trips in Peru, Ecuador, the Alps, Morocco, and the Balkans.",
        "areaServed": ["Peru", "Ecuador", "Italy", "Switzerland", "Morocco", "Bosnia and Herzegovina", "Montenegro"],
        "makesOffer": [{"@type": "Offer", "itemOffered": {"@type": "TouristTrip", "name": t["name"], "url": abs_url(f"trips/{t['slug']}.html")}} for t in TRIPS],
    }
    home_ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebSite", "@id": SITE_URL + "#website", "name": "Contour Expeditions", "alternateName": "contour-expeditions.com",
         "url": SITE_URL, "publisher": {"@id": SITE_URL + "#organization"}},
        home_ld]}
    page("index.html", "", "Guided, Self-Guided and Customized small group adventures planned to help you access the remote corners of the globe.", "home", body, ld=home_ld)


APP_FEATURES = [
    ("Maps That Work Offline", "We draw a map for your route. It shows where you are on the trail, even in airplane mode."),
    ("Details for Each Day", "Tap a day to see how far you'll hike, how much you'll climb, and where the steep parts are."),
    ("Route Notes", "The notes tell you which way to go at the main junctions. They also point out viewpoints, lakes and places to stop for lunch."),
    ("Your Bookings", "You'll find your dates, the reservation code for each hut, and the times for check-in and dinner."),
    ("Trip Sheet and Packing List", "You can read the full trip sheet in the app, and tick things off the packing list as you pack."),
    ("Emergency Numbers", "One screen has the local emergency numbers and our 24/7 support line. Tap a number to call it."),
]


STORE_APPLE = '''<svg viewBox="0 0 24 24" width="26" height="26" aria-hidden="true"><path fill="currentColor" d="M16.37 12.6c-.02-2.2 1.8-3.26 1.88-3.31-1.03-1.5-2.62-1.7-3.18-1.73-1.35-.14-2.64.8-3.33.8-.69 0-1.74-.78-2.87-.76-1.47.02-2.83.86-3.59 2.18-1.53 2.66-.39 6.6 1.1 8.76.73 1.06 1.6 2.24 2.73 2.2 1.1-.04 1.51-.71 2.84-.71 1.32 0 1.7.71 2.86.69 1.18-.02 1.93-1.07 2.65-2.13.84-1.22 1.18-2.41 1.2-2.47-.03-.01-2.3-.88-2.32-3.5zM14.2 6.13c.6-.74 1.01-1.75.9-2.77-.87.04-1.93.58-2.55 1.31-.56.65-1.05 1.69-.92 2.69.97.07 1.96-.49 2.57-1.23z"/></svg>'''
STORE_GPLAY = '''<svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true"><path fill="#34a853" d="M3.6 2.2 13.4 12l-9.8 9.8c-.36-.2-.6-.6-.6-1.07V3.27c0-.47.24-.87.6-1.07z"/><path fill="#fbbc04" d="m16.8 15.4-3.4-3.4 3.4-3.4 3.9 2.24c.9.52.9 1.8 0 2.32z"/><path fill="#4285f4" d="M16.8 8.6 13.4 12 3.6 2.2c.3-.17.68-.2 1.02 0z"/><path fill="#ea4335" d="M16.8 15.4 4.62 21.8c-.34.2-.72.17-1.02 0L13.4 12z"/></svg>'''


def store_badges(root, cls, href="self-guided-trips.html#app"):
    """App Store and Google Play badges. Placeholders until the app is live (to-do T168): both point at the app section."""
    h = f"{root}{href}" if not href.startswith("#") else href
    return (f'<div class="{cls}"><!-- TODO: real store links when the app is live (T168) -->'
            f'<a class="store-badge" href="{h}" data-todo="app-store-link" aria-label="Download on the App Store">{STORE_APPLE}<span><small>Download on the</small>App Store</span></a>'
            f'<a class="store-badge" href="{h}" data-todo="google-play-link" aria-label="Get it on Google Play">{STORE_GPLAY}<span><small>Get it on</small>Google Play</span></a></div>')


def app_section():
    shots = [("app-my-trips", "The My Trips screen of the Contour app, showing a Via Alpina booking with dates, huts booked and the route"),
             ("app-map", "The Map screen of the Contour app: Day 2 of the Via Alpina on the topo map, with the hiker's position and the day's elevation profile below"),
             ("app-packing", "The Packing screen of the Contour app, with a lunch and snacks checklist for each day")]
    phones = "".join(f'<figure class="phone"><img src="assets/img/photos/{n}.jpg" alt="{a}" width="390" height="844" loading="lazy"></figure>' for n, a in shots)
    feats = "".join(f'<li><h3>{h}</h3><p>{p}</p></li>' for h, p in APP_FEATURES)
    return f'''    <section class="section app-feature" id="app">
      <div class="container">
        <div class="section-head"><span class="label">The Contour App</span><h2>Your Trip on Your Phone</h2>
          <p class="lead">All of our self-guided trips come with the Contour Expeditions app, for iPhone and Android. Before you travel, we send you a trip code. Enter it in the app to load your trip. After that, you can use the app without a phone signal.</p></div>
        <div class="app-layout">
          <div class="phones">{phones}</div>
          <figure class="app-video">
            <video controls playsinline preload="none" poster="assets/img/photos/app-video-poster.jpg" width="1920" height="1080" aria-label="A 30-second tour of the Contour app: entering a trip code, the route map with elevation profile and stops, the trip sheet and the packing list">
              <source src="assets/video/contour-app-landscape.mp4" type="video/mp4">
              <a href="assets/video/contour-app-landscape.mp4">Watch the 30-second tour of the app</a>
            </video>
            <figcaption>This 30-second video shows how the app works.</figcaption>
          </figure>
        </div>
        <ul class="app-list">{feats}</ul>
        {store_badges("", "app-stores", "#app")}
        <p class="app-note">If you prefer paper, every trip also comes with a trip sheet you can print.</p>
      </div>
    </section>
'''


# The six featured trips on the Self-guided and Guided overview pages (owner, 2026-12-30): (slug, version key or None, card heading, card photo)
FEATURED_BY_KIND = {
    "unguided": [
        ("swiss-via-alpina", "classic", "Via Alpina: Best of the Bernese Oberland", None),
        ("dolomites-hut-to-hut", "vajolet", "Vajolet Towers Hut to Hut", None),
        ("portugal-fishermens-trail", "alentejo", "Fishermen's Trail: Alentejo Coast", None),
        ("picos-de-europa", "lakes", "Picos de Europa: Lakes Loop", None),
        ("slovenia-julian-alps", "summit", "Julian Alps: Triglav Summit", "slovenia-julian-alps-triglav-ridge-sm.jpg"),
        ("balkans-bikepacking", None, None, None),
    ],
    "guided": [
        ("peru-huayhuash", "5-day", "Huayhuash Highlights Trek", None),
        ("peru-huayhuash", "14-day", "Huayhuash Full Circuit", "peru-huayhuash-tents-peaks-sm.jpg"),
        ("ecuador-mountaineering", "chimborazo", "Chimborazo Climb", "ecuador-mountaineering-chimborazo-sm.jpg"),
        ("ecuador-mountaineering", "cotopaxi", "Cotopaxi Climb", "ecuador-mountaineering-cotopaxi-sunrise-sm.jpg"),
        ("dolomites-multisport", None, None, None),
        ("morocco-surf-safari", None, None, None),
    ],
}


def featured_cards(rows, root=""):
    by_slug = {t["slug"]: t for t in TRIPS}
    return "".join(variant_card(by_slug[sl], k, root, h, im) if k else trip_card(by_slug[sl], root) for sl, k, h, im in rows)


# Guided page: what the price covers. Every line must match the "included" lists of the guided trips in trips.py.
GUIDED_INCLUDED = [
    ("Your Guide", "A certified guide from a local partner organization leads your trip. On the volcanoes in Ecuador, each guide climbs with two people on summit day."),
    ("Places to Stay", "We book them for every night of the trip. Depending on the trip, you sleep in a tent, a mountain hut, a guesthouse or a hotel."),
    ("Meals", "In Peru, a cook makes all your meals on the trail. On the other trips, some meals are included, and the trip page lists which ones."),
    ("Transport", "We drive you between the places on the itinerary. The trip page says where we pick you up, such as Huaraz, Quito or Venice."),
    ("Specialist Equipment", "Climbing equipment in Ecuador, a bike and via ferrata kit in the Dolomites, and a surfboard and wetsuit in Morocco are all included."),
    ("Permits and Park Fees", "In Peru and Ecuador, the price covers your national park entry, and the camping fees or climbing permits you need."),
]


def included_block():
    '''Guided page: comes before the app section.'''
    feats = "".join(f"<li><h3>{h}</h3><p>{p}</p></li>" for h, p in GUIDED_INCLUDED)
    return f'''    <section class="section app-feature" id="included" aria-labelledby="inc-h">
      <div class="container">
        <div class="section-head"><span class="label">In the Price</span><h2 id="inc-h">What's Included</h2>
          <p class="lead">One price covers your guide and most of what you need on the trip. The details are different for each trip, so every trip page has its own full list.</p></div>
        <ul class="app-list">{feats}</ul>
        <p class="app-note">You arrange your own flights, travel insurance and tips. If you'd like help getting to the start, ask us.</p>
      </div>
    </section>
'''


UNGUIDED_LISTS = (
    ["Your route, with GPX tracks and notes for each day",
     "A place to sleep every night, booked before you leave home",
     "Breakfast every day, and dinner too on nights in a mountain hut",
     "A trip sheet with your day-by-day plan, which you can print",
     "A support line you can call 24/7"],
    ["Finding your way each day, using the route we send you",
     "Carrying your own bags (on the Fishermen's Trail, a van moves them for you)",
     "Your flights, and your travel to the start unless the trip page says it's included",
     "Lunches, snacks and drinks",
     "Travel insurance"])


def browse_box(kind):
    '''(box, bar for small screens): follows the scroll and opens the catalog, with optional filters for group size, start date and price (owner, 2026-12-29).
    The link works without JavaScript; the "Browse box" block in main.js adds the filters to it.'''
    word = "Guided" if kind == "guided" else "Self-Guided"
    sizes = "".join(f'<option value="{n}">{n} {"person" if n == 1 else "people"}</option>' for n in range(1, 7)) + '<option value="7">7 or more</option>'
    prices = "".join(f'<option value="{k}">{a}</option>' for k, a, _, _ in catalog.PRICES)
    box = f'''<section class="ov-box" aria-labelledby="box-h">
        <h2 id="box-h">Browse All {word} Trips</h2>
        <a class="btn" href="trip-catalog.html#style={kind}">Browse Trips →</a>
        <fieldset><legend>Filters <span>(optional)</span></legend>
        <p>Pick any that matter to you, then press Browse Trips. Leave them blank to see every trip.</p>
        <label>Group size <select name="group"><option value="">Any size</option>{sizes}</select></label>
        <label>Start date, on or after <input type="date" name="from"></label>
        <label>Price per person <select name="price"><option value="">Any price</option>{prices}</select></label>
        </fieldset>
      </section>'''
    bar = f'''<div class="tl-bar tl-bar-phone"><div class="tl-barin"><div><b>All {word} Trips</b><span>Filters are optional</span></div><button type="button" class="btn ov-open">Browse Trips</button></div></div>
    <dialog class="tl-dialog ov-dialog" aria-label="Browse all {word.lower()} trips"><button type="button" class="tl-x" aria-label="Close">×</button></dialog>'''
    return box, bar


# Owner's OK 2026-12-30. Follows the owner's home page text (2026-12-30): every trip comes with the app, with a live
# offline map, packing list, emergency numbers, booking details, and a PDF. The guided version is slightly different (2026-12-29).
GUIDED_APP = [
    ("A Map That Works Offline", "The topographic map shows your route for each day, optional stops, and where you are. It works without a phone signal."),
    ("Your Bookings", "You'll find all the booking details you need along the way, so you don't have to search your email for them."),
    ("Packing List", "The packing list is written for your trip. You can tick things off as you pack."),
    ("Emergency Numbers", "One screen has the local emergency numbers and our support line. Tap a number to call it."),
]


def guided_app_section():
    feats = "".join(f"<li><h3>{h}</h3><p>{p}</p></li>" for h, p in GUIDED_APP)
    return f'''    <section class="section app-feature" id="app" aria-labelledby="app-h">
      <div class="container ov-gapp">
        <div><span class="label">The Contour App</span><h2 id="app-h">Your Trip on Your Phone</h2>
          <p class="lead">All of our guided trips come with the Contour Expeditions app. Your guide leads the way, and the app lets you follow the route and keeps your trip details in one place. Before you travel, we send you a trip code. Enter it in the app to load your trip. After that, you can use the app without a phone signal.</p>
          <ul class="app-list">{feats}</ul>
          {store_badges("", "app-stores app-stores-left", "#app")}
          <p class="app-note">The app is for iPhone and Android. If you prefer paper, we also give you this information as a PDF.</p></div>
        <figure class="ov-gphone"><div class="phone"><img src="assets/img/photos/app-map.jpg" alt="The Map screen of the Contour app, with a day's route on the topographic map and the elevation profile below" width="390" height="844" loading="lazy"></div>
          <figcaption>This map is from one of our self-guided trips. The app for guided trips is slightly different.</figcaption></figure>
      </div>
    </section>
'''


def build_listing(kind):
    '''An overview of guided or self-guided travel, not a list of every trip: what to expect, the app (or what's included),
    then six featured trips, a link to the full catalog, and customizing a trip (owner, 2026-12-29).'''
    guided = kind == "guided"
    trips = GUIDED if guided else UNGUIDED
    n_opts = sum(len(t.get("variants") or [t]) for t in trips)
    n_opts = {7: "seven", 8: "eight", 9: "nine"}.get(n_opts, n_opts)
    rows = FEATURED_BY_KIND[kind]
    assert len(rows) == 6 and all(any(t["slug"] == sl for t in trips) for sl, *_ in rows), f"FEATURED_BY_KIND: check the {kind} trips"
    if guided:
        title, intro = "Guided Expeditions", "On a guided expedition, you travel in a small group led by a certified local guide from one of our partner organizations. We arrange the permits, meals, transport and places to stay."
        points = [("Local Partner Guides", "Every expedition is led by a certified guide from one of the local partner organizations we work with."),
                  ("Small Groups", "We take no more than 10 guests on a trip. On summit days, each guide has fewer people to look after."),
                  ("Travel Arranged", "We arrange your transport and places to stay during the trip. Each trip page lists what's included and what isn't.")]
        other = ("self-guided-trips.html", "Would you rather go without a guide? See our Self-Guided Adventures →")
        photo_html = '<img src="assets/img/photos/peru-huayhuash-high-trail-sm.jpg" alt="Two trekkers and a dog descending a high-altitude trail" loading="lazy">'
        tabs = [("#expect", "What to Expect"), ("#included", "What\'s Included"), ("#app", "The Contour App"), ("#trips", "Featured Trips"), ("#customize", "Customize Your Trip")]
        lists, middle = "", included_block() + guided_app_section()
    else:
        title, intro = "Self-Guided Adventures", "On a self-guided adventure, you travel without a guide and at your own pace. We plan the route, book your accommodation, and give you GPX tracks and route notes to follow. You can call us 24/7 while you're away."
        points = [("A Route to Follow", "You get GPX tracks for your phone or GPS watch, and notes for each day. You can read through the whole route before you leave."),
                  ("Bookings Made for You", "We book your huts or guesthouses before you leave home, along with any rentals and transfers your trip includes."),
                  ("Live Support", "We're here to support you the entire way. Whether you have questions on the trail, need help getting to the trailhead, or want to ask about something else, we're here to work with you.")]
        other = ("guided-trips.html", "Would you rather go with a guide? See our Guided Expeditions →")
        photo_html = '<img src="assets/img/photos/dolomites-hut-to-hut-meadow-rest-sm.jpg" alt="Two hikers resting on an alpine meadow facing Dolomite peaks" loading="lazy">'
        tabs = [("#expect", "What to Expect"), ("#app", "The Contour App"), ("#trips", "Featured Trips"), ("#customize", "Customize Your Trip")]
        ours, yours = ("".join(f"<li>{x}</li>" for x in l) for l in UNGUIDED_LISTS)
        lists = f'''
        <div class="grid grid-2 ov-lists">
          <div><h3>What We Take Care Of</h3><ul class="checklist">{ours}</ul></div>
          <div><h3>What You Take Care Of</h3><ul class="checklist excluded">{yours}</ul></div>
        </div>'''
        middle = app_section()
    if guided:
        hero_img = '<img style="object-position: 50% 55%" src="assets/img/photos/guided-expeditions-hero.jpg" alt="Red gondolas rising through clouds above a snowy ridge scarred with ski tracks" fetchpriority="high">'
    else:
        hero_img = '<img style="object-position: 50% 35%" src="assets/img/photos/swiss-via-alpina-ridges.jpg" alt="Green ridges and a small alpine lake below the Eiger, Mönch and Jungfrau on the Via Alpina" fetchpriority="high">'
    pts = "".join(f'<div class="item"><h3>{h}</h3><p>{p}</p></div>' for h, p in points)
    tab_links = "".join(f'<a href="{h}">{n}</a>' for h, n in tabs)
    box, bar = browse_box(kind)
    word = "guided" if guided else "self-guided"
    body = f'''    <div class="tl-d ov-d"><section class="hero hero-small">
      {hero_img}
      <div class="container">
        <span class="label">{"Expeditions" if guided else "Adventures"}</span>
        <h1>{title}</h1>
        <p class="subtitle">{"Small group trips with certified local guides." if guided else "From reservations and park passes to the route you'll take, we plan everything for you. You travel at your own pace with our live route and trip support in your pocket."}</p>
        <p class="ov-all-link"><a class="btn" href="trip-catalog.html#style={kind}">View All {title} →</a></p>
      </div>
    </section>

    <div class="tl-navrow"><nav class="tl-nav tl-in" aria-label="On this page">{tab_links}</nav></div>
    <div class="tl-wrap"><div class="tl-main">
    <section class="section" id="expect" aria-labelledby="expect-h">
      <div class="container">
        <div class="split ov-intro">
          <div><span class="label">How It Works</span><h2 id="expect-h">What to Expect</h2>
            <p class="lead">{intro}</p></div>
          {photo_html}
        </div>
        <div class="ov-points">{pts}</div>{lists}
      </div>
    </section>

{middle}
    <section class="section section-panel" id="trips" aria-labelledby="trips-h">
      <div class="container">
        <div class="section-head"><span class="label">{"Choose Your Expedition" if guided else "Choose Your Adventure"}</span><h2 id="trips-h">Featured {title}</h2></div>
        <div class="grid grid-3">
          {featured_cards(rows)}
        </div>
        <p class="ov-other"><a class="text-link" href="trip-catalog.html#style={kind}">See all {n_opts} {word} trip options →</a><a class="text-link" href="{other[0]}">{other[1]}</a></p>
      </div>
    </section>

    <section class="section" id="customize" aria-labelledby="custom-h">
      <div class="container">
        <div class="split ov-custom">
          <div><span class="label">Custom Trips</span><h2 id="custom-h">Customize Your Own Trip</h2>
            <p class="lead">We can customize one of our trips for you, or build a new one from scratch, anywhere in the world.</p>
            <ul class="checklist">
              <li>Add days, or slow the pace</li>
              <li>Bring your own group</li>
              <li>{"Have a guide for the whole trip, or only on key days" if guided else "Add a guide for the whole trip, or only on key days"}</li>
              <li>Go somewhere that isn't in our catalog</li>
            </ul>
            <p>Tell us your idea, and we'll set up a free 30-minute planning call.</p>
            <a class="btn" href="customize.html">Customize Your Adventure →</a></div>
          <img src="assets/img/photos/customize-hero-sm.jpg" alt="Hikers following a trail through a high Andean valley toward a glaciated peak" loading="lazy">
        </div>
      </div>
    </section>
    </div>
    <aside class="tl-side">{box}</aside></div>
    {bar}</div>
'''
    page(f"{word}-trips.html", title, intro, kind, body)


def build_catalog():
    """Every trip on one page with a search bar and filters (owner, 2026-12-29). The filter details are in catalog.py;
    the "Trip catalog" block in main.js does the filtering. Searches with no match on the home page land here."""
    data, cards = [], ""
    for t in UNGUIDED + GUIDED:
        places = catalog.COUNTRIES[t["slug"]]
        opts, rows = [], ""
        for v in t.get("variants") or [None]:
            x, key = v or t, f'{t["slug"]}/{v["key"]}' if v else t["slug"]
            types, sleep = catalog.KIND[key]
            cal = panel_calendar(t, v) or {}
            kind = "departures" if v and v.get("departures") and not v.get("availability") else "huts" if cal.get("src") else "windows" if cal.get("windows") else "starts" if cal.get("starts") else ""
            opts.append({"words": search_words(t, v) if v else "", **search_facts(t, v), "types": types, "sleep": sleep, "kind": kind, **({"src": cal["src"].replace("../", "", 1)} if cal.get("src") else {}),
                         **{k: cal[k] for k in ("windows", "starts") if cal.get(k)}})
            name, length = option_names(t, v) if v else (t["subtitle"], t["duration"])
            line = length + " · " + DIFFICULTY[x["difficulty"]] + " · " + STAY[key][4]
            rows += (f'<li><a href="trips/{t["slug"]}.html{"#" + v["key"] if v else ""}"><span class="cat-on"><strong>{e(name)}</strong><small>{e(line)}</small><small class="cat-fit" hidden></small></span>'
                     f'<span class="cat-op">{x["price"]}</span></a></li>')
        data.append({"slug": t["slug"], "words": search_words(t), "style": t["type"], "countries": places, "options": opts})
        cards += f'''<li class="cat-card">
              <a class="cat-img" href="trips/{t["slug"]}.html" tabindex="-1" aria-hidden="true"><img src="{img(t, "", "thumb")}" alt="" loading="lazy">{badge(t)}</a>
              <div class="cat-body">
                <span class="coords">{e(" · ".join(places))}</span>
                <h2><a href="trips/{t["slug"]}.html">{e(t["name"])}</a></h2>
                <p>{e(t["card"])}</p>
                <ul class="cat-opts">{rows}</ul>
              </div>
            </li>'''

    def checks(name, title, rows, is_open=True):
        boxes = "".join(f'<label><input type="checkbox" name="{name}" value="{e(str(k))}"><span>{e(a)}</span><i></i></label>' for k, a in rows)
        return f'<details class="cat-group"{" open" if is_open else ""}><summary>{title}</summary><div role="group" aria-label="{title}">{boxes}</div></details>'
    countries = sorted({c for t in TRIPS for c in catalog.COUNTRIES[t["slug"]]})
    levels = sorted({o["level"] for d in data for o in d["options"]})
    sizes = "".join(f'<option value="{n}">{n} {"person" if n == 1 else "people"}</option>' for n in range(1, 7)) + '<option value="7">7 or more</option>'
    # Order (owner, 2026-12-29): price, length, trip type, country, then the rest
    filters = (checks("price", "Price Per Person", [(k, a) for k, a, _, _ in catalog.PRICES])
               + checks("length", "Trip Length", [(k, a) for k, a, _, _ in catalog.LENGTHS])
               + checks("type", "Trip Type", catalog.TYPES)
               + checks("country", "Country", [(c, c) for c in countries])
               + f'''<details class="cat-group" open><summary>Available Dates</summary><div role="group" aria-label="Available Dates">
                <label class="cat-line">Leave on or after <input type="date" name="from"></label>
                <label class="cat-line">Back by <input type="date" name="to"></label>
                <label class="cat-line">Group size <select name="group"><option value="">Any size</option>{sizes}</select></label>
                <p class="cat-hint" role="status" hidden></p></div></details>'''
               + checks("level", "Difficulty", [(n, DIFFICULTY[n]) for n in levels])
               + checks("style", "Guided or Self-Guided", [("unguided", "Self-Guided"), ("guided", "Guided")])
               + checks("sleep", "Where You Sleep", catalog.SLEEP, False))
    payload = {"trips": data, "lengths": {k: [a, b] for k, _, a, b in catalog.LENGTHS}, "prices": {k: [a, b] for k, _, a, b in catalog.PRICES}}
    final = [f'{t["name"]}, {option_names(t, v)[0]}' for t in UNGUIDED + GUIDED for v in t.get("variants", []) if v.get("price_confirmed")]
    # After a merchandise order, Stripe sends the customer here with ?order=CE-...... (owner, 2026-12-31). "Shop orders" in main.js shows this instead of the photo.
    thanks = '''    <section class="order-thanks" role="status" hidden>
      <div class="order-box">
        <h2 tabindex="-1">Thank You for Your Order</h2>
        <p class="order-line" hidden>Your order number is <b></b></p>
        <p>We make your items after you order them, then ship them to you. Your receipt comes by email from Stripe. If anything is wrong with your order, <a href="contact.html">contact us</a> and give us your order number.</p>
      </div>
      <div class="order-next"><h2>Ready to Plan Your Next Adventure?</h2><p>Browse our trips below.</p></div>
    </section>
'''
    body = thanks + f'''    <section class="hero hero-small cat-hero">
      <img style="object-position: 60% 50%" src="assets/img/photos/peru-huayhuash-tents-peaks.jpg" alt="Red and yellow tents at camp with a jagged skyline of snowy peaks behind" fetchpriority="high">
      <div class="container">
        <span class="label">Self-Guided and Guided</span>
        <h1>Our Full Trip Catalog</h1>
        <p class="lead">All our trips are on this page. Most of them come in more than one length, so pick the option that suits you. Use the search and filters to narrow the list.</p>
      </div>
    </section>

    <section class="section cat-section" aria-label="All trips">
      <div class="container"><div class="cat-none cat-none-top" tabindex="-1" hidden></div></div>
      <div class="container cat">
        <form class="cat-side" autocomplete="off" role="search">
          <label class="cat-h" for="cat-q">Search</label>
          <div class="cat-q"><input id="cat-q" type="search" placeholder="e.g. Switzerland" autocapitalize="off" spellcheck="false" enterkeyhint="search"><button class="btn btn-small" type="submit">Search</button></div>
          <button type="button" class="btn btn-outline btn-small cat-toggle" aria-expanded="false" aria-controls="cat-filters">Filters <span></span></button>
          <div class="cat-filters" id="cat-filters">
            {filters}
            <button type="button" class="btn btn-small cat-show">Show Trips</button>
          </div>
        </form>
        <div class="cat-main" id="cat-results">
          <div class="cat-none" hidden></div>
          <div class="cat-head"><p class="cat-count" role="status">All Our Trips</p>
            <div class="cat-pick"><label>Price <select class="cat-price"><option value="">Any price</option>{"".join(f'<option value="{k}">{e(a)}</option>' for k, a, _, _ in catalog.PRICES)}<option value="many" hidden>More than one</option></select></label>
            <label>Sort by <select class="cat-sort"><option value="">Our order</option><option value="days">Shortest first</option><option value="price">Lowest price first</option><option value="price-high">Highest price first</option><option value="level">Easiest first</option></select></label></div></div>
          <p class="cat-note cat-help" role="status" hidden></p>
          <p class="cat-note" role="status" hidden></p>
          <div class="cat-chips" hidden></div>
          <ul class="cat-list">
            {cards}
          </ul>
          <p class="cat-fine">Prices are per person. The prices for {e(" and ".join(final))} are final. The others are samples and may change.</p>
          <a class="question-box" href="customize.html">
            <div><h3>Don't See Your Dream Trip?</h3><p>Work with us to create your own customized adventure.</p></div>
            <span class="text-link">Plan a custom trip →</span>
          </a>
        </div>
      </div>
      <script type="application/json" id="catalog-data">{json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")}</script>
      {search_places()}
      <noscript><style>.cat {{ display: block }} .cat-side, .cat-pick {{ display: none }}</style></noscript>
    </section>
'''
    ld = {"@context": "https://schema.org", "@type": "ItemList", "name": "Contour Expeditions trips",
          "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": t["name"], "url": abs_url(f'trips/{t["slug"]}.html')} for i, t in enumerate(UNGUIDED + GUIDED)]}
    page("trip-catalog.html", "Full Trip Catalog", "Every Contour Expeditions trip on one page. Search and filter by country, length, dates, difficulty and trip type.", "catalog", body, ld=ld)


# Where each trip is, under its name in the photo viewer (owner, 2026-12-31). A new trip needs a line here, or the build stops.
PHOTO_PLACE = {
    "peru-huayhuash": "Cordillera Huayhuash, Peru", "ecuador-mountaineering": "Ecuador", "dolomites-multisport": "Dolomites, Italy",
    "dolomites-hut-to-hut": "Dolomites, Italy", "morocco-surf-safari": "Taghazout, Morocco", "balkans-bikepacking": "Bosnia and Montenegro",
    "picos-de-europa": "Picos de Europa, Spain", "portugal-fishermens-trail": "Atlantic Coast, Portugal",
    "slovenia-julian-alps": "Julian Alps, Slovenia", "swiss-via-alpina": "Switzerland",
}
# Photos on the home, About, Guided and Self-Guided pages that open large, followed by the whole gallery (owner, 2026-12-31).
# Not the trip cards, which open the trip's page. A caption is only needed for a photo that isn't in the gallery; without one, its description shows.
ZOOM_PAGES = ("index.html", "about.html", "guided-trips.html", "self-guided-trips.html")
ZOOM_PHOTOS = {
    "dolomites-hut-to-hut-summit-break": "", "about-story-ridge": "", "peru-huayhuash-pack-train": "", "peru-huayhuash-high-trail": "",
    "dolomites-hut-to-hut-meadow-rest": "", "customize-hero": "", "about-zane": "Zane Heald climbing the Grand Teton with his mom",
}


def zoom_photos(body):
    def one(m):
        name = _re.sub(r"-sm$", "", m.group(2))
        if name not in ZOOM_PHOTOS:
            return m.group(0)
        full = name if os.path.exists(os.path.join(SITE, "assets/img/photos", name + ".jpg")) else name + "-sm"
        cap = f' data-caption="{e(ZOOM_PHOTOS[name])}"' if ZOOM_PHOTOS[name] else ""
        return f'<img data-photo="assets/img/photos/{full}.jpg"{cap}{m.group(1)}src="assets/img/photos/{m.group(2)}.jpg"'
    return _re.sub(r'<img((?: [^>]*?)? )src="assets/img/photos/([\w-]+)\.jpg"', one, body)


def build_gallery():
    """Every photo on the trip pages, each with its trip's name linked to the trip page, where guests book (owner, 2026-12-29).
    New trips and photos are picked up from trips.py."""
    items, credits, viewer = "", "", []
    for t in UNGUIDED + GUIDED:
        shots = {"": t.get("alt") or t["name"] + " landscape"} if t.get("image") else {}
        for k, alt in t.get("gallery", []):
            shots[k] = alt
        for group in [t.get("photos") or {}] + [v.get("photos") or {} for v in t.get("variants", [])]:
            for k, alt, *_ in group.values():
                shots.setdefault(k, alt)
        for k, alt in shots.items():
            viewer.append({"src": photo(t, "", k, "full"), "alt": alt, "name": t["name"], "place": PHOTO_PLACE[t["slug"]], "href": f'trips/{t["slug"]}'})
            items += f'''
          <figure><button class="gallery-item" type="button" data-place="{e(PHOTO_PLACE[t["slug"]])}" data-full="{photo(t, "", k, "full")}" aria-label="View larger: {e(alt)}"><img src="{photo(t, "", k) if k else img(t, "", "thumb")}" alt="{e(alt)}" loading="lazy"></button>
            <figcaption><a class="text-link" href="trips/{t["slug"]}.html">{e(t["name"])}</a></figcaption></figure>'''
        credits += photo_credits(t)
    with open(os.path.join(SITE, "assets/data/gallery.json"), "w", encoding="utf-8") as f:  # the photo viewer on ZOOM_PAGES
        json.dump(viewer, f, ensure_ascii=False, indent=0)
    body = f'''    <section class="page-intro cat-intro">
      <div class="container">
        <span class="label">All Our Trips</span>
        <h1>Photo Gallery</h1>
        <p class="lead">Select a photo to see it larger. The name under each photo takes you to that trip, where you can see the dates and book.</p>
      </div>
    </section>

    <section class="section cat-section" aria-label="Photos">
      <div class="container">
        <div class="pg-grid">{items}
        </div>
      </div>
    </section>

{credits}'''
    page("photo-gallery.html", "Photo Gallery", "Photos from all Contour Expeditions trips: the Alps, the Dolomites, the Andes, the Balkans, and the coasts of Portugal and Morocco.", "about", body)


# Web address of the order script (tools/merch-orders), which opens the Stripe payment page. Empty: the payment button only shows a note.
SHOP_ORDERS = os.environ.get("CONTOUR_SHOP_ORDERS", "")
# True: the shop still looks closed, and only someone who opens /merchandise#code=<their code> can order (for Zane's first orders). The order script checks the code itself.
SHOP_PRIVATE = bool(os.environ.get("CONTOUR_SHOP_PRIVATE", ""))
SHOP_PUBLIC = bool(SHOP_ORDERS) and not SHOP_PRIVATE


def build_shop():
    """Merchandise shop (owner, 2026-12-30): a trip-specific section and a regular Contour section. Items, trips and prices are in shop/shop.json."""
    import shutil
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "shop"); out = os.path.join(SITE, "assets", "shop")
    shutil.copytree(os.path.join(here, "photos"), out, dirs_exist_ok=True)
    for f in ("shop.css", "shop.js"):
        shutil.copy(os.path.join(here, f), out)
    with open(os.path.join(here, "shop.json"), encoding="utf-8") as f:
        items = json.load(f)
    items.pop("about")
    items["orders"] = SHOP_ORDERS
    items["private"] = SHOP_PRIVATE
    with open(os.path.join(out, "data.js"), "w", encoding="utf-8") as f:
        f.write("window.SHOP = " + json.dumps(items, ensure_ascii=False) + ";\n")
    body = '''    <section class="hero hero-small sh-hero">
      <img style="object-position: 40% 80%" src="assets/img/photos/peru-huayhuash-ridge-hiker.jpg" alt="Two hikers with backpacks on a grassy ridge, with snow-covered peaks behind them" fetchpriority="high">
      <div class="container">
        <h1>Contour Merchandise</h1>
        <p class="subtitle">Clothing, hats, mugs, bottles and stickers, with the map of your trip or with our logo.</p>
      </div>
    </section>
    <section class="sh-choice" aria-labelledby="sh-ch"><div class="container">
      <h2 id="sh-ch">Which Kind Would You Like?</h2>''' + ('' if SHOP_PUBLIC else '<p class="sh-soon">Our shop is new. Have a look around and see what you like. You can\'t order online yet, and prices may still change.</p>') + '''
      <div class="sh-two">
        <a href="#trip-merch"><img src="assets/shop/hoodie-hex-men-via-alpina.jpg" alt="Back of a black hoodie with the Swiss Via Alpina map on it" width="1200" height="1200"><span><b>Trip Merch</b><span>Merch customized with the topography of your trip. Pick from any of the trips we offer and the type of merch you're looking for.</span><span class="btn">Pick a Trip</span></span></a>
        <a href="#contour-merch"><img src="assets/shop/fivepanel-khaki.jpg" alt="Khaki five-panel hat with our stitched logo" width="1200" height="1200"><span><b>Contour Merch</b><span>Not looking for one trip in particular? Pick up a hat, sweatshirt, bottle or sticker with our logo on it and take a bit of Contour along on any adventure.</span><span class="btn">See Contour Merch</span></span></a>
      </div>
    </div></section>
    <div id="shop"><noscript><div class="container"><p>The shop needs JavaScript. Please turn it on, or contact us and we'll help you order.</p></div></noscript></div>
    <section class="container sh-returns" id="returns"><h2>Returns</h2><p>Each item is made after you order it, so we can't take returns or exchanges for the wrong size or a change of mind. If your item arrives damaged, misprinted or isn't what you ordered, <a href="contact.html">contact us</a> within 30 days of delivery with your order number and a photo. We'll replace it or refund you.</p></section>
    <button id="sh-open" class="btn" type="button" hidden>Cart (<span id="sh-count">0</span>)</button>
    <dialog id="sh-basket" aria-labelledby="sh-bh"><div class="sh-panel"><header><h2 id="sh-bh">Your Cart</h2><button id="sh-close" type="button" aria-label="Close">×</button></header><ul id="sh-lines"></ul>
      <form id="sh-code" hidden><label for="sh-ci">Discount code</label><div><input id="sh-ci" autocomplete="off" autocapitalize="characters" spellcheck="false" maxlength="40"><button class="btn" type="submit">Apply</button></div><p id="sh-cn" role="status" hidden></p></form>
      <div class="sh-sub"><span>Items</span><span id="sh-items">$0</span></div><div class="sh-sub sh-off" id="sh-offrow" hidden><span>Discount <button id="sh-cx" type="button">Remove</button></span><span id="sh-off"></span></div><div class="sh-sub"><span id="sh-sl">Shipping in the US</span><span id="sh-ship">$0</span></div><p id="sh-free" hidden></p><div class="sh-tot"><span>Total</span><span id="sh-total">$0</span></div><button id="sh-pay" class="btn" type="button">Go to Payment</button><p class="sh-rl">Items are made to order. <a href="#returns" id="sh-rl">See our return rules</a></p><p id="sh-note" role="status" hidden></p></div></dialog>'''
    page("merchandise.html", "Contour Merchandise", "Hoodies, T-shirts, hats, mugs, bottles and stickers from Contour Expeditions, with the contour map of your trip or with our logo.", "about", body,
         head_extra=f'\n  <link rel="stylesheet" href="assets/shop/shop.css?v={VER}">',
         scripts_extra=f'  <script src="assets/shop/data.js?v={VER}"></script>\n  <script src="assets/shop/shop.js?v={VER}"></script>', index=SHOP_PUBLIC)


def build_merchandise():
    """Placeholder until the shop is built (owner, 2026-12-29). Not in the sitemap, and nothing is for sale."""
    if SHOP_OPEN:
        return build_shop()
    body = '''    <section class="page-intro" style="min-height:55vh">
      <div class="container narrow">
        <span class="label">Coming Soon</span>
        <h1>Contour Merchandise</h1>
        <p class="lead">We're working on Contour clothing, stickers and other gear that you'll be able to buy here. The shop isn't open yet.</p>
        <a class="btn" href="trip-catalog.html">See Our Trips →</a>
      </div>
    </section>'''
    page("merchandise.html", "Contour Merchandise", "Contour Expeditions clothing, stickers and other gear. Coming soon.", "about", body, index=False)


def form_open(fid, subject, done_title, done_text):
    return f'''<form class="form" id="{fid}" action="https://api.web3forms.com/submit" method="POST" data-webform data-email="{SUPPORT_EMAIL}" data-done-title="{done_title}" data-done-text="{done_text}">
          <input type="hidden" name="access_key" value="{FORM_KEY}">
          <input type="hidden" name="subject" value="{subject}">
          <input type="hidden" name="from_name" value="Contour Expeditions website">
          <label class="hp" aria-hidden="true">Leave blank <input type="checkbox" name="botcheck" tabindex="-1" autocomplete="off"></label>'''


def build_customize():
    body = f'''    <section class="hero hero-small">
      <img style="object-position: 50% 40%" src="assets/img/photos/customize-hero.jpg" alt="Hikers following a trail through a high Andean valley toward a glaciated peak" fetchpriority="high">
      <div class="container">
        <span class="label">Custom Expeditions</span>
        <h1>Customize Your Adventure</h1>
        <p class="subtitle">Build your trip from scratch, or customize one of our existing trips to get more out of your travels.</p>
        <div class="hero-actions"><a class="btn" href="#custom-form">Tell Us Your Idea →</a></div>
      </div>
    </section>

    <section class="section cz-page" id="custom-form" aria-labelledby="form-h">
      <div class="container wl cz-two">
        <div class="wl-top">
          <h2 id="form-h">Tell Us About Your Dream Trip</h2>
          <p class="cz-lead">You might want to ski across the Caucasus in Georgia, climb your first 6,000-metre peak in Bolivia, or paddle through Patagonia. We can build a trip like these from scratch, anywhere in the world. You can also start from one of our existing trips and tell us what you'd like to change.</p>
        </div>
        <div class="wl-side">
        <div class="wl-follow">
        <div class="wl-next">
          <h2>How It Works</h2>
          <ol class="steps steps-compact">
            <li><span class="pin">1</span><div><h3>Tell Us Your Idea</h3><p>Pick one of our trips to customize, or tell us where you want to go. Then tell us when, and what you want to do.</p></div></li>
            <li><span class="pin">2</span><div><h3>Planning Call</h3><p>We talk for 30 minutes about your plans, your experience and your budget. The call is free.</p></div></li>
            <li><span class="pin">3</span><div><h3>Route &amp; Guide Matching</h3><p>We write a draft itinerary and introduce you to guides and outfitters who suit your trip.</p></div></li>
            <li><span class="pin">4</span><div><h3>Your Trip</h3><p>Before you leave, we confirm your bookings and send your GPX tracks and notes. You can call us 24/7 while you're away.</p></div></li>
          </ol>
        </div>
        <div class="cz-help">
          <h2>How We Can Help</h2>
          <ul class="checklist">
            <li><strong>Route planning:</strong> we map each day, with time to acclimatize and ways to cut the route short.</li>
            <li><strong>Guide connections:</strong> we introduce you to guiding organizations and outfitters in the area.</li>
            <li><strong>Permits and logistics:</strong> we arrange permits, park fees, transfers, accommodation and gear rental.</li>
            <li><strong>On-trip support:</strong> we send weather and trail updates, and you can call our support line 24/7.</li>
          </ul>
          <img style="object-position: 70% 62%" src="assets/img/photos/customize-planning.jpg" alt="Red gondolas rising through clouds above a snowy ridge scarred with ski tracks" loading="lazy">
        </div>
        </div>
        </div>
        <div class="wl-form">
        {form_open("custom-expedition-form", "Custom expedition enquiry", "Enquiry received", "Thank you for telling us about your trip. We'll be in touch to set up a planning call.")}
          <fieldset class="field cz-kind">
            <legend>What are you looking for? <span class="req">*</span></legend>
            <div class="cz-options">
              <label class="pay-choice-option"><input type="radio" name="looking to" value="Customize an existing trip" data-show="cz-trip" required><span><b>Customize one of your existing trips</b><small>Start from one of our trips and tell us what you'd like to change.</small></span></label>
              <label class="pay-choice-option"><input type="radio" name="looking to" value="Build a trip from scratch" data-show="cz-dest" required><span><b>Build a new trip from scratch</b><small>Tell us where you want to go and what you'd like to do there.</small></span></label>
            </div>
          </fieldset>
          <div class="field" id="cz-trip"><label for="c-trip">Which trip would you like to customize? <span class="req">*</span></label>
            <select id="c-trip" name="trip"><option value="">Select a trip…</option>{trip_options()}</select></div>
          <div class="field" id="cz-dest"><label for="c-dest">Where would you like to go? <span class="req">*</span></label><input id="c-dest" name="destination" placeholder="e.g. Cordillera Real, Bolivia"></div>
          <fieldset class="field" id="cz-act">
            <legend>Activities</legend>
            <div class="checks">
              {"".join(f'<label><input type="checkbox" name="activities" value="{a}"> {a}</label>' for a in ["Trekking", "Mountaineering", "Ski touring", "Climbing", "Bikepacking", "Surf", "Paddling", "Other"])}
            </div>
          </fieldset>
          <div class="form-row">
            <div class="field"><label for="c-name">Name <span class="req">*</span></label><input id="c-name" name="name" required autocomplete="name"></div>
            <div class="field"><label for="c-email">Email <span class="req">*</span></label><input id="c-email" name="email" type="email" required autocomplete="email"></div>
          </div>
          <div class="form-row">
            <div class="field"><label for="c-dates">Dates or season</label><input id="c-dates" name="dates" placeholder="e.g. July 2027, flexible"></div>
            <div class="field"><label for="c-size">Group size</label><input id="c-size" name="group size" type="number" min="1" max="50"></div>
          </div>
          <div class="form-row">
            <div class="field"><label for="c-exp">Experience level</label>
              <select id="c-exp" name="experience"><option value="">Select…</option><option>New to this activity</option><option>Some experience</option><option>Experienced</option><option>Expert / professional</option></select></div>
            <div class="field"><label for="c-style">Guiding preference</label>
              <select id="c-style" name="guiding"><option value="">Select…</option><option>Fully guided</option><option>Guided on key days</option><option>Self-supported with planning help</option><option>Not sure yet</option></select></div>
          </div>
          <div class="field"><label for="c-budget">Budget per person (USD)</label>
            <select id="c-budget" name="budget"><option value="">Select…</option><option>Under $2,000</option><option>$2,000 – $4,000</option><option>$4,000 – $7,000</option><option>$7,000+</option></select></div>
          <div class="field"><label for="c-details">Tell us more <span class="req">*</span></label><textarea id="c-details" name="details" required placeholder="What would you like to do or change? Is there anything we need to plan around?"></textarea></div>
          <div class="form-status" role="status" tabindex="-1" hidden></div>
          {PRIVACY_NOTE}<div><button class="btn" type="submit">Send Enquiry →</button></div>
        </form>
        </div>
      </div>
    </section>'''
    page("customize.html", "Customize Your Adventure", "Build your trip from scratch, or customize one of our existing trips. We help with the route, the permits, the travel, and a guide if you want one.", "customize", body)


# The owner's own words (2026-12-31), under the page title and in the bio.
FOUNDER_QUOTE = "“Seeing the world firsthand is the best way to understand it and grow passionate about conserving it. Contour Expeditions exists to bring that experience and passion that has shaped me to as many people as possible.”"


def build_about():
    body = f'''    <section class="hero hero-small hero-about">
      <img style="object-position: 50% 50%" src="assets/img/photos/about-hero-flags.jpg" alt="Colourful prayer flags strung across a sunlit rock face" fetchpriority="high">
      <div class="container">
        <h1>About Contour Expeditions</h1>
        <blockquote class="hero-quote"><p>{FOUNDER_QUOTE}</p><footer>Zane Heald, Founder</footer></blockquote>
      </div>
    </section>

    <div class="tl-navrow ab-tabs"><nav class="tl-nav tl-in" aria-label="On this page"><a href="#who">Who We Are</a><a href="#trips">Our Trips</a><a href="#why">Why Contour</a><a href="#values">What Matters to Us</a><a href="#zane">Meet Zane</a></nav></div>

    <section class="section section-panel" id="who">
      <div class="container split">
        <div>
          <span class="label">Our Story</span>
          <h2>Who We Are</h2>
          <p class="lead">Contour lines are the lines on a map that show how steep the land is. We plan our trips the same way: we study the land first, then work out the route.</p>
          <p>Contour Expeditions is a small company based in {BASE_CITY}. It started with planning trips for friends in the Andes, the Alps and the Balkans.</p>
          <p>Our Guided Expeditions are led by certified local partner guides. On our Self-Guided Adventures, we do the planning and booking, and you travel on your own. We also plan custom trips for people who already know where they want to go.</p>
        </div>
        <img style="aspect-ratio: 4 / 5; object-position: 50% 62%" src="assets/img/photos/about-story-ridge.jpg" alt="Three climbers on a rocky ridge look out over glaciers and jagged peaks in early morning light" loading="lazy">
      </div>
    </section>

    <hr class="route-divider">

    <section class="section" id="trips">
      <div class="container">
        <div class="section-head center"><span class="label">Our Trips</span><h2><a href="trip-catalog.html">Our Trips at a Glance</a></h2></div>
        {trip_numbers()}
        <p class="ab-all"><a class="btn" href="trip-catalog.html">Full Trip Catalog →</a></p>
      </div>
    </section>

    <section class="section section-panel" id="why" aria-labelledby="why-h">
      <div class="container">
        {why_contour()}
      </div>
    </section>

    <section class="section" id="values">
      <div class="container">
        <div class="section-head center"><span class="label">Our Values</span><h2>What Matters to Us</h2></div>
        <div class="why-split why-flip">
          <img src="assets/img/photos/peru-huayhuash-pack-train.jpg" alt="A muleteer leading pack animals along a rocky ridge in Peru" loading="lazy">
          <ul>
            {points_list(VALUES)}
          </ul>
        </div>
      </div>
    </section>

    <section class="section section-panel" id="zane">
      <div class="container">
        <div class="split founder">
          <figure>
            <img style="aspect-ratio: 4 / 5" src="assets/img/photos/about-zane.jpg" alt="Zane Heald, founder of Contour Expeditions, with his mom on a rocky summit above the clouds" loading="lazy">
            <figcaption>Zane Heald climbing the Grand Teton with his mom</figcaption>
          </figure>
          <div>
            <h2>Meet Our Founder: Zane Heald</h2>
            <!-- The bio and the quote are the owner's own words (2026-12-31). -->
            <p>Raised in the mountains of Colorado, Zane has spent his life exploring the wilderness and planning adventures around the world.</p>
            <p>Traveling to Chamonix, France as a teenager to climb and ski kick-started a dream to take the passion for his hometown mountains and apply it to seeing the remote corners of the world.</p>
            <p>Two decades later, and after many stints spent living in South America, West Africa, and Europe, Zane founded Contour Expeditions to share his love for wild places with as many people as possible.</p>
            <blockquote class="founder-quote">
              <p>{FOUNDER_QUOTE}</p>
              <footer>Zane Heald, Founder, Contour Expeditions</footer>
            </blockquote>
            {socials()}
          </div>
        </div>
      </div>
    </section>
'''
    page("about.html", "About", "Contour Expeditions is a small company in Golden, Colorado. We plan guided, self-guided and custom trips.", "about", body)


def trip_options():
    return "".join(
        "".join(f'<option value="{v["value"]}">{e(t["name"])}: {v["label"]} ({"Guided" if t["type"] == "guided" else "Self-Guided"})</option>' for v in t["variants"])
        if t.get("variants") else f'<option value="{t["slug"]}">{e(t["name"])} ({"Guided" if t["type"] == "guided" else "Self-Guided"})</option>'
        for t in TRIPS)


def group_options():
    return "".join(f'<option value="{n}"{" selected" if n == 2 else ""}>{n} {"person" if n == 1 else "people"}</option>' for n in range(1, 7)) + '<option value="7+">7 or more</option>'


def addon_fields(start_word="start date above"):
    return "".join(f'''<div class="field addon-field" data-addon-for="{" ".join(v["value"] for v in t["variants"] if v.get("addon"))}" hidden>
              <div class="checks"><label><input type="checkbox" name="add-on" value="{e(t["addon"]["name"])} ({t["addon"]["days"]} extra days before the start date)" disabled> Add {e(t["addon"]["name"])} ({t["addon"]["days"]} days, {t["addon"]["price"]} per person)</label></div>
              <p class="date-fields-note">{e(t["addon"]["text"])} Your {start_word} is the first day of the {noun(t)}.</p>
            </div>''' for t in TRIPS if t.get("addon") and t.get("variants"))


def transfer_fields():
    """Airport pickup and drop-off for trips that include transfers (owner, 2026-12-21: Fishermen's Trail).
    "No flights yet" lets the guest book now and confirm the places later."""
    out = ""
    check_figures(TRIPS, os.path.join(SITE, "tools/trip-sheets"))
    for t in TRIPS:
        tr = t.get("transfers")
        if not tr:
            continue
        values = " ".join(v["value"] for v in t.get("variants") or []) or t["slug"]
        sl = t["slug"]
        opts = lambda xs: "".join(f"<option>{e(x)}</option>" for x in xs)
        out += f'''<div class="field transfer-field" data-trips="{values}" hidden>
              <h3 class="step-sub">Airport transfers <span class="included-tag">Included</span></h3>
              <p class="date-fields-note">A private driver picks you up at the start and drops you off at the end. Tell us where now, or confirm later.</p>
              <div class="checks transfer-later"><label><input type="checkbox" name="transfers" value="No flights yet, will confirm pickup and drop-off later" disabled> I don't have flights yet. I'll confirm my pickup and drop-off later.</label></div>
              <div class="transfer-places">
                <div class="form-row">
                  <div class="field"><label for="f-pickup-{sl}">Pickup <span class="req">*</span></label>
                    <select id="f-pickup-{sl}" name="pickup" required disabled><option value="">Select</option>{opts(tr["pickup"])}</select></div>
                  <div class="field"><label for="f-arrive-{sl}">Arrival flight and time</label>
                    <input id="f-arrive-{sl}" name="arrival flight" placeholder="e.g. TP 202, 7:40 AM" autocomplete="off" disabled></div>
                </div>
                <div class="form-row">
                  <div class="field"><label for="f-dropoff-{sl}">Drop-off <span class="req">*</span></label>
                    <select id="f-dropoff-{sl}" name="drop-off" required disabled><option value="">Select</option>{opts(tr["dropoff"])}</select></div>
                  <div class="field"><label for="f-depart-{sl}">Departure flight and time</label>
                    <input id="f-depart-{sl}" name="departure flight" placeholder="e.g. TP 201, 1:15 PM" autocomplete="off" disabled></div>
                </div>
              </div>
            </div>'''
    return out


def calendar_fields(checkout=False):
    return "".join(date_fields(t, checkout=checkout) for t in TRIPS if t.get("availability")) + "".join(date_fields(t, v, checkout) for t in TRIPS for v in t.get("variants", []) if has_calendar(v))


def build_contact():
    """Get in Touch. The one form for every question (owner, 2026-12-29). When a trip is picked, or comes along
    from a trip page or the booking page, the group size and dates show below it, filled in."""
    trip_field = f'''<div class="field"><label for="trip-interest">Trip of interest</label>
              <select id="trip-interest" name="trip"><option value="">General enquiry</option>{trip_options()}<option value="custom">Custom expedition</option></select></div>
            <div id="ct-details" hidden>
              <div class="field"><label for="f-group">Group size</label>
                <select id="f-group" name="group size" disabled>{group_options()}</select>
                <p class="date-fields-note group-large-note" hidden>Larger groups are welcome. Tell us how many of you there are and we'll check what's possible.</p></div>
              {calendar_fields()}
              <div class="field" id="ct-when" hidden><label for="f-when">Preferred start date</label>
                <input class="date-input" type="date" id="f-when" name="start date" disabled></div>
              {addon_fields()}
            </div>'''
    side = f'''<h2>Reach Us</h2>
          <ul class="contact-list">
            <li><strong>Email</strong><a href="mailto:{EMAIL}">{EMAIL}</a></li>
            <li><strong>Phone</strong><a href="tel:{PHONE_TEL}">{PHONE}</a></li>
            <li><strong>WhatsApp</strong><a href="https://wa.me/{WHATSAPP_TEL}">Message us on WhatsApp</a></li>
            <li><strong>Based in</strong><span>{BASE_CITY}</span></li>
            <li><strong>Follow along</strong>{socials()}</li>
          </ul>
          <p>Ready to book? <a class="text-link" href="reserve.html">Book your adventure →</a></p>
          <p>Want us to plan a trip for you? See <a class="text-link" href="customize.html">Customize Your Adventure →</a></p>'''
    body = f'''    <section class="hero hero-small">
      <img style="object-position: 70% 45%" src="assets/img/photos/dolomites-hut-to-hut-sunset-rifugio.jpg" alt="Sunset over jagged Dolomite peaks beside a mountain hut with blue shutters" fetchpriority="high">
      <div class="container">
        <span class="label">Contact</span>
        <h1>Get in Touch</h1>
        <p class="subtitle">Send us a message about a trip, a custom expedition or anything else, and we'll get back to you.</p>
      </div>
    </section>

    <section class="section section-panel" style="padding-top:3rem">
      <div class="container split" style="align-items:start">
        <div id="contact-form">
          {form_open("contact-form-el", "Website enquiry", "Message received", "Thank you for your message. We'll get back to you.")}
            <div class="form-row">
              <div class="field"><label for="f-name">Name <span class="req">*</span></label><input id="f-name" name="name" required autocomplete="name"></div>
              <div class="field"><label for="f-email">Email <span class="req">*</span></label><input id="f-email" name="email" type="email" required autocomplete="email"></div>
            </div>
            {trip_field}
            <div class="field"><label for="f-msg">Message <span class="req">*</span></label><textarea id="f-msg" name="message" required></textarea></div>
            {PRIVACY_NOTE}<div class="form-status" role="status" tabindex="-1" hidden></div>
            <div><button class="btn" type="submit">Send Message →</button></div>
          </form>
        </div>
        <div>
          {side}
        </div>
      </div>
    </section>'''  # photo at the top (owner, 2026-12-29)
    page("contact.html", "Contact", "Contact Contour Expeditions by email, phone, WhatsApp or our contact form.", "contact", body)
    # Old links to "Ask About a Trip" open the same form, with the trip they carry
    with open(os.path.join(SITE, "enquire.html"), "w") as f:
        f.write('''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Contact | Contour Expeditions</title>
  <meta name="robots" content="noindex">
  <link rel="canonical" href="''' + abs_url("contact.html") + '''">
  <script>location.replace("/contact" + location.search + "#contact-form");</script>
  <noscript><meta http-equiv="refresh" content="0; url=/contact"></noscript>
</head>
<body><p><a href="/contact">Get in touch</a></p></body>
</html>
''')
    # The page was called /unguided-trips until 2026-12-30: old links, also in emails and trip sheets, go to the new address
    with open(os.path.join(SITE, "unguided-trips.html"), "w") as f:
        f.write('''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Self-Guided Adventures | Contour Expeditions</title>
  <meta name="robots" content="noindex">
  <link rel="canonical" href="''' + abs_url("self-guided-trips.html") + '''">
  <script>location.replace("/self-guided-trips" + location.search + location.hash);</script>
  <noscript><meta http-equiv="refresh" content="0; url=/self-guided-trips"></noscript>
</head>
<body><p><a href="/self-guided-trips">Self-Guided Adventures</a></p></body>
</html>
''')


def checkout_catalog(root=""):
    """Per trip (or trip version): what the booking summary needs. Prices are per person, in USD."""
    out = {}
    for t in TRIPS:
        ad = t.get("addon")
        for v in t.get("variants") or [None]:
            tv = {**t, **(v or {})}
            value = v["value"] if v else t["slug"]
            nights = (v or {}).get("nights") or (t.get("availability") or {}).get("nights")
            cal = bool(v and has_calendar(v)) or bool(not v and t.get("availability"))
            out[value] = {
                "name": t["name"], "label": v["label"] if v else "", "duration": tv.get("duration", ""),
                "nights": nights, "price": _usd(tv["price"]), "deposit": _usd(tv["deposit"]),
                "confirmed": bool((v or t).get("price_confirmed")), "img": img(t, root, "thumb"), "cal": cal,
                "transfers": bool(t.get("transfers")), "balance_days": 60 if t["type"] == "guided" else 45,
                "addon": {"name": ad["name"], "days": ad["days"], "price": _usd(ad["price"])} if ad and v and v.get("addon") else None,
            }
    return out


# The natural events named first in the waitlist page's explanation (owner, 2026-12-29). Trips not listed use the mountain one.
WAITLIST_EVENTS = {
    "morocco-surf-safari": "storms, large swells or flooding that can close roads, change plans, or make surfing unsafe for visitors",
    "balkans-bikepacking": "heavy rain, rockfall or landslides that can close roads, change routes, or make trails unsafe for visitors",
    "swiss-via-alpina": "heavy snow, changes to glaciers, or rockfall that can close huts, change routes, or make trails unsafe for visitors",  # owner's words; only where there are glaciers
    "portugal-fishermens-trail": "storms, wildfires or cliff erosion that can close guesthouses, change routes, or make trails unsafe for visitors",
    "peru-huayhuash": "heavy rain, snow or landslides that can close roads, change routes, or make trails unsafe for visitors",
    "ecuador-mountaineering": "heavy snow, changes to glaciers, or volcanic activity that can close huts, change routes, or make a climb unsafe for visitors",
}
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]


def waitlist_windows(x, when, year, nights):
    """[(first, last)] start dates of the waitlist season: the trip's own booking windows moved to that year, or worked out
    from the "When to Go" months, with the last start early enough to finish in the season."""
    wins = (x.get("start_dates") or {}).get("windows")
    if wins:
        add = int(year) - int(wins[0][0][:4])
        return [[f"{int(d[:4]) + add}{d[4:]}" for d in w] for w in wins]
    out = []
    part = r"(?:(early|mid|late)[- ])?(" + "|".join(MONTHS) + ")"
    for a, m1, b, m2 in _re.findall(part + r"(?: to " + part + ")?", when, _re.I):
        i, j = MONTHS.index(m1) + 1, MONTHS.index(m2 or m1) + 1
        y = int(year)
        first = datetime.date(y, i, {"mid": 15, "late": 25}.get(a.lower(), 1))
        y += j < i
        end = datetime.date(y, j, {"early": 10, "mid": 15}[b.lower()]) if b and b.lower() != "late" else datetime.date(y + j // 12, j % 12 + 1, 1) - datetime.timedelta(1)
        out.append([first.isoformat(), (end - datetime.timedelta(nights)).isoformat()])
    assert out, f"No season dates in {when!r}"
    return out


def waitlist_catalog():
    """Every trip and version with a waitlist row in Dates & Prices, and what its waitlist form shows."""
    base = checkout_catalog()
    out = {}
    for t in TRIPS:
        for v in t.get("variants") or [None]:
            rows = [(o[0], o[2]) for o in booking_options(t, v, "")] if v else [(d, s) for d, _, s in t["dates"]]
            row = next((label for label, s in rows if s == "waitlist"), None)
            if not row:
                continue
            value = v["value"] if v else t["slug"]
            when = STAY[f'{t["slug"]}/{v["key"]}' if v else t["slug"]][4]
            year = _re.search(r"20\d\d(–\d\d)?", row)[0]  # a winter season reads "2028–29"
            nights = v["nights"] if v else int(_re.match(r"\d+", t["duration"])[0]) - 1
            c = base[value]
            out[value] = {"name": c["name"], "label": c["label"], "duration": c["duration"], "img": c["img"],
                          "events": WAITLIST_EVENTS.get(t["slug"], "heavy snow or rockfall that can close huts, change routes, or make trails unsafe for visitors"),
                          "year": year, "when": when, "nights": nights, "windows": waitlist_windows(v or t, when, year[:4], nights), "open": next((_re.findall(r"20\d\d(?:–\d\d)?", d)[-1] for d, s in rows if s != "waitlist"), ""),  # the season people can book now
                          "soon": ((v or t).get("soon") or "").split(". ")[0]}
    return out


def build_waitlist():
    """Join the Waitlist (owner, 2026-12-29): opened from a trip's Waitlist buttons with that trip filled in. It explains why
    we can't book more than a year ahead. Don't promise more than the owner's own wording does, and take no payment."""
    cat = waitlist_catalog()
    opts = "".join(f'<option value="{k}">{e(c["name"])}{": " + e(c["label"]) if c["label"] else ""}</option>' for k, c in cat.items())
    body = f'''    <section class="page-intro">
      <div class="container">
        <span class="label">Waitlist</span>
        <h1>Join the Waitlist</h1>
      </div>
      <div class="container wl">
        <div class="wl-top">
        <p class="wl-trip" aria-live="polite" hidden></p>
        <div class="wl-why">
          <p>Going into the wild places of the world can often present unpredictable events such as <span class="wl-events">heavy snow or rockfall that can close huts, change routes, or make trails unsafe for visitors</span>. <strong class="wl-priority">Due to these variable conditions, we don't accept trip deposits until the year prior to the reservation start date.</strong></p>
          <p>Instead, we have a waitlist for <strong class="wl-name">our trips</strong> to collect when you'd like to go and any special requests. Once we receive your request <strong class="wl-priority">you'll have priority on your requested dates</strong> as soon as they become available and we'll work with you to build your dream expedition.</p>
          <p>Once you submit the following form, we'll be in touch to confirm your place on the waitlist, and the date when you'll be able to place a deposit on your reservation.</p>
          <p class="wl-soon" hidden></p>
        </div>
        </div>
        <div class="wl-side">
        <div class="wl-follow">
        <aside class="summary-card wl-card" aria-label="Your trip" hidden>
          <img class="summary-img" alt="">
          <div class="summary-body">
            <span class="label">Your Trip</span>
            <h3 class="summary-name"></h3>
            <p class="summary-version"></p>
            <dl class="summary-rows"></dl>
            <p class="summary-note wl-sooner" hidden><a class="text-link" href="reserve.html">See available dates →</a></p>
          </div>
        </aside>
        <div class="wl-next">
          <h2>What Happens Next</h2>
          <ol class="steps steps-compact">
            <li><span class="pin">1</span><div><h3>You Send Your Request</h3><p>Tell us your trip, your dates and how to reach you.</p></div></li>
            <li><span class="pin">2</span><div><h3>We Confirm the Details</h3><p>We confirm your place on the waitlist, and the date when you'll be able to place a deposit on your reservation.</p></div></li>
            <li><span class="pin">3</span><div><h3>You Book</h3><p>Once booking opens for your dates, you can reserve your trip. Your trip isn't reserved until then.</p></div></li>
            <li><span class="pin">4</span><div><h3>Begin Your Adventure</h3><p>We send you your trip details before you leave. Then it's time to go.</p></div></li>
          </ol>
        </div>
        </div>
        </div>
        <div class="wl-form" id="waitlist-form">
          {form_open("waitlist-form-el", "Waitlist request", "Waitlist Request Received", "Thank you. We'll be in touch to confirm your place on the waitlist, and the date when you'll be able to place a deposit on your reservation.")}
            <input type="hidden" name="season" value="">
            <div class="field"><label for="trip-interest">Trip <span class="req">*</span></label>
              <select id="trip-interest" name="trip" required><option value="">Select a trip</option>{opts}</select></div>
            <div class="form-row">
              <div class="field"><label for="f-date1">Preferred start date <span class="req">*</span></label><input class="date-input" id="f-date1" name="preferred start date" placeholder="Select start date" readonly aria-haspopup="dialog" aria-describedby="f-date-hint"></div>
              <div class="field"><label for="f-end1">End date</label><input class="date-input" id="f-end1" name="preferred end date" placeholder="Select end date" readonly aria-haspopup="dialog"></div>
            </div>
            <div class="form-row">
              <div class="field"><label for="f-date2">Second choice start date</label><input class="date-input" id="f-date2" name="second choice start date" placeholder="Select start date" readonly aria-haspopup="dialog" aria-describedby="f-date-hint"></div>
              <div class="field"><label for="f-end2">Second choice end date</label><input class="date-input" id="f-end2" name="second choice end date" placeholder="Select end date" readonly aria-haspopup="dialog"></div>
            </div>
            <p class="date-fields-note wl-hint" id="f-date-hint" hidden></p>
            <div class="form-row">
              <div class="field"><label for="f-flex">How flexible are you?</label>
                <select id="f-flex" name="flexibility"><option value="days">A few days earlier or later</option><option value="weeks">A week or two earlier or later</option><option value="season">Any time in the season</option><option value="none">Only the dates above</option></select></div>
              <div class="field"><label for="f-group">Group size</label>
                <select id="f-group" name="group size">{group_options()}</select></div>
            </div>
            <p class="date-fields-note group-large-note wl-hint" hidden>Larger groups are welcome. Tell us how many of you there are under "Requests".</p>
            <div class="form-row">
              <div class="field"><label for="f-name">Name <span class="req">*</span></label><input id="f-name" name="name" required autocomplete="name"></div>
              <div class="field"><label for="f-email">Email <span class="req">*</span></label><input id="f-email" name="email" type="email" required autocomplete="email"></div>
            </div>
            <div class="field"><label for="f-phone">Phone</label><input id="f-phone" name="phone" type="tel" autocomplete="tel"></div>
            <div class="field"><label for="f-msg">Requests</label><p class="field-hint" id="f-msg-hint">Tell us about anything you'd like us to know or plan for, or ask us a question.</p><textarea id="f-msg" name="requests" aria-describedby="f-msg-hint"></textarea></div>
            {PRIVACY_NOTE}<div class="form-status" role="status" tabindex="-1" hidden></div>
            <div><button class="btn" type="submit">Join the Waitlist →</button><p class="field-hint wl-free">You don't pay anything now. Once the reservation window opens we'll take a deposit and finalize your reservation details. By joining the waitlist, you will have priority on your selected dates but we are not able to confirm your reservation at this time.</p></div>
          </form>
          <dialog class="date-dialog wl-dates" aria-labelledby="wl-dates-title">
            <div class="hut-cal wl-cal">
              <div class="hut-cal-head"><h3 id="wl-dates-title">Preferred Dates</h3><button type="button" class="date-dialog-close" aria-label="Close">×</button></div>
              <p class="hut-cal-summary"></p>
              <div class="hut-cal-nav"><button type="button" class="hut-cal-prev" aria-label="Previous month">‹</button><span class="hut-cal-month" aria-live="polite"></span><button type="button" class="hut-cal-next" aria-label="Next month">›</button></div>
              <div class="hut-cal-grid"></div>
              <ul class="hut-cal-legend"><li><i class="available"></i>In season</li><li><i class="closed"></i>Out of season</li></ul>
              <p class="hut-cal-selection" aria-live="polite"></p>
              <p class="cal-help">Need other dates? Tell us under "Requests" and we may be able to help.</p>
              <div class="date-dialog-actions"><button type="button" class="btn btn-outline btn-small date-cancel">Cancel</button><button type="button" class="btn btn-small date-apply" disabled>Use These Dates</button></div>
            </div>
          </dialog>
        </div>
      </div>
    </section>'''
    extra = f'\n  <script type="application/json" id="waitlist-trips">{json.dumps(cat, ensure_ascii=False)}</script>'
    page("waitlist.html", "Join the Waitlist", "Join the waitlist for a Contour Expeditions trip that isn't open for booking yet.", "waitlist", body, scripts_extra=extra, index=False)


def build_checkout():
    """Book Your Adventure: a three-step checkout (owner, 2026-12-20), modelled on hosted travel checkouts:
    1 Package (trip, group, dates, add-on), 2 Traveller details, 3 Billing. A summary card follows along.
    Payable trips (payments.py) go to Stripe after step 3; every other trip sends a booking request."""
    nocal = " ".join(k for k, c in checkout_catalog().items() if not c["cal"])
    groups = group_options()
    countries = "".join(f"<option>{c}</option>" for c in ("United States", "Canada", "United Kingdom", "Australia", "New Zealand", "Ireland", "Germany", "France", "Switzerland", "Italy", "Spain", "Netherlands", "Other"))
    step_actions = lambda back, nxt: f'''<div class="step-actions">{'<button class="btn btn-outline step-back" type="button">← Back</button>' if back else ""}{nxt}</div>'''
    body = f'''    <section class="page-intro page-intro-tight">
      <div class="container">
        <span class="label">Reservations</span>
        <h1>Book Your Adventure</h1>
        <p class="lead">Booking takes three steps. First you confirm your trip, then you tell us who's coming, then you fill in the billing details.</p>
      </div>
    </section>

    <section class="section section-panel checkout-section">
      <div class="container">
        <ol class="checkout-steps" aria-label="Booking steps">
          <li data-step="1" aria-current="step"><span class="pin">1</span><span class="step-name">Trip</span></li>
          <li data-step="2"><span class="pin">2</span><span class="step-name">Traveller Details</span></li>
          <li data-step="3"><span class="pin">3</span><span class="step-name">Billing</span></li>
        </ol>
        <div class="checkout">
          <div id="booking-form">
            {form_open("booking-form-el", "Booking request", "Booking request received", "We'll check availability, then email you to confirm your booking and deposit.").replace('class="form"', 'class="form checkout-form" novalidate')}
            <fieldset class="checkout-step" data-step="1">
              <legend><h2 class="step-title" tabindex="-1">Confirm Your Trip</h2></legend>
              <div class="field"><label for="trip-interest">Trip <span class="req">*</span></label>
                <select id="trip-interest" name="trip" required><option value="">Select a trip</option>{trip_options()}</select></div>
              <div class="field"><label for="f-group">Number of travellers</label>
                <select id="f-group" name="group size">{groups}</select>
                <p class="date-fields-note group-large-note" hidden>For groups of more than 6, we check availability before we take any payment. Continue to the next step to send us your booking request.</p></div>
              {calendar_fields(checkout=True)}
              <div class="field nocal-field" data-trips="{nocal}" hidden><label for="f-pref-date">Preferred start date <span class="req">*</span></label>
                <input id="f-pref-date" name="preferred start date" type="date" disabled>
                <p class="date-fields-note">We haven't published dates for this trip yet. Tell us when you'd like to go, and we'll confirm whether it's possible.</p></div>
              {addon_fields()}
              {transfer_fields()}
              <p class="step-error" role="alert" hidden></p>
              {step_actions(False, '<button class="btn step-next" type="button">Continue to Traveller Details →</button>')}
              <p class="not-ready">Not ready to book yet? <a class="text-link" data-booking-ask target="_blank" rel="noopener" href="contact.html#contact-form">Ask us about this trip →</a></p>
            </fieldset>
            <fieldset class="checkout-step" data-step="2" hidden>
              <legend><h2 class="step-title" tabindex="-1">Traveller Details</h2></legend>
              <h3 class="step-sub">Lead traveller</h3>
              <div class="form-row">
                <div class="field"><label for="f-name">Full name <span class="req">*</span></label><input id="f-name" name="name" required autocomplete="name"></div>
                <div class="field"><label for="f-email">Email <span class="req">*</span></label><input id="f-email" name="email" type="email" required autocomplete="email"></div>
              </div>
              <div class="form-row">
                <div class="field"><label for="f-phone">Phone <span class="req">*</span></label><input id="f-phone" name="phone" type="tel" required autocomplete="tel"></div>
                <div class="field"><label for="f-country">Country of residence <span class="req">*</span></label><select id="f-country" name="country" required autocomplete="country-name"><option value="">Select</option>{countries}</select></div>
              </div>
              <div class="field"><label for="f-home-line1">Home address <span class="req">*</span></label><input id="f-home-line1" name="home address" required autocomplete="address-line1"></div>
              <div class="form-row">
                <div class="field"><label for="f-home-city">City <span class="req">*</span></label><input id="f-home-city" name="home city" required autocomplete="address-level2"></div>
                <div class="field"><label for="f-home-region">State / region</label><input id="f-home-region" name="home region" autocomplete="address-level1"></div>
              </div>
              <div class="form-row">
                <div class="field"><label for="f-home-zip">Postal code <span class="req">*</span></label><input id="f-home-zip" name="home postal code" required autocomplete="postal-code"></div>
                <div></div>
              </div>
              <div class="other-travellers" hidden>
                <h3 class="step-sub">Other travellers</h3>
                <p class="date-fields-note">Give each name as it appears on the person's passport. We need it to book huts and permits.</p>
                <div class="other-travellers-list"></div>
              </div>
              <h3 class="step-sub">Emergency contact</h3>
              <p class="date-fields-note">Give us someone we can reach if anything happens during the trip. Choose a person who isn't travelling with you.</p>
              <div class="form-row">
                <div class="field"><label for="f-ec-name">Full name <span class="req">*</span></label><input id="f-ec-name" name="emergency contact name" required autocomplete="off"></div>
                <div class="field"><label for="f-ec-rel">Relationship</label><input id="f-ec-rel" name="emergency contact relationship" placeholder="e.g. partner, parent, friend" autocomplete="off"></div>
              </div>
              <div class="form-row">
                <div class="field"><label for="f-ec-phone">Phone <span class="req">*</span></label><input id="f-ec-phone" name="emergency contact phone" type="tel" required autocomplete="off"></div>
                <div class="field"><label for="f-ec-email">Email</label><input id="f-ec-email" name="emergency contact email" type="email" autocomplete="off"></div>
              </div>
              <h3 class="step-sub">Anything we should know</h3>
              <div class="field"><label for="f-diet">Dietary restrictions or allergies</label><p class="field-hint" id="f-diet-hint">Tell us about everyone in your group, so we can let the huts and guides know. Leave this blank if there are none.</p><textarea id="f-diet" name="dietary restrictions or allergies" aria-describedby="f-diet-hint" rows="3"></textarea></div>
              <div class="field"><label for="f-msg">Anything else we should know?</label><p class="field-hint" id="f-msg-hint">For example, your travel plans, medical conditions, experience, or a birthday during the trip.</p><textarea id="f-msg" name="anything else" aria-describedby="f-msg-hint"></textarea></div>
              {step_actions(True, '<button class="btn step-next" type="button">Continue to Billing →</button>')}
            </fieldset>
            <fieldset class="checkout-step" data-step="3" hidden>
              <legend><h2 class="step-title" tabindex="-1">Billing</h2></legend>
              <div class="pay-choice" role="radiogroup" aria-labelledby="pay-choice-title" hidden>
                <h3 class="step-sub" id="pay-choice-title">How much would you like to pay today?</h3>
                <label class="pay-choice-option"><input type="radio" name="payment option" value="Deposit today, balance later" data-kind="deposit" checked disabled><span class="pay-choice-body"><span class="pay-choice-head"><strong>Pay the deposit</strong><strong class="pay-choice-amount"></strong></span><span class="pay-choice-text"></span></span></label>
                <label class="pay-choice-option"><input type="radio" name="payment option" value="Full price today" data-kind="full" disabled><span class="pay-choice-body"><span class="pay-choice-head"><strong>Pay in full</strong><strong class="pay-choice-amount"></strong></span><span class="pay-choice-text"></span></span></label>
              </div>
              <div class="field discount-field" hidden><label for="f-code">Discount code</label>
                <p class="field-hint" id="f-code-hint">Leave this blank if you don't have one. If you pay a deposit today, the discount comes off your balance, not your deposit.</p>
                <input id="f-code" name="discount code" autocomplete="off" autocapitalize="characters" spellcheck="false" maxlength="40" aria-describedby="f-code-hint" disabled></div>
              <div class="pay-plan" aria-live="polite"></div>
              <p class="pay-plan-custom">Not ready to book today? <a class="text-link" href="customize.html" target="_blank" rel="noopener">Let's work together</a> to make this your dream trip.</p>
              <h3 class="step-sub">Billing address</h3>
              <div class="field"><label for="f-bill-name">Name of person paying <span class="req">*</span></label><input id="f-bill-name" name="billing name" required autocomplete="billing name"></div>
              <div class="field"><label for="f-bill-line1">Address <span class="req">*</span></label><input id="f-bill-line1" name="billing address" required autocomplete="billing address-line1"></div>
              <div class="form-row">
                <div class="field"><label for="f-bill-city">City <span class="req">*</span></label><input id="f-bill-city" name="billing city" required autocomplete="billing address-level2"></div>
                <div class="field"><label for="f-bill-region">State / region</label><input id="f-bill-region" name="billing region" autocomplete="billing address-level1"></div>
              </div>
              <div class="form-row">
                <div class="field"><label for="f-bill-zip">Postal code <span class="req">*</span></label><input id="f-bill-zip" name="billing postal code" required autocomplete="billing postal-code"></div>
                <div class="field"><label for="f-bill-country">Country <span class="req">*</span></label><select id="f-bill-country" name="billing country" required autocomplete="billing country-name"><option value="">Select</option>{countries}</select></div>
              </div>
              <div class="field checks"><label><input type="checkbox" name="confirmed" value="Yes" required> I confirm these details are correct and understand my booking is confirmed once we've checked availability.</label></div>
              <div class="field checks terms-field"><label><input type="checkbox" name="terms" value="Agreed to the Booking Terms and Cancellation Policy" required> <span>I have read and agree to the <a class="text-link" href="terms.html" target="_blank">Booking Terms</a> and <a class="text-link" href="cancellation-policy.html" target="_blank">Cancellation Policy</a>. <span class="req">*</span></span></label></div>
              <div class="form-status" role="status" tabindex="-1" hidden></div>
              {step_actions(True, '<button class="btn checkout-submit" type="submit">Request to Book →</button>')}
              <p class="pay-note"></p>
            </fieldset>
          </form>
          </div>
          <aside class="checkout-summary" aria-label="Your trip">
            <div class="summary-card">
              <img class="summary-img" alt="" hidden>
              <div class="summary-body">
                <span class="label">Your Trip</span>
                <h3 class="summary-name">Choose a trip</h3>
                <p class="summary-version"></p>
                <dl class="summary-rows"></dl>
                <p class="summary-note"></p>
              </div>
            </div>
            <p class="summary-help">Have a question first? <a class="text-link" data-booking-ask target="_blank" rel="noopener" href="contact.html#contact-form">Ask about this trip →</a></p>
          </aside>
        </div>
      </div>
    </section>'''
    pay = payments.site_config()
    extra = f'\n  <script type="application/json" id="checkout-trips">{json.dumps(checkout_catalog())}</script>'
    if pay:
        extra += f'\n  <script type="application/json" id="pay-config">{json.dumps(pay)}</script>'
    page("reserve.html", "Book Your Adventure", "Book a guided or self-guided trip with Contour Expeditions. Confirm your trip, add traveller details, and pay online.", "reserve", body, scripts_extra=extra)


# The order page only looks up an order that exists, so it has the script's address even while SHOP_ORDERS is empty. Not secret.
ORDER_STATUS = "https://script.google.com/macros/s/AKfycbwVyh3L6KR_d_l9JeHgOC0CGmaaUvfPUtjq8PSlZKv2GTDXRJCrZ3l79mUx3CXf8X59/exec"


def build_order():
    """Where "Track Your Order" in the shop's emails goes (owner, 2026-12-31): /order#CE-7KQ4XM. Not in the sitemap. Behaviour: "Order page" in main.js."""
    body = f'''    <section class="page-intro od" data-status="{ORDER_STATUS}">
      <div class="container narrow">
        <h1>Your Order</h1>
        <form class="od-find" novalidate><label for="od-n">Order number</label><div><input id="od-n" autocomplete="off" autocapitalize="characters" spellcheck="false" maxlength="12" placeholder="CE-7KQ4XM"><button class="btn" type="submit">Find My Order</button></div></form>
        <p class="od-note" role="status">Your order number is in the email we sent you after you paid.</p>
        <div class="od-box" hidden></div>
        <noscript><p>This page needs JavaScript. Please turn it on, or <a class="text-link" href="/contact.html">contact us</a> with your order number.</p></noscript>
      </div>
    </section>'''
    page("order.html", "Your Order", "See where your Contour Expeditions merchandise order is.", "", body, root="/", index=False)


def build_booking_confirmed():
    """Where Stripe sends guests after paying (Payment Link redirect). Not in the sitemap."""
    body = f'''    <section class="page-intro">
      <div class="container narrow">
        <span class="label">Booking received</span>
        <h1>Let the Adventures Begin</h1>
        <p class="lead pay-done" data-kind="deposit" hidden>Thank you! We have your booking deposit, and you will receive an email confirming your reservation shortly. The remainder of your balance will be charged automatically 45 days before your start date.</p>
        <p class="lead pay-done" data-kind="full" hidden>Thank you! We have your full payment, and you will receive an email confirming your reservation shortly.</p>
        <p class="lead pay-done" data-kind="">Thank you! We have your booking, and you will receive an email confirming your reservation shortly.</p>
        <p class="lead">Next, we'll work with each hut along your route to reserve your beds for every night of the trek. We're looking forward to helping you see a new corner of the world.</p>
        <p>Paid from a bank account? It can take up to 4 business days to clear, and we book the huts once it does. Questions? Email <a class="text-link" href="mailto:{EMAIL}">{EMAIL}</a> or call <a class="text-link" href="tel:{PHONE_TEL}">{PHONE}</a>.</p>
      </div>
    </section>

    <section class="section" aria-labelledby="next-h">
      <div class="container">
        <div class="section-head"><span class="label">After You Book</span><h2 id="next-h">What Happens Next</h2></div>
        <ol class="steps">
          <li><span class="pin">1</span><div><h3>We Book Your Huts</h3><p>We aim to confirm every hut within 3 business days. If a hut's booking season hasn't opened yet, we book as soon as it does.</p></div></li>
          <li><span class="pin">2</span><div><h3>Welcome Pack</h3><p>We send you a packing list, travel details, and access to the Contour app with your trip map. We'll also ask for your travel insurance details, medical form and signed waiver.</p></div></li>
          <li><span class="pin">3</span><div><h3>Planning Call</h3><p>About 8 weeks before you go, we call you to talk about the route, how to get there and back, your gear and any questions you have.</p></div></li>
          <li><span class="pin">4</span><div><h3>Your Trip</h3><p>Before you leave, you'll have your trip sheet, GPX route, hut booking details and the number for our 24/7 support line.</p></div></li>
        </ol>
        <p style="width:fit-content;margin:2.5rem auto 0"><a class="btn" href="/index.html">Go to the Home Page →</a></p>
      </div>
    </section>'''
    page("booking-confirmed.html", "Booking Received", "Your Contour Expeditions booking payment was received.", "", body, root="/", index=False)


def md_inline(text):
    import re
    t = e(text, quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    return re.sub(r"\[([^\]]+)\]\((/[a-z-]*)\)", lambda m: f'<a class="text-link" href="{m.group(2)}.html">{m.group(1)}</a>', t)


def md_to_html(md):
    """Just enough Markdown for the legal pages: ## headings, paragraphs, - and 1. lists, pipe tables, **bold**, [links](/page)."""
    out, lines, i = [], md.strip().split("\n"), 0
    while i < len(lines):
        ln = lines[i]
        if not ln.strip():
            i += 1
        elif ln.startswith("## "):
            out.append(f'<h2 id="{_re.sub(r"[^a-z]+", "-", ln[3:].lower()).strip("-")}">{md_inline(ln[3:])}</h2>'); i += 1  # the id is for links from the search
        elif ln.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append([c.strip() for c in lines[i].strip("|").split("|")]); i += 1
            head, body = rows[0], [r for r in rows[2:]]
            out.append('<div class="table-wrap"><table class="legal-table"><thead><tr>' + "".join(f"<th>{md_inline(c)}</th>" for c in head) + "</tr></thead><tbody>"
                       + "".join("<tr>" + "".join(f"<td>{md_inline(c)}</td>" for c in r) + "</tr>" for r in body) + "</tbody></table></div>")
        elif ln.startswith("- ") or ln[:3].rstrip(".").isdigit() and ". " in ln[:4]:
            tag = "ul" if ln.startswith("- ") else "ol"
            items = []
            while i < len(lines) and (lines[i].startswith("- ") if tag == "ul" else (lines[i][:1].isdigit() and ". " in lines[i][:4])):
                items.append(lines[i].split(" ", 1)[1]); i += 1
            out.append(f"<{tag}>" + "".join(f"<li>{md_inline(x)}</li>" for x in items) + f"</{tag}>")
        else:
            para = []
            while i < len(lines) and lines[i].strip() and not lines[i].startswith(("## ", "|", "- ")):
                para.append(lines[i]); i += 1
            out.append(f"<p>{md_inline(' '.join(para))}</p>")
    return "\n          ".join(out)


LEGAL_PAGES = [
    ("terms", "Booking Terms", "Booking Terms", "Booking terms and conditions for Contour Expeditions guided and self-guided trips: deposits, balances, changes and your responsibilities."),
    ("cancellation-policy", "Cancellation and Refund Policy", "Cancellation Policy", "Contour Expeditions cancellation and refund policy: deposits are fully refundable up to 90 days before departure."),
    ("privacy", "Privacy Policy", "Privacy Policy", "How Contour Expeditions collects, uses and protects your personal information."),
]


def build_legal():
    for slug, title, heading, desc in LEGAL_PAGES:
        with open(os.path.join(os.path.dirname(__file__), "legal", slug + ".md")) as f:
            content = md_to_html(f.read())
        body = f'''    <section class="page-intro">
      <div class="container narrow">
        <span class="label">Policies</span>
        <h1>{heading}</h1>
        <p class="legal-updated">Last updated {LEGAL_UPDATED[slug]}</p>
      </div>
    </section>

    <section class="section section-panel legal" style="padding-top:2.5rem">
      <div class="container narrow">
          {content}
      </div>
    </section>'''
        page(slug + ".html", title, desc, "", body)


def build_404():
    body = '''    <section class="page-intro" style="min-height:50vh">
      <div class="container narrow">
        <span class="label">404</span>
        <h1>Page Not Found</h1>
        <p class="lead">This page doesn't exist, or it has moved.</p>
        <a class="btn" href="/index.html">Go to the Home Page →</a>
      </div>
    </section>'''
    page("404.html", "Page Not Found", "Page not found.", "", body, root="/", index=False)


def build_trip_list():
    """assets/data/trips.json: names, prices, huts and trip sheets for the guest emails and the bookings Sheet (trip_emails.py)."""
    f = os.path.join(SITE, "assets/data/trips.json")
    before = json.load(open(f, encoding="utf-8"))["trips"] if os.path.exists(f) else {}
    data = trip_emails.trip_list(TRIPS, payments.PAYMENTS, lambda t, v: option_names(t, v)[0], _usd,
                                 os.path.join(SITE, "tools/trip-sheets/output"), before)
    with open(f, "w", encoding="utf-8") as out:
        json.dump(data, out, ensure_ascii=False, indent=1)


def build_favicon():
    with open(os.path.join(SITE, "assets/img/favicon.svg"), "w") as f:
        f.write(LOGO.replace('aria-hidden="true"', 'xmlns="http://www.w3.org/2000/svg"').replace("currentColor", "#1f2326") + "\n")


if __name__ == "__main__":
    os.makedirs(os.path.join(SITE, "assets/img/placeholders"), exist_ok=True)
    make_placeholders()
    os.makedirs(os.path.join(SITE, "assets/data"), exist_ok=True)
    build_trip_list()  # first: it stops the build when a bookable trip is missing something
    for t in TRIPS:
        for v in t.get("variants", []):
            if v.get("season_window") and v["availability"]["data"].startswith("/assets/"):
                # Hut-to-hut version without live hut data yet: every in-season start date counts as
                # "booking opens soon" (null beds), like unpublished seasons on the Via Alpina calendar.
                a, b = (_dt.date.fromisoformat(x) for x in v["season_window"])
                n = v["availability"]["nights"]
                days = {}
                d = a
                while d + _dt.timedelta(days=n - 1) <= b:
                    days[d.isoformat()] = [None] * n
                    d += _dt.timedelta(days=1)
                huts = v.get("huts") or [{"name": f"Night {i + 1}"} for i in range(n)]
                with open(os.path.join(SITE, v["availability"]["data"].lstrip("/")), "w") as f:
                    json.dump({"trip": v["value"], "huts": huts, "season": v["availability"]["season"], "days": days}, f, ensure_ascii=False, indent=1)
            if not v.get("departures"):
                continue
            # Sample departures until real dates arrive: one "place" count per start date.
            days = {iso: [spots] for iso, spots in v["departures"]}
            with open(os.path.join(SITE, "assets/data", v["value"] + ".json"), "w") as f:
                json.dump({"huts": [{"name": "Group departure"}], "rowLabel": "Departure", "unit": "place",
                           "closedLabel": "No departure", "days": days}, f, indent=1)
        build_trip(t)
    SITEMAP.sort(key=lambda p: (p != "index.html", p.startswith("trips/"), p))
    build_home()
    build_listing("guided")
    build_listing("unguided")
    build_catalog()
    build_customize()
    build_about()
    build_merchandise()
    build_gallery()
    build_contact()
    build_checkout()
    build_waitlist()
    build_404()
    build_booking_confirmed()
    build_order()
    build_legal()
    import datetime
    today = datetime.date.today().isoformat()
    urls = "".join(f"  <url><loc>{abs_url(p)}</loc><lastmod>{today}</lastmod></url>\n" for p in sorted(SITEMAP, key=lambda p: (p != "index.html", p.startswith("trips/"), p)))
    with open(os.path.join(SITE, "sitemap.xml"), "w") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "</urlset>\n")
    with open(os.path.join(SITE, "robots.txt"), "w") as f:
        f.write("User-agent: *\nAllow: /\n\nSitemap: " + SITE_URL + "sitemap.xml\n")
    print("built")
