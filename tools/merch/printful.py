"""Photos of our designs on Printful's real products, made by Printful's own mockup tool.
The key is a network secret on the cloud environment (sent by itself to api.printful.com); nothing is ordered.
  python3 printful.py REF OUT [name ...]    REF: a pushed commit or branch that holds prints/ (Printful downloads the print files from GitHub)
Writes OUT/raw/<name>.<style>.jpg; shots.py turns them into the shop's pictures."""
import json, os, sys, time, urllib.request, urllib.error
API = "https://api.printful.com/v2/"; RAW = "https://raw.githubusercontent.com/healdz/contour-expeditions/%s/tools/merch/prints/%s.png"
def call(path, body=None):
    while True:
        r = urllib.request.Request(API + path, json.dumps(body).encode() if body else None, {"Content-Type": "application/json", "User-Agent": "merch-mockups"})
        try: return json.load(urllib.request.urlopen(r, timeout=60))
        except urllib.error.HTTPError as e:
            t = e.read().decode()
            if e.code != 429: raise SystemExit(f"{e.code} {t[:800]}")
            w = int(e.headers.get("Retry-After") or 60); print("  waiting", w, "s", flush=True); time.sleep(w + 1)
def run(ref, out, jobs, wait=True):
    """jobs: {name: (product, variant, {placement: (technique, print file)}, [style ids])}"""
    os.makedirs(out + "/raw", exist_ok=True); open_, ids = {}, {}
    for n, (p, v, pl, st) in jobs.items():
        st = [s for s in st if not os.path.exists(f"{out}/raw/{n}.{s}.jpg")]
        if not st: continue
        thread = [{"name": "thread_colors", "value": ["#FFFFFF", "#000000", "#CC3333"]}]
        d = call("mockup-tasks", {"format": "jpg", "mockup_width_px": 1400, "products": [{"source": "catalog", "mockup_style_ids": st, "catalog_product_id": p, "catalog_variant_ids": [v],
            "placements": [{"placement": k, "technique": t, "layers": [dict(type="file", url=RAW % (ref, f), **({"layer_options": thread} if t == "embroidery" else {}))]} for k, (t, f) in pl.items()]}]})
        for x in d["data"]: open_[x["id"]] = n
        print("asked for", n, len(st), flush=True)
    while open_:
        time.sleep(8)
        for x in call("mockup-tasks?limit=100&id=" + ",".join(map(str, list(open_)[:20])))["data"]:
            if x["status"] == "pending": continue
            n = open_.pop(x["id"])
            if x["status"] != "completed": print("FAILED", n, x["failure_reasons"]); continue
            for c in x["catalog_variant_mockups"]:
                for m in c["mockups"]: urllib.request.urlretrieve(m["mockup_url"], f"{out}/raw/{n}.{m.get('style_id') or m.get('mockup_style_id')}.jpg")
            print("done", n, flush=True)
