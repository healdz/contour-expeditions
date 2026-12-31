"""Builds the private preview of the shop: the real merchandise page, made by the real site generator with the shop switched on.

    python3 tools/merch/shop-preview/build_preview.py OUT_DIR

The product pictures are packed into one file per trip (packs.js loads them), slightly smaller than on the website,
because an artifact takes at most 256 files in one go."""
import base64, io, json, os, re, shutil, subprocess, sys, tempfile
from PIL import Image
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")); OUT = os.path.abspath(sys.argv[1])
shutil.rmtree(OUT, ignore_errors=True); tmp = tempfile.mkdtemp(); site = tmp + "/site"
shutil.copytree(REPO, site, ignore=shutil.ignore_patterns(".git", "app", "node_modules", "build", "app-video"))
subprocess.run([sys.executable, "-I", REPO + "/tools/site-builder/build.py", site], check=True, env={**os.environ, "CONTOUR_SHOP": "1"})
s = open(site + "/merchandise.html", encoding="utf-8").read()
s = re.sub(r'\s*<link rel="(?:icon|apple-touch-icon|canonical)"[^>]*>|\s*<meta property="og:[^>]*>|\s*<meta name="twitter:card"[^>]*>', "", s)
s = re.sub(r'(<a\b[^>]*?)href="(?!#|https?:|mailto:|tel:)(?:\./|/)?([^"]*)"', r'\1href="https://contour-expeditions.com/\2" target="_blank" rel="noopener"', s)
s = re.sub(r"\?v=\d+", "", s)
s = s.replace("</title>", '</title>\n<meta name="claude:search" content="Preview of the online shop of a travel company: hoodies, T-shirts, hats, bottles, stickers and gift cards, in a trip map section and a logo section. It has product pages and a cart, but nothing can be ordered.">', 1)
s = re.sub(r"(<body[^>]*>)", r'\1<p style="margin:0;padding:.6rem 1rem;background:#3e5c4d;color:#fff;text-align:center;font-size:.92rem">Preview for comments</p>', s, count=1)
shutil.copytree(site + "/assets/shop", OUT + "/assets/shop"); open(OUT + "/index.html", "w", encoding="utf-8").write(s)
j = OUT + "/assets/shop/shop.js"; t = open(j).read(); assert 'href="trips/' in t
open(j, "w").write(t.replace('href="trips/', 'target="_blank" rel="noopener" href="https://contour-expeditions.com/trips/'))
for u in set(re.findall(r"(assets/[\w./-]+\.\w+)", s)) | {"assets/img/contours.svg"}:
    if not os.path.exists(f"{OUT}/{u}"): os.makedirs(os.path.dirname(f"{OUT}/{u}"), exist_ok=True); shutil.copy(f"{site}/{u}", f"{OUT}/{u}")
SHOP = OUT + "/assets/shop/"; trips = sorted(f[5:-5] for f in os.listdir(SHOP) if f.startswith("pick-")); packs = {}
for f in sorted(os.listdir(SHOP)):
    if not f.endswith((".jpg", ".webp")): continue
    im = Image.open(SHOP + f); im.thumbnail((1000, 1000)); b = io.BytesIO(); im.save(b, "WEBP", quality=80); os.remove(SHOP + f)
    packs.setdefault(next((t for t in trips if re.search("-" + t + r"(-(black|grey|light-grey|dark-green|navy))?$", f.rsplit(".", 1)[0])), "other"), {})[f] = base64.b64encode(b.getvalue()).decode()
for k, v in packs.items(): open(f"{SHOP}pack-{k}.js", "w").write("shopPack(" + json.dumps(k) + "," + json.dumps(v) + ");")
open(SHOP + "packs.js", "w").write(open(os.path.dirname(os.path.abspath(__file__)) + "/packs.js").read().replace("__TRIPS__", json.dumps(trips)))
s = open(OUT + "/index.html", encoding="utf-8").read(); open(OUT + "/index.html", "w", encoding="utf-8").write(s.replace("</title>", '</title>\n<script src="assets/shop/packs.js"></script>', 1))
shutil.rmtree(tmp); n = [os.path.join(d, f) for d, _, fs in os.walk(OUT) for f in fs]; print(len(n), "files", round(sum(map(os.path.getsize, n)) / 1e6, 1), "MB")
