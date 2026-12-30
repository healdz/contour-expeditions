import io, sys, os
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
LOGO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logo.png")
def day_sections(d):
    """The day's notes, with its notable stops (if any) as an extra section after the route."""
    st = [f"{x['name']} ({'approx. %.1f km' % x['km'] if x['km'] else 'at the start'}): {x['text']}" for x in STOPS if x["day"] == d["n"]]
    secs = list(d["sections"])
    return secs[:1] + ([("Notable stops", st)] if st else []) + secs[1:]
from PIL import Image, ImageOps
from docx import Document
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

INK, SLATE, MUTED, ACCENT, WASH = RGBColor(0x1F, 0x23, 0x26), RGBColor(0x4A, 0x53, 0x5B), RGBColor(0x7B, 0x85, 0x8E), RGBColor(0xC8, 0x55, 0x3D), "F3F5F6"
HEAD, BODY = "Oswald", "Inter"

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Inches(8.5), Inches(11)
for side in ("left_margin", "right_margin"): setattr(sec, side, Inches(0.75))
sec.top_margin, sec.bottom_margin = Inches(0.7), Inches(0.7)

st = doc.styles["Normal"]; st.font.name = BODY; st.font.size = Pt(10.5); st.font.color.rgb = INK
st.element.rPr.rFonts.set(qn("w:eastAsia"), BODY)
st.paragraph_format.space_after = Pt(6); st.paragraph_format.line_spacing = 1.2
for name, size, color in (("Heading 1", 22, INK), ("Heading 2", 14, INK), ("Heading 3", 11, ACCENT)):
    h = doc.styles[name]; h.font.name = HEAD; h.font.size = Pt(size); h.font.bold = False; h.font.color.rgb = color
    h.font.all_caps = True; h.element.rPr.rFonts.set(qn("w:asciiTheme"), "") if False else None
    rf = h.element.rPr.find(qn("w:rFonts"))
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"): rf.set(qn(a), HEAD)
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"):
        if rf.get(qn(a)) is not None: del rf.attrib[qn(a)]
    h.paragraph_format.space_before = Pt(14 if name != "Heading 3" else 10); h.paragraph_format.space_after = Pt(4)
    h.paragraph_format.keep_with_next = True

def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr(); shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), hexcolor); tcPr.append(shd)

def borders(table, color="D4D8DC"):
    tblPr = table._tbl.tblPr; b = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{edge}"); e.set(qn("w:val"), "single"); e.set(qn("w:sz"), "4"); e.set(qn("w:color"), color); b.append(e)
    tblPr.append(b)

def cell_text(cell, text, bold=False, color=None, size=None, font=None, caps=False):
    cell.text = ""; p = cell.paragraphs[0]; p.paragraph_format.space_after = Pt(0)
    for i, line in enumerate(str(text).split("\n")):
        if i: p.add_run().add_break()
        r = p.add_run(line); r.bold = bold; r.font.all_caps = caps
        if color: r.font.color.rgb = color
        if size: r.font.size = Pt(size)
        if font: r.font.name = font

def para(text, color=None, size=None, italic=False, bold=False, align=None, after=None):
    p = doc.add_paragraph(); r = p.add_run(text); r.italic = italic; r.bold = bold
    if color: r.font.color.rgb = color
    if size: r.font.size = Pt(size)
    if align: p.alignment = align
    if after is not None: p.paragraph_format.space_after = Pt(after)
    return p

def label(text):
    p = doc.add_paragraph(); r = p.add_run(f"[ {text} ]"); r.font.name = HEAD; r.font.size = Pt(9); r.font.color.rgb = ACCENT
    p.paragraph_format.space_after = Pt(2); return p

def field(paragraph, instr):
    r = paragraph.add_run(); f1 = OxmlElement("w:fldChar"); f1.set(qn("w:fldCharType"), "begin"); r._r.append(f1)
    r2 = paragraph.add_run(); it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = instr; r2._r.append(it)
    r3 = paragraph.add_run(); f2 = OxmlElement("w:fldChar"); f2.set(qn("w:fldCharType"), "end"); r3._r.append(f2)

def header_footer(section):
    section.header.is_linked_to_previous = False; section.footer.is_linked_to_previous = False
    hp = section.header.paragraphs[0]; hp.text = ""
    r = hp.add_run(HEADER); r.font.name = HEAD; r.font.size = Pt(8); r.font.color.rgb = MUTED
    fp = section.footer.paragraphs[0]; fp.text = ""; fp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r = fp.add_run("contour-expeditions.com  ·  Page "); r.font.size = Pt(8); r.font.color.rgb = MUTED
    field(fp, "PAGE")
    for run in fp.runs: run.font.size = Pt(8); run.font.color.rgb = MUTED

header_footer(sec)

_bm = [0]
def bookmark(paragraph, name):
    _bm[0] += 1
    st = OxmlElement("w:bookmarkStart"); st.set(qn("w:id"), str(_bm[0])); st.set(qn("w:name"), name)
    en = OxmlElement("w:bookmarkEnd"); en.set(qn("w:id"), str(_bm[0]))
    paragraph._p.insert(0, st); paragraph._p.append(en)

def link(paragraph, text, anchor, size=None, color=None, font=None, caps=False):
    h = OxmlElement("w:hyperlink"); h.set(qn("w:anchor"), anchor); h.set(qn("w:history"), "1")
    r = paragraph.add_run(text); r.font.all_caps = caps
    if size: r.font.size = Pt(size)
    if color: r.font.color.rgb = color
    if font: r.font.name = font
    h.append(r._r); paragraph._p.append(h)

def section_head(key, label_text=None):
    label(label_text or f"Section {num(key)}")
    h = doc.add_heading(heading(key), level=1); bookmark(h, key.replace("-", "_")); return h

def portrait(new_section):
    s2 = doc.add_section(WD_SECTION.NEW_PAGE) if new_section else doc.sections[0]
    s2.orientation = WD_ORIENT.PORTRAIT; s2.page_width, s2.page_height = Inches(8.5), Inches(11)
    for side in ("left_margin", "right_margin"): setattr(s2, side, Inches(0.75))
    s2.top_margin, s2.bottom_margin = Inches(0.7), Inches(0.7); header_footer(s2)

def kv(rows):
    tb = doc.add_table(rows=0, cols=2); borders(tb); tb.alignment = WD_TABLE_ALIGNMENT.CENTER
    for k, v in rows:
        row = tb.add_row().cells; cell_text(row[0], k, color=SLATE, size=8.5, font=HEAD, caps=True); shade(row[0], WASH); cell_text(row[1], v, size=10)
    for row in tb.rows: row.cells[0].width, row.cells[1].width = Inches(1.9), Inches(5.1)
    for gc, w in zip(tb._tbl.tblGrid.findall(qn("w:gridCol")), (1.9, 5.1)): gc.set(qn("w:w"), str(int(w * 1440)))

# ---------- Cover + contents ----------
# The logo takes approx. 0.75in of the cover, so the photo gives that much back.
doc.add_picture(LOGO, height=Inches(0.55)); doc.paragraphs[-1].paragraph_format.space_after = Pt(12)
doc.inline_shapes[-1]._inline.docPr.set("descr", "Contour Expeditions")
label("Self-Guided Trip Sheet")
t = doc.add_paragraph(); r = t.add_run(TITLE); r.font.name = HEAD; r.font.size = Pt(32); r.font.all_caps = True; r.font.color.rgb = INK
t.paragraph_format.space_after = Pt(0)
para(SUBTITLE, SLATE, 12, italic=True, after=10)
# Crop the photo to a full-width strip, so the cover and contents stay on one page.
buf = io.BytesIO()
ImageOps.fit(Image.open(COVER).convert("RGB"), (1680, int(1680 * ((COVER_H or 3.9) - 0.95) / 7)), centering=(0.5, COVER_Y)).save(buf, "JPEG", quality=85)
buf.seek(0)
doc.add_picture(buf, width=Inches(7))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
doc.add_heading("Contents", level=2)
for i, (k, title) in enumerate(SECTIONS, 1):
    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(3)
    r = p.add_run(f"{i}    "); r.font.name = HEAD; r.font.color.rgb = ACCENT; r.font.size = Pt(11)
    link(p, title, k.replace("-", "_"), size=11, color=INK, font=HEAD, caps=True)
    if k == "days":
        for d in DAYS:
            sp = doc.add_paragraph(); sp.paragraph_format.space_after = Pt(1); sp.paragraph_format.left_indent = Inches(0.35)
            link(sp, f"Day {d['n']}: {d['title']}", f"day_{d['n']}", size=9.5, color=SLATE)
para(f"Click a section to jump to it. {CONFIRM_NOTE} General support: {SUPPORT_PHONE}  ·  24/7 emergency line: {EMERGENCY_PHONE}.", MUTED, 9, after=0).paragraph_format.space_before = Pt(8)

# ---------- 1. Trip summary ----------
doc.add_page_break()
section_head("summary")
doc.add_heading("At a Glance", level=2)
kv(GLANCE)
doc.add_page_break()
doc.add_heading("High-Level Itinerary", level=2).paragraph_format.space_before = Pt(0)
para(LEAD, SLATE)
tb = doc.add_table(rows=1, cols=6); borders(tb); tb.autofit = False
for c, h in zip(tb.rows[0].cells, ("Day", "Route", "Distance", "Ascent / descent", "Walking time", "Overnight")):
    cell_text(c, h, color=RGBColor(0xFF, 0xFF, 0xFF), size=8.5, font=HEAD, caps=True); shade(c, "1F2326")
for i, rowdata in enumerate(OVERVIEW_ROWS):
    row = tb.add_row().cells; last = i == len(OVERVIEW_ROWS) - 1
    for c, v in zip(row, rowdata): cell_text(c, v, bold=last, size=9.5)
    if last:
        for c in row: shade(c, WASH)
widths = (0.45, 2.2, 0.75, 1.2, 1.15, 1.25)
for row in tb.rows:
    for c, w in zip(row.cells, widths): c.width = Inches(w)
for gc, w in zip(tb._tbl.tblGrid.findall(qn("w:gridCol")), widths): gc.set(qn("w:w"), str(int(w * 1440)))
doc.add_heading("Route Summary", level=2)
for d in DAYS:
    p = doc.add_paragraph(style="List Bullet"); r = p.add_run(f"Day {d['n']}: {d['title']}. "); r.bold = True
    p.add_run(d["sections"][0][1][0].split(". ")[0].rstrip(".") + ".")
p = para(DISCLAIMER, MUTED, 8.5, italic=True); p.paragraph_format.space_before = Pt(10)

# ---------- 2. Full route map (landscape page, or upright for tall routes) ----------
ms = doc.add_section(WD_SECTION.NEW_PAGE); ms.orientation = WD_ORIENT.PORTRAIT if MAP_PORTRAIT else WD_ORIENT.LANDSCAPE
ms.page_width, ms.page_height = (Inches(8.5), Inches(11)) if MAP_PORTRAIT else (Inches(11), Inches(8.5))
for side in ("left_margin", "right_margin"): setattr(ms, side, Inches(0.5))
ms.top_margin, ms.bottom_margin = Inches(0.55), Inches(0.5)
header_footer(ms)
label(f"Section {num('map')}")
h = doc.add_heading(heading("map"), level=2); h.paragraph_format.space_before = Pt(0); bookmark(h, "map")
def app_box(cell_qr, cell_text_):
    """The app's QR code, with the advice to use its live map on the trail."""
    shade(cell_qr, WASH)
    if cell_text_ is not cell_qr: shade(cell_text_, WASH)
    p = cell_qr.paragraphs[0]; p.paragraph_format.space_after = Pt(4); p.paragraph_format.space_before = Pt(4)
    p.add_run().add_picture(APP_QR, width=Inches(1.1 if MAP_PORTRAIT else 1.4))
    p = cell_text_.paragraphs[0] if cell_text_ is not cell_qr else cell_text_.add_paragraph()
    p.paragraph_format.space_before = Pt(4); p.paragraph_format.space_after = Pt(3)
    r = p.add_run(APP_NOTE[0]); r.font.name = HEAD; r.font.size = Pt(11); r.font.all_caps = True; r.font.color.rgb = ACCENT
    for t, size, color in ((APP_NOTE[1], 9.5, INK), (APP_NOTE[2], 8.5, MUTED)):
        p = cell_text_.add_paragraph(); p.paragraph_format.space_after = Pt(3); r = p.add_run(t); r.font.size = Pt(size); r.font.color.rgb = color

def app_table(widths):
    tb = doc.add_table(rows=1, cols=2); tb.autofit = False; tb.alignment = WD_TABLE_ALIGNMENT.CENTER
    for c, gc, w in zip(tb.rows[0].cells, tb._tbl.tblGrid.findall(qn("w:gridCol")), widths):
        c.width = Inches(w); gc.set(qn("w:w"), str(int(w * 1440)))
    return tb.rows[0].cells

if APP_NOTE and not MAP_PORTRAIT:  # wide page: the app box sits beside the map
    left, right = app_table((7.1, 2.8))
    p = left.paragraphs[0]; p.paragraph_format.space_after = Pt(0); p.add_run().add_picture(f"{DOC}/map.jpg", height=Inches(5.65))
    app_box(right, right)
else:
    doc.add_picture(f"{DOC}/map.jpg", height=Inches((6.5 if APP_NOTE else 8.2) if MAP_PORTRAIT else 6.0))
    if APP_NOTE: doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
para(MAP_LEGEND + " " + LIFT_NOTE
     + MAP_CREDIT + " " + MAP_USE, MUTED, 8, after=6 if APP_NOTE else 0)
if APP_NOTE and MAP_PORTRAIT:
    app_box(*app_table((1.4, 5.9)))

# ---------- 3. Before and after ----------
portrait(True)
section_head("before-after")
doc.add_heading(BEFORE_TITLE, level=2)
for k, v in BEFORE:
    p = doc.add_paragraph(style="List Bullet"); r = p.add_run(k + ". "); r.bold = True; p.add_run(v)
doc.add_heading(AFTER_TITLE, level=2)
for k, v in AFTER:
    p = doc.add_paragraph(style="List Bullet"); r = p.add_run(k + ". "); r.bold = True; p.add_run(v)

# ---------- 4. Getting there ----------
doc.add_page_break(); section_head("getting")
for h3, paras in GETTING:
    doc.add_heading(h3, level=3)
    for t in paras: para(t)

# ---------- 5. Packing ----------
doc.add_page_break(); section_head("packing")
para(PACK_LEAD, SLATE)
for h3, items in PACKING:
    doc.add_heading(h3, level=3)
    for it in items:
        p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(1); p.paragraph_format.left_indent = Inches(0.1)
        r = p.add_run("☐  "); r.font.color.rgb = ACCENT; p.add_run(it)

# ---------- 6. Safety ----------
doc.add_page_break(); section_head("safety")
for k, v in SAFETY:
    doc.add_heading(k, level=3); para(v)
doc.add_heading("Contact Contour Expeditions", level=2)
kv(CONTACT)
p = para(DISCLAIMER, MUTED, 8.5, italic=True); p.paragraph_format.space_before = Pt(12)

# ---------- 7. Day by day ----------
for i, d in enumerate(DAYS):
    doc.add_page_break()
    if i == 0:
        label(f"Section {num('days')}"); h = doc.add_heading(heading("days"), level=1); bookmark(h, "days")
        para("Each day has its own map, elevation profile and route notes." + (" " + DAYS_NOTE if DAYS_NOTE else ""), SLATE)
    label(f"Day {d['n']}")
    h = doc.add_heading(d["title"], level=2); bookmark(h, f"day_{d['n']}")
    tb = doc.add_table(rows=2, cols=len(d["stats"])); borders(tb)
    for j, (k, v) in enumerate(d["stats"]):
        cell_text(tb.rows[0].cells[j], k, color=SLATE, size=8, font=HEAD, caps=True); shade(tb.rows[0].cells[j], WASH)
        cell_text(tb.rows[1].cells[j], v, bold=True, size=10)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)
    doc.add_picture(f"{DOC}/daymap-{d['n']}.jpg", width=Inches(7))
    para("Today's route is the red dashed line, with arrows showing the direction of travel; the rest of the " + TRIP_NOUN + " is dashed grey. Red circles: notable stops. " + LIFT_NOTE + MAP_CREDIT, MUTED, 8, after=6)
    doc.add_picture(f"{DOC}/profile-{d['n']}.png", width=Inches(7))
    para(PROFILE_NOTE, MUTED, 8, after=4)
    for h3, paras in day_sections(d):
        doc.add_heading(h3, level=3)
        for t in paras: para(t)

out = sys.argv[1]
for sh in doc.inline_shapes:  # no side margins, so pictures line up with the text
    for side in ("distT", "distB", "distL", "distR"): sh._inline.set(side, "0")
doc.save(out); print("saved", out)
