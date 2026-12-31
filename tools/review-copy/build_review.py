"""Build the private review copy of the website: every published page as a Claude artifact the owner can comment on.

    python3 -I tools/review-copy/build_review.py OUT_DIR

Run it after build.py. It copies the pages and only the files they use, turns clean links into .html links, stops the forms
from sending, and adds a bar with a page picker. Publish OUT_DIR to the artifact named in CLAUDE.md ("Review copy")."""
import base64, glob, html, io, json, os, re, shutil, sys

from PIL import Image  # pip install pillow

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.abspath(sys.argv[1])
MAIN = [("index", "Home"), ("self-guided-trips", "Self-Guided Adventures"), ("guided-trips", "Guided Expeditions"), ("customize", "Customize"),
        ("about", "About"), ("trip-catalog", "Full Trip Catalog"), ("merchandise", "Merchandise"), ("photo-gallery", "Photo Gallery"), ("contact", "Get in Touch"), ("reserve", "Book Your Adventure"), ("waitlist", "Join the Waitlist"),
        ("booking-confirmed", "Booking received"), ("404", "Page not found"), ("terms", "Booking terms"),
        ("cancellation-policy", "Cancellation policy"), ("privacy", "Privacy policy")]
TRIPS = [("swiss-via-alpina", "Via Alpina"), ("dolomites-hut-to-hut", "Dolomites Hut to Hut"), ("picos-de-europa", "Anillo de Picos"),
         ("portugal-fishermens-trail", "Fishermen's Trail"), ("slovenia-julian-alps", "Julian Alps"), ("balkans-bikepacking", "Balkans"),
         ("peru-huayhuash", "Peru"), ("ecuador-mountaineering", "Ecuador"), ("dolomites-multisport", "Dolomites Multisport"),
         ("morocco-surf-safari", "Morocco")]
PAGES = MAIN + [("trips/" + s, n) for s, n in TRIPS]
NAMES = {p for p, _ in PAGES}
found = {f[len(REPO) + 1:-5] for f in glob.glob(REPO + "/*.html") + glob.glob(REPO + "/trips/*.html")
         if "<script>location.replace(" not in open(f, encoding="utf-8").read()}  # not the pages that only send people on, like /enquire
if found != NAMES:
    sys.exit(f"The page list here is out of date: {sorted(found ^ NAMES)}")
BAR_CSS = """<style>.review-bar{display:flex;flex-wrap:wrap;align-items:center;gap:4px 16px;padding:8px 16px;background:#3e5c4d;color:#fff;font:14px/1.4 Inter,system-ui,sans-serif}
.review-bar label{display:flex;align-items:center;gap:8px}.review-bar select{font:16px Inter,system-ui,sans-serif;min-height:40px;max-width:48vw;padding:0 8px;border:0;border-radius:4px;background:#fff;color:#1f2326}</style>"""


def bar(page, root):
    opt = lambda p, n: f'<option value="{p}"{" selected" if p == page else ""}>{html.escape(n)}</option>'
    return (f'<div class="review-bar" data-uncommentable><label for="review-page">Page <select id="review-page"><optgroup label="Main pages">'
            f'{"".join(opt(p, n) for p, n in MAIN)}</optgroup><optgroup label="Trips">{"".join(opt("trips/" + s, n) for s, n in TRIPS)}</optgroup></select></label>'
            f'<span>Review copy: forms don\'t send.</span><a id="review-go" href="{root}index.html" hidden></a></div>')


def link(m, root):
    quote_attr, h = m.group(1), m.group(2)
    if re.match(r"(#|[a-z]+:|//)", h, re.I):
        return m.group(0)
    path, query, frag = re.match(r"([^?#]*)(?:\?([^#]*))?(#.*)?$", h).groups()
    p = re.sub(r"^(\.\./|\./|/)+", "", path) or "index"
    if p not in NAMES:
        return m.group(0)
    return f'{quote_attr}"{root}{p}.html{frag or ""}"' + (f' data-review-query="{query}"' if query else "")


shutil.rmtree(OUT, ignore_errors=True)
used = {"assets/css/styles.css", "assets/img/contours.svg"}
for page, name in PAGES:
    root = "../" if "/" in page else ""
    s = open(f"{REPO}/{page}.html", encoding="utf-8").read()
    s = re.sub(r'<link rel="(?:icon|shortcut icon|apple-touch-icon|canonical|manifest)"[^>]*>\s*', "", s)
    s = re.sub(r'(href=)"([^"]*)"', lambda m: link(m, root), s)
    s = re.sub(r'(src|href)="/(assets/)', rf'\1="{root}\2', s)
    s = re.sub(r"(assets/(?:css|js)/[\w.-]+)\?v=\d+", r"\1", s)
    # Fewer files to publish: enlarged photos use the medium size, and the maps leave out the 16 extra-sharp zoom pieces.
    s = re.sub(r'(data-(?:full|photo)="(?:\.\./)*)(assets/[^"]+?)\.jpg"', lambda m: f'{m.group(1)}{m.group(2)}-sm.jpg"' if os.path.isfile(f"{REPO}/{m.group(2)}-sm.jpg") else m.group(0), s)
    s = s.replace("<html ", f'<html data-review-root="{root}" ', 1)
    s = re.sub(r"(</title>)", rf'\1\n<meta name="claude:search" content="Review copy of a travel company\'s website for leaving comments: the {html.escape(name)} page. A bar at the top switches between all the pages. The forms on it do not send anything.">\n' + BAR_CSS.replace("\\", "\\\\") + f'\n<script src="{root}review.js"></script>', s, count=1)
    s = re.sub(r"(<body[^>]*>)", lambda m: m.group(1) + "\n" + bar(page, root), s, count=1)
    assert s.count("review-bar\"") == 1 and "review.js" in s, page
    os.makedirs(os.path.dirname(f"{OUT}/{page}.html"), exist_ok=True)
    open(f"{OUT}/{page}.html", "w", encoding="utf-8").write(s)
    body = re.sub(r'<script type="application/ld\+json">.*?</script>|<meta property="og:[^>]*>|<meta name="twitter:[^>]*>', "", s, flags=re.S)
    used |= set(re.findall(r"(?<![\w/.-]/)(assets/[\w./-]+\.\w+)", body.replace(root + "assets", "assets")))
    for pre in re.findall(r'data-img="(?:\.\./)*(assets/[^"]+)"', s):  # map pictures: <prefix><version>.jpg and its zoom pieces
        used |= {f[len(REPO) + 1:] for f in glob.glob(f"{REPO}/{pre}*") if not re.search(r"-\d\d\.jpg$", f)}
used.discard("assets/js/main.js")
shots = json.load(open(REPO + "/assets/data/gallery.json", encoding="utf-8"))  # the photo viewer, with the medium-size photos
for x in shots:
    small = x["src"][:-4] + "-sm.jpg"
    x["src"] = small if os.path.isfile(f"{REPO}/{small}") else x["src"]
    used.add(x["src"])
os.makedirs(OUT + "/assets/data", exist_ok=True)
json.dump(shots, open(OUT + "/assets/data/gallery.json", "w", encoding="utf-8"), ensure_ascii=False)
missing = [u for u in used if not os.path.isfile(f"{REPO}/{u}")]
if missing:
    sys.exit(f"Missing files: {missing}")
for u in used:
    os.makedirs(os.path.dirname(f"{OUT}/{u}"), exist_ok=True)
    shutil.copyfile(f"{REPO}/{u}", f"{OUT}/{u}")
js = open(REPO + "/assets/js/main.js", encoding="utf-8").read()
PIECE = 't.src = el.getAttribute("data-img") + k + "-" + x + y + ".jpg";'
assert js.count("window.location.search") >= 4 and js.count(PIECE) == 1
os.makedirs(OUT + "/assets/js", exist_ok=True)
open(OUT + "/assets/js/main.js", "w", encoding="utf-8").write(js.replace(PIECE, "").replace("window.location.search", '(window.CE_QUERY || "")'))
shutil.copyfile(HERE + "/review.js", OUT + "/review.js")
# The shop's pictures (over 170 files) go into one small file, because an artifact takes a limited number of files.
if os.path.isfile(OUT + "/assets/shop/shop.js"):
    pics = {}
    for f in sorted(glob.glob(REPO + "/assets/shop/*.jpg") + glob.glob(REPO + "/assets/shop/*.webp")):
        im = Image.open(f)
        im.thumbnail((640, 640))
        b = io.BytesIO()
        im.save(b, "WEBP", quality=62)
        pics[os.path.basename(f)] = "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()
    open(OUT + "/assets/shop/pictures.js", "w").write("window.SHOP_PICS = " + json.dumps(pics) + """;
(function () {
  if (window.SHOP) window.SHOP.orders = "";  // the review copy never takes an order
  function fix(i) { var m = /assets\\/shop\\/([\\w-]+\\.(?:jpg|webp))$/.exec(i.getAttribute("src") || ""); if (m && SHOP_PICS[m[1]]) i.src = SHOP_PICS[m[1]]; }
  function all() { [].forEach.call(document.images, fix); }
  new MutationObserver(all).observe(document.documentElement, { childList: true, subtree: true, attributes: true, attributeFilter: ["src"] });
  all();
})();
""")
    m = OUT + "/merchandise.html"
    s = open(m, encoding="utf-8").read()
    s, n = re.subn(r'(<script[^>]*src="assets/shop/shop\.js)', r'<script src="assets/shop/pictures.js"></script>\n\1', s)
    assert n == 1
    open(m, "w", encoding="utf-8").write(s)
files = [os.path.join(d, f) for d, _, fs in os.walk(OUT) for f in fs]
print(len(PAGES), "pages,", len(files), "files,", round(sum(map(os.path.getsize, files)) / 1e6, 1), "MB")
