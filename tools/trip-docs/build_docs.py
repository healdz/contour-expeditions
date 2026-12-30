"""Write the "Trip Information" docs for the Google Drive trip folders, one HTML file per trip.

    python3 -I tools/trip-docs/build_docs.py INTERNAL.json OUT_DIR "December 29, 2026"

Trip details come from trips.py and from the built pages in trips/*.html, so run tools/site-builder/build.py first.
INTERNAL.json holds the private notes and to-dos. It stays in the project folder (trips/drive-docs/internal.json), never in
this public repo. Upload each file with the Drive connector (contentMimeType text/html, conversion left on, so it becomes a Google Doc) and move
the doc it replaces to that trip's "Older versions" folder.
"""
import json, os, re, sys
from html import escape
from bs4 import BeautifulSoup

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools", "site-builder"))
import trips  # noqa: E402
from trip_summaries import SUMMARIES  # noqa: E402

TABLE = '<table border="1" cellpadding="5" style="border-collapse:collapse;width:100%">'
TH = '<th style="background:#eef0f1;text-align:left">'
e = lambda s: escape(re.sub(r"<[^>]+>", "", str(s)))
ul = lambda xs: "<ul>" + "".join(f"<li>{x}</li>" for x in xs) + "</ul>"
CANCEL = ["90 or more days before the start: full refund", "89 to 46 days: everything back except the deposit", "45 to 15 days: 50% back", "14 days or fewer: no refund"]


def table(rows, head=None):
    h = "<tr>" + "".join(f"{TH}{e(x)}</th>" for x in head) + "</tr>" if head else ""
    return TABLE + h + "".join("<tr>" + "".join(f"<td>{e(c)}</td>" for c in r) + "</tr>" for r in rows) + "</table>"


def text(el):
    for n in el.select(".stat-note, small"):
        n.insert_before(" · " if "stat-note" in (n.get("class") or []) else " ")
    return re.sub(r"\s+", " ", el.get_text()).strip()


def option(page, t, v):
    """One trip option (or the whole trip when there are no options)."""
    box = page.select_one(f'.variant[data-variant="{v["key"]}"] dl.tl-stats' if v is not t else "dl.tl-stats")
    rows = [(text(d.dt), text(d.dd)) for d in box.select(":scope > div")]
    note = text(box.find_next_sibling("p"))
    scale = f'{v["difficulty"]} out of 5: '
    rows = [(a, scale + b if a == "Difficulty" else b) for a, b in rows]
    rows += [("Where you sleep (detail)", v["accommodation"]), ("Activities", v["activities"]),
             ("Price per person", v["price"] + (" (confirmed)" if v.get("price_confirmed") else " (placeholder, not confirmed)")), ("Deposit", v["deposit"])]
    out = f'<p>{e(SUMMARIES[t["slug"] + "/" + v["key"] if v is not t else t["slug"]])}</p>' + table(rows) + f"<p><i>{e(note)}</i></p>"
    out += f'<p><b>Fitness:</b> {e(v["fitness"])}</p><h3>Itinerary</h3><ol>'
    for title, meta, body in v["itinerary"]:
        out += f'<li><b>{e(title)}</b> {f"({e(meta)})" if meta else ""}<br>' + e(body).replace("\n\n", "<br><br>") + "</li>"
    out += "</ol><h3>Included</h3>" + ul(map(e, v["included"])) + "<h3>Not included</h3>" + ul(map(e, v["excluded"]))
    if v.get("departures"):
        out += "<h3>Departure dates on the website (provisional)</h3>" + table([(d, n or "Full") for d, n in v["departures"]], ["Start date", "Places left"])
    else:
        out += "<h3>Dates on the website</h3>" + ul(e(" | ".join(r)) for r in v["dates"])
    return out


def faqs(page, t):
    out = ""
    for d in page.select("details"):
        # Itinerary days and the acclimatization days are also drop-downs, but not questions
        if d.has_attr("data-day") or d.select_one("summary .day") or not d.select_one(".content"):
            continue
        out += f'<p><b>{e(text(d.select_one(".title")))}</b>'
        parts = d.select(".content .variant")
        if parts:
            got = [(next(v["label"] for v in t["variants"] if v["key"] == p["data-variant"]), text(p)) for p in parts]
            if len({a for _, a in got}) == 1:
                out += "<br>" + e(got[0][1])
            else:
                out += "".join(f"<br><b>{e(k)}:</b> {e(a)}" for k, a in got)
        else:
            out += "<br>" + e(text(d.select_one(".content")))
        out += "</p>"
    return out


def doc(t, x, when):
    page = BeautifulSoup(open(os.path.join(ROOT, "trips", t["slug"] + ".html")).read(), "html.parser")
    url = f'contour-expeditions.com/trips/{t["slug"]}'
    o = f"<h1>{e(x['title'])}</h1><p>Internal working document, collected on {e(when)} from the website, trip sheets and to-do list. It is a copy, so later website changes do not appear here.</p>"
    o += f"<p>Website page: <a href='https://{url}'>{url}</a></p><h2>Overview</h2><p>{e(t['overview'])}</p>"
    o += table([("Type", ("Self-guided" if t["type"] == "unguided" else "Guided")), ("Group size", t["group"]), ("Location", t["coords"])])
    o += "<h3>How the trip works</h3>" + ul(f"<b>{e(a)}:</b> {e(b)}" for a, b in t["why"])
    o += "<h2>Things to know (internal)</h2>" + ul(map(e, x["notes"]))
    if t.get("variants"):
        for v in t["variants"]:
            o += f'<h2>{e(v["name"])} ({e(v["label"])})</h2>' + option(page, t, v)
    else:
        o += "<h2>Details</h2>" + option(page, t, t)
    ad = t.get("addon")
    if ad:
        o += f'<h2>Optional add-on: {e(ad["name"])} ({ad["days"]} days, {e(ad["price"])} per person, placeholder)</h2><p>{e(ad["text"])}</p><ol>'
        o += "".join(f"<li><b>{e(a)}</b> ({e(b)})<br>{e(c)}</li>" for a, b, c in ad["plan"]) + "</ol>" + ul(map(e, ad["included"]))
    g = t.get("getting_there")
    if g:
        o += f'<h2>Getting there</h2><p>{e(g["fly"])}</p><p>More travel notes (ours, not shown on the website):</p>' + ul(e(f"{a} | {b}") for a, b in g["airports"] + g["travel"])
    o += "<h2>Questions and answers on the website</h2>" + faqs(page, t)
    o += "<h2>Cancellation policy for guests</h2>" + ul(CANCEL)
    o += "<h2>Open to-dos for this trip</h2><p>From the launch to-do list, which stays the master copy.</p>" + table(x["todos"], ["ID", "Task", "Status", "Owner"])
    o += "<h2>Photo sources</h2>" + ul(map(e, x["photos"] + [" | ".join(c for c in r if c) for r in t.get("credits", [])]))
    if t.get("credits"):
        o += "<p>The credits for the Wikimedia Commons photos are required wherever those photos are used.</p>"
    return f"<html><head><meta charset='utf-8'></head><body style='font-family:Arial'>{o}</body></html>"


if __name__ == "__main__":
    internal, out, when = json.load(open(sys.argv[1])), sys.argv[2], sys.argv[3]
    for t in trips.TRIPS:
        x = internal[t["slug"]]
        open(os.path.join(out, x["title"].replace(":", " -") + ".html"), "w").write(doc(t, x, when))
        print(x["title"])
