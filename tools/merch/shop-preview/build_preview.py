"""Builds the private preview of the shop: the real header and footer from merchandise.html, with both layouts inside.

    python3 tools/merch/shop-preview/build_preview.py PHOTOS_DIR OUT_DIR     (photos from tools/merch/photos.py; run art_png.py first)"""
import glob, os, re, shutil, sys
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..")); PH, OUT = map(os.path.abspath, sys.argv[1:3])
shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT + "/img"); os.makedirs(OUT + "/photos")
for f in glob.glob(PH + "/*.jpg"): shutil.copy(f, OUT + "/img/")
for f in glob.glob(REPO + "/tools/merch/build/art/swatch-*.png"): Image.open(f).resize((180, 204), Image.LANCZOS).save(f"{OUT}/img/{os.path.basename(f)[:-4]}.webp", quality=88)
for f in glob.glob(REPO + "/tools/merch/build/art/hex-*.png"): Image.open(f).resize((900, 1020), Image.LANCZOS).save(f"{OUT}/img/map-{os.path.basename(f)[4:-4]}.webp", quality=84)
sys.path.insert(0, REPO + "/tools/site-builder"); from trips import TRIPS
for t in TRIPS:
    im = Image.open(REPO + "/" + t["image"] if t["image"].startswith("assets") else f"{REPO}/assets/img/photos/{os.path.basename(t['image'])}").convert("RGB"); im.thumbnail((1300, 1300)); im.save(f"{OUT}/photos/{t['slug']}.jpg", quality=78)
s = open(REPO + "/merchandise.html", encoding="utf-8").read()
s = re.sub(r'\s*<link rel="(?:icon|apple-touch-icon|canonical)"[^>]*>|\s*<meta property="og:[^>]*>|\s*<meta name="(?:twitter:card|robots)"[^>]*>', "", s)
s = re.sub(r'(<a\b[^>]*?)href="(?!#|https?:|mailto:|tel:)(?:\./)?([^"]*)"', r'\1href="https://contour-expeditions.com/\2" target="_blank" rel="noopener"', s)
s = re.sub(r"\?v=\d+", "", s).replace("<title>", '<meta name="robots" content="noindex"><title>', 1)
s = s.replace("</title>", '</title>\n<meta name="claude:search" content="Preview of an online shop for a travel company: hoodies, T-shirts, hats, bottles, stickers and gift cards printed with contour maps of its trips. A bar at the top switches between two layouts. It has product pages and a cart, but nothing can be ordered.">', 1)
s = s.replace("</head>", '<link rel="stylesheet" href="shop.css"></head>')
s = re.sub(r"(<body[^>]*>)", r'''\1
<div class="sh-bar" role="group" aria-label="Preview: choose a layout"><span>Preview, not on the website yet</span><button type="button" data-layout="trip" aria-pressed="true">Layout 1<i>: pick a trip first</i></button><button type="button" data-layout="item" aria-pressed="false">Layout 2<i>: pick an item first</i></button></div>''', s, count=1)
a, b = s.index('<section class="page-intro"'), s.index('<section class="section cta-band"')
s = s[:a] + '<div id="shop"></div>\n    ' + s[b:]
s = s.replace("</main>", '''</main>
<button id="sh-open" class="btn" type="button">Cart (<span id="sh-count">0</span>)</button>
<dialog id="sh-basket" aria-labelledby="sh-bh"><div class="sh-panel"><header><h2 id="sh-bh">Your Cart</h2><button id="sh-close" type="button" aria-label="Close">×</button></header><ul id="sh-lines"></ul>
<div class="sh-tot"><span>Total before shipping</span><span id="sh-total">$0</span></div><button id="sh-pay" class="btn" type="button">Go to Payment</button><p id="sh-note" role="status" hidden>This is a preview, so nothing is ordered. In the real shop, this opens the Stripe payment page.</p></div></dialog>''', 1)
s = s.replace("</body>", '<script src="data.js"></script><script src="shop.js"></script></body>')
open(OUT + "/index.html", "w", encoding="utf-8").write(s)
for f in ("shop.css", "shop.js", "data.js"): shutil.copy(f"{HERE}/src/{f}", OUT)
used = set(re.findall(r'(assets/[\w./-]+\.\w+)', s)) | {"assets/img/contours.svg"}
for u in used:
    os.makedirs(os.path.dirname(f"{OUT}/{u}"), exist_ok=True); shutil.copy(f"{REPO}/{u}", f"{OUT}/{u}")
n = [os.path.join(d, f) for d, _, fs in os.walk(OUT) for f in fs]; print(len(n), "files", round(sum(map(os.path.getsize, n)) / 1e6, 1), "MB", sorted(used))
