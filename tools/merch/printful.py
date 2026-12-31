"""Photos of our designs on Printful's real products, made by Printful's own mockup tool.
The key is a network secret on the cloud environment (sent by itself to api.printful.com); nothing is ordered.
Used by shots.py. REF: a pushed commit or branch that holds prints/ (Printful downloads the print files from GitHub)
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
def run(ref, out, jobs):
    """jobs: {name: (product, variant, {placement: (technique, print file)}, [style ids])}"""
    os.makedirs(out + "/raw", exist_ok=True); open_, ids = {}, {}
    todo, thread = [], [{"name": "thread_colors", "value": ["#FFFFFF", "#000000", "#CC3333"]}]
    for n, (p, v, pl, st) in jobs.items():
        st = [s for s in st if not os.path.exists(f"{out}/raw/{n}.{s}.jpg")]
        if st: todo.append((n, {"source": "catalog", "mockup_style_ids": st, "catalog_product_id": p, "catalog_variant_ids": [v],
            "placements": [{"placement": k, "technique": t, "layers": [dict(type="file", url=RAW % (ref, f), **({"layer_options": thread} if t == "embroidery" else {}))]} for k, (t, f) in pl.items()]}))
    def collect():   # save what's ready, so a run that is stopped can carry on later
        for x in call("mockup-tasks?limit=100&id=" + ",".join(map(str, list(open_)[:20])))["data"]:
            if x["status"] == "pending": continue
            n = open_.pop(x["id"])
            if x["status"] != "completed": print("FAILED", n, x["failure_reasons"]); continue
            for c in x["catalog_variant_mockups"]:
                for m in c["mockups"]: urllib.request.urlretrieve(m["mockup_url"], f"{out}/raw/{n}.{m.get('style_id') or m.get('mockup_style_id')}.jpg")
            print("done", n, flush=True)
    for i in range(0, len(todo), 10):   # one request a minute for a new store, so ten items in each
        d = call("mockup-tasks", {"format": "jpg", "products": [p for _, p in todo[i:i + 10]]})["data"]
        if len(d) != len(todo[i:i + 10]): raise SystemExit(f"{len(d)} answers for {len(todo[i:i + 10])} items")
        for x, (n, _) in zip(d, todo[i:i + 10]): open_[x["id"]] = n
        print("asked for", ", ".join(n for n, _ in todo[i:i + 10]), flush=True)
        time.sleep(45); collect()
    while open_: time.sleep(8); collect()
