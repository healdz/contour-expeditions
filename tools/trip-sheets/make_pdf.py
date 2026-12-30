import sys, os, re, html, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib
_c = importlib.import_module(os.environ.get("CE_CONTENT", "content"))  # the trip's content module
globals().update({k: v for k, v in vars(_c).items() if not k.startswith("__")})
STOPS = globals().get("STOPS", [])
LIFT_NOTE = globals().get("LIFT_NOTE", "")  # map caption for trips that start with a lift
# Wording and layout a trip can change in its content module (the defaults suit the hut-to-hut treks).
CONFIRM_NOTE = globals().get("CONFIRM_NOTE", "Your GPX route file and hut booking confirmations are sent separately.")
MAP_LEGEND = globals().get("MAP_LEGEND", "Red line: the route on marked trails. Red dots: overnight huts. White dots: passes and waypoints. Black dots: start and finish. Red circles: notable stops.")
PACK_LEAD = globals().get("PACK_LEAD", "Aim for a pack weight of 7–9 kg without water. Everything below fits in a 30–40 litre backpack.")
TRIP_NOUN = globals().get("TRIP_NOUN", "trek")
DAYS_NOTE = globals().get("DAYS_NOTE", "")  # e.g. which days are transfers and have no page of their own
COVER_H = globals().get("COVER_H")  # cover photo height in inches, for long contents lists
COVER_Y = globals().get("COVER_Y", 0.5)  # which part of the cover photo shows: 0 top, 1 bottom
MAP_PORTRAIT = globals().get("MAP_PORTRAIT", False)  # tall routes: full route map on an upright page
APP_NOTE = globals().get("APP_NOTE")  # (heading, text, QR caption): the app box beside the full route map
MAP_USE = "Use the live map in the app, or the GPX file, for navigation." if APP_NOTE else "Use the GPX file on your phone for navigation."
APP_QR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "app-qr.png")
LOGO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logo.svg")
def day_sections(d):
    """The day's notes, with its notable stops (if any) as an extra section after the route."""
    st = [f"{x['name']} ({'approx. %.1f km' % x['km'] if x['km'] else 'at the start'}): {x['text']}" for x in STOPS if x["day"] == d["n"]]
    secs = list(d["sections"])
    return secs[:1] + ([("Notable stops", st)] if st else []) + secs[1:]
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
e = html.escape
def lbl(t): return f'<div class="label">[ {e(t)} ]</div>'
def ph(t): return e(t).replace(e(PLACEHOLDER), '<span class="ph">PLACEHOLDER</span>')
def kv_table(rows): return '<table class="kv">' + "".join(f"<tr><th>{e(k)}</th><td>{ph(v)}</td></tr>" for k, v in rows) + "</table>"

MARK = lambda key: f'<span class="mark">@@{key}@@</span>'   # invisible marker used to find each section's page

def build_parts(pages):
    pg = lambda key: str(pages.get("day-1" if key == "days" else key, "")) if pages else ""
    toc_rows = "".join(f'<li><a href="#{k}"><span class="n">{i}</span>{e(t)}<span class="dots"></span><span class="pg">{pg(k)}</span></a></li>'
                       for i, (k, t) in enumerate(SECTIONS, 1))
    toc_days = "".join(f'<li class="sub"><a href="#day-{d["n"]}"><span class="n"></span>Day {d["n"]}: {e(d["title"])}<span class="dots"></span><span class="pg">{pg("day-" + str(d["n"]))}</span></a></li>' for d in DAYS)
    parts = []
    # The logo takes 0.75in of the cover, so the photo gives that much back.
    parts.append(f"""<section class="page cover">
<img class="logo" src="file://{LOGO}" alt="Contour Expeditions">
{lbl("Self-Guided Trip Sheet")}
<h1 class="title">{e(TITLE)}</h1>
<p class="sub">{e(SUBTITLE)}</p>
<img class="hero" style="height:{(COVER_H or 3.9) - 0.75:.2f}in;object-position:50% {COVER_Y:.0%}" src="file://{COVER}">
<h2>Contents <span class="hint">Click a line to go to that section</span></h2>
<ol class="toc">{toc_rows}{toc_days}</ol>
<p class="note">{e(CONFIRM_NOTE)} General support: {e(SUPPORT_PHONE)} · 24/7 emergency line: {e(EMERGENCY_PHONE)}.</p>
</section>""")
    # The day in the first column links to that day's page.
    day_ids = {str(d["n"]) for d in DAYS}
    def cell(j, v):
        t = e(v).replace(chr(10), "<br>")
        n = re.fullmatch(r"(?:Day )?(\d+)", v.strip()) if j == 0 else None
        return f'<td><a class="jump" href="#day-{n[1]}">{t}</a></td>' if n and n[1] in day_ids else f"<td>{t}</td>"
    rows = "".join("<tr" + (' class="total"' if i == len(OVERVIEW_ROWS) - 1 else "") + ">" + "".join(cell(j, v) for j, v in enumerate(r)) + "</tr>" for i, r in enumerate(OVERVIEW_ROWS))
    summ = "".join(f'<li><strong>Day {d["n"]}: {e(d["title"])}.</strong> {e(d["sections"][0][1][0].split(". ")[0].rstrip("."))}.</li>' for d in DAYS)
    parts.append(f"""<section class="page" id="summary">{MARK("summary")}
{lbl("Section " + str(num("summary")))}<h1>{e(heading("summary"))}</h1>
<h2 style="margin-top:4px">At a Glance</h2>{kv_table(GLANCE)}
<h2 style="break-before:page;margin-top:0">High-Level Itinerary</h2>
<p class="lead">{e(LEAD)}</p>
<table class="grid{" tight" if len(OVERVIEW_ROWS) > 7 else ""}"><thead><tr><th>Day</th><th>Route</th><th>Distance</th><th>Ascent / descent</th><th>Walking time</th><th>Overnight</th></tr></thead><tbody>{rows}</tbody></table>
<h2>Route Summary</h2><ul>{summ}</ul>
<p class="disclaimer">{e(DISCLAIMER)}</p>
</section>""")
    app_box = (f'<div class="app"><img src="file://{APP_QR}" alt="QR code for the app"><div><h3>{e(APP_NOTE[0])}</h3><p>{e(APP_NOTE[1])}</p>'
               f'<p class="caption">{ph(APP_NOTE[2])}</p></div></div>') if APP_NOTE else ""
    parts.append(f"""<section class="page {"map-tall" if MAP_PORTRAIT else "map"}" id="map">{MARK("map")}
{lbl("Section " + str(num("map")))}<h1 style="font-size:18pt;margin-bottom:6px">{e(heading("map"))}</h1>
<div class="{"withapp" if APP_NOTE else ""}"><img class="mapimg" src="file://{DOC}/map.jpg">{app_box}</div>
<p class="caption">{e(MAP_LEGEND)} {e(LIFT_NOTE)}{e(MAP_CREDIT)} {e(MAP_USE)}</p>
</section>""")
    bl = lambda rows: "<ul>" + "".join(f"<li><strong>{e(k)}.</strong> {e(v)}</li>" for k, v in rows) + "</ul>"
    parts.append(f'<section class="page" id="before-after">{MARK("before-after")}{lbl("Section " + str(num("before-after")))}<h1>{e(heading("before-after"))}</h1><h2>{e(BEFORE_TITLE)}</h2>{bl(BEFORE)}<h2>{e(AFTER_TITLE)}</h2>{bl(AFTER)}</section>')
    parts.append(f'<section class="page" id="getting">{MARK("getting")}' + lbl("Section " + str(num("getting"))) + f"<h1>{e(heading('getting'))}</h1>" +
                 "".join(f"<h3>{e(h)}</h3>" + "".join(f"<p>{e(t)}</p>" for t in ps) for h, ps in GETTING) + "</section>")
    pack = "".join(f'<div class="pgroup"><h3>{e(h)}</h3><ul class="check">' + "".join(f"<li>{e(i)}</li>" for i in items) + "</ul></div>" for h, items in PACKING)
    parts.append(f'<section class="page" id="packing">{MARK("packing")}{lbl("Section " + str(num("packing")))}<h1>{e(heading("packing"))}</h1><p class="lead">{e(PACK_LEAD)}</p><div class="pack">{pack}</div></section>')
    saf = "".join(f"<h3>{e(k)}</h3><p>{ph(v)}</p>" for k, v in SAFETY)
    parts.append(f'<section class="page" id="safety">{MARK("safety")}{lbl("Section " + str(num("safety")))}<h1>{e(heading("safety"))}</h1>{saf}<h2>Contact Contour Expeditions</h2>{kv_table(CONTACT)}<p class="disclaimer">{e(DISCLAIMER)}</p></section>')
    for i, d in enumerate(DAYS):
        stats = "".join(f"<div><span>{e(k)}</span><strong>{e(v)}</strong></div>" for k, v in d["stats"])
        secs = "".join(f"<h3>{e(h)}</h3>" + "".join(f"<p>{e(t)}</p>" for t in ps) for h, ps in day_sections(d))
        top = '<span id="days"></span>' if i == 0 else ""
        note = f'<p class="lead">{e(DAYS_NOTE)}</p>' if i == 0 and DAYS_NOTE else ""
        sec_label = (heading("days") + "  ·  ") if i == 0 else ""
        parts.append(f"""<section class="page" id="day-{d["n"]}">{top}{MARK("day-" + str(d["n"]))}
{lbl(sec_label + "Day " + str(d["n"]))}<h1>{e(d["title"])}</h1>
{note}<div class="stats">{stats}</div>
<img class="daymap" src="file://{DOC}/daymap-{d["n"]}.jpg"><p class="caption">Today's route is the red dashed line, with arrows showing the direction of travel; the rest of the {e(TRIP_NOUN)} is dashed grey. Red circles: notable stops. {e(LIFT_NOTE)}{e(MAP_CREDIT)}</p>
<img class="profile" src="file://{DOC}/profile-{d["n"]}.png"><p class="caption">{e(PROFILE_NOTE)}</p>
{secs}</section>""")
    return parts

css = """
@page { size: letter; margin: 0.65in 0.75in 0.7in;
  @top-left { content: "__HEADER__"; font: 500 7.5pt Oswald, sans-serif; letter-spacing: .12em; color: #7b858e; }
  @bottom-right { content: "contour-expeditions.com  ·  Page " counter(page); font: 7.5pt Inter, sans-serif; color: #7b858e; } }
@page mappage { size: letter landscape; margin: 0.45in 0.5in; }
body { font: 10pt/1.5 Inter, sans-serif; color: #1f2326; margin: 0; }
.page { break-after: page; }
.page:last-child { break-after: auto; }
.map { page: mappage; }
h1, h2, h3, .title { font-family: Oswald, sans-serif; font-weight: 500; text-transform: uppercase; letter-spacing: .03em; margin: 0; }
h1 { font-size: 22pt; margin-bottom: 10px; } h2 { font-size: 14pt; margin: 18px 0 8px; } h3 { font-size: 10.5pt; color: #c8553d; margin: 14px 0 4px; letter-spacing: .08em; }
.title { font-size: 32pt; line-height: 1.05; }
.label { font: 500 8.5pt Oswald, sans-serif; letter-spacing: .2em; text-transform: uppercase; color: #c8553d; margin-bottom: 4px; }
.sub { font: italic 500 12pt Oswald, sans-serif; color: #4a535b; margin: 4px 0 12px; }
.logo { display: block; height: 0.55in; margin-bottom: 0.2in; }
.hero { width: 100%; object-fit: cover; border-radius: 4px; }
p { margin: 0 0 7px; } .lead { color: #4a535b; font-size: 10.5pt; }
table { border-collapse: collapse; width: 100%; }
.kv th { width: 1.9in; text-align: left; vertical-align: top; background: #f3f5f6; font: 500 8pt Oswald, sans-serif; letter-spacing: .12em; text-transform: uppercase; color: #4a535b; }
.kv th, .kv td { border: 1px solid #d4d8dc; padding: 5px 9px; }
.grid th { background: #1f2326; color: #fff; font: 500 8pt Oswald, sans-serif; letter-spacing: .12em; text-transform: uppercase; text-align: left; padding: 7px 8px; }
.grid td { border-bottom: 1px solid #d4d8dc; padding: 8px; vertical-align: top; font-size: 9.5pt; }
.grid.tight td { padding: 5px 8px; } .grid.tight td:nth-child(3), .grid.tight td:nth-child(4), .grid.tight td:nth-child(5) { white-space: nowrap; }
.grid tr.total td { background: #f3f5f6; font-weight: 600; }
ul { padding-left: 18px; margin: 0 0 8px; } li { margin-bottom: 5px; }
.note, .caption, .disclaimer { color: #7b858e; font-size: 8.5pt; } .note { margin-top: 10px; } .disclaimer { font-style: italic; margin-top: 16px; }
.mapimg { display: block; margin: 0 auto 4px; max-width: 100%; max-height: 6.35in; border: 1.5px solid #1f2326; border-radius: 3px; }
.map-tall .mapimg { max-height: 8.3in; }
.app { display: flex; gap: 14px; align-items: center; border: 1px solid #d4d8dc; background: #f3f5f6; border-radius: 3px; padding: 9px 12px; margin: 8px 0; }
.app img { width: 1.15in; height: 1.15in; flex: none; } .app h3 { margin-top: 0; } .app p { margin-bottom: 4px; }
.map-tall .withapp .mapimg { max-height: 6.7in; }
.map .withapp { display: flex; gap: 14px; align-items: center; margin-bottom: 6px; } .map .withapp .mapimg { max-height: 6.05in; margin: 0; }
.map .app { flex: 1; flex-direction: column; align-items: flex-start; } .map .app img { width: 1.5in; height: 1.5in; }
.stats { display: flex; border: 1px solid #d4d8dc; margin: 4px 0 10px; }
.stats div { flex: 1; padding: 6px 9px; border-right: 1px solid #d4d8dc; } .stats div:last-child { border-right: 0; }
.stats span { display: block; font: 500 7.5pt Oswald, sans-serif; letter-spacing: .14em; text-transform: uppercase; color: #4a535b; }
.stats strong { font-size: 10pt; }
.profile { width: 100%; }
.daymap { width: 100%; box-sizing: border-box; border: 1.5px solid #1f2326; border-radius: 3px; display: block; }
h2, h3 { break-after: avoid; }
.pack { columns: 2; column-gap: 28px; } .pgroup { break-inside: avoid; }
.check { list-style: none; padding: 0; } .check li { padding-left: 20px; position: relative; margin-bottom: 3px; font-size: 9.5pt; }
.check li::before { content: ""; position: absolute; left: 0; top: 3px; width: 10px; height: 10px; border: 1.5px solid #c8553d; border-radius: 2px; }
.mark { position: absolute; font-size: 1px; color: #fff; letter-spacing: 0; }
.toc { list-style: none; padding: 0; margin: 4px 0 8px; }
.hint { font: 8.5pt Inter, sans-serif; text-transform: none; letter-spacing: 0; color: #7b858e; margin-left: 8px; }
.jump { color: #c8553d; font-weight: 600; }
.toc li { margin: 0; border-bottom: 1px dashed #d4d8dc; }
.toc a { display: flex; align-items: baseline; gap: 10px; color: #1f2326; text-decoration: none; padding: 5px 0; font: 500 10.5pt Oswald, sans-serif; text-transform: uppercase; letter-spacing: .06em; }
.toc .n { width: 18px; color: #c8553d; }
.toc .dots { flex: 1; }
.toc .pg { color: #4a535b; }
.toc li.sub a { font: 9.5pt Inter, sans-serif; text-transform: none; letter-spacing: 0; padding: 3px 0 3px 28px; color: #4a535b; }
.toc li.sub { border-bottom: 0; }
.ph { background: #fbeae6; color: #a8432e; font: 500 8pt Oswald, sans-serif; letter-spacing: .1em; padding: 1px 5px; }
"""
def render(pages, pdf_path):
    doc = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>{e(TITLE)} Trip Sheet</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:ital,wght@0,400;0,600;1,400&family=Oswald:wght@500&display=swap">
<style>{css.replace("__HEADER__", HEADER)}</style></head><body>{"".join(build_parts(pages))}</body></html>"""
    html_path = os.path.join(DOC, "tripsheet.html")
    open(html_path, "w").write(doc)
    subprocess.run([CHROME, "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer", "--virtual-time-budget=15000",
                    "--allow-file-access-from-files", f"--print-to-pdf={pdf_path}", "file://" + html_path],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def find_pages(pdf_path):
    import pypdfium2
    pdf, found = pypdfium2.PdfDocument(pdf_path), {}
    for i in range(len(pdf)):
        for m in re.findall(r"@@([a-z0-9-]+)@@", pdf[i].get_textpage().get_text_range().replace(" ", "")):
            found.setdefault(m, i + 1)
    return found

def direct_links(pdf_path):
    """Point every internal link straight at its page. Chrome writes them as named destinations, which some PDF viewers ignore."""
    from pypdf import PdfReader, PdfWriter
    from pypdf.generic import ArrayObject, FloatObject, NameObject, NullObject
    writer = PdfWriter(clone_from=PdfReader(pdf_path))
    dests, linked = writer.named_destinations, 0
    for page in writer.pages:
        for ref in page.get("/Annots") or []:
            a = ref.get_object()
            d = dests.get(str(a.get("/Dest")))
            if d is None:
                continue
            target = writer.pages[writer.get_destination_page_number(d)]
            a[NameObject("/Dest")] = ArrayObject([target.indirect_reference, NameObject("/XYZ"), NullObject(), FloatObject(target.mediabox.top), NullObject()])
            linked += 1
    writer.write(pdf_path)
    return linked

# Usage: python3 make_pdf.py OUT.pdf   (CHROME env var = path to Chrome/Chromium)
out = sys.argv[1]
render({}, out)            # pass 1: find which page each section starts on
pages = find_pages(out)
render(pages, out)         # pass 2: contents list with page numbers
assert find_pages(out) == pages, "page numbers moved between passes"
links = direct_links(out)
assert links >= len(SECTIONS) + len(DAYS), "some contents lines are not linked"
print("pdf ok", pages, links, "links")
