"""Letterhead: blank and sample letter, as Word files (Google Drive turns them into Google Docs). letterhead.py CONTACT.json OUT
Word's first page has the full logo; later pages have a small one. Needs python-docx and Oswald.ttf in FONTS (not used by the pictures)."""
import json, os, re, subprocess, sys
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH as AL
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", ".."); sys.path.insert(0, os.path.join(HERE, "..", "merch"))
import art
C = json.load(open(sys.argv[1])); OUT = sys.argv[2]; TMP = "/tmp/lh"; os.makedirs(OUT, exist_ok=True); os.makedirs(TMP, exist_ok=True)
INK, GREY, RED = RGBColor(0x1f, 0x23, 0x26), RGBColor(0x5d, 0x66, 0x6d), RGBColor(0xc8, 0x55, 0x3d)
NAME = re.search(r"<svg[^>]*>(.*)</svg>", open(os.path.join(ROOT, "assets", "img", "logo-name.svg")).read(), re.S)[1]
lock = f'<g transform="translate(178 200)">{art.logo_print(376)}</g><g transform="translate(400 110) scale(1.42) translate(-255 -52)" >{NAME}</g>'
wave = art.ridges(-20, 2620, 52, 150, 6, 17, "#b4bbc0", art.RED, w=2, bold=3.6, every=3, red=3)
PICS = {"logo": (926, 400, lock), "ridges": (2600, 262, wave)}
json.dump([dict(n=n, w=w, h=h, svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{s}</svg>') for n, (w, h, s) in PICS.items()], open(TMP + "/j.json", "w"))
open(TMP + "/r.js", "w").write("""const {chromium}=require('playwright'),fs=require('fs');(async()=>{const b=await chromium.launch(),p=await b.newPage({deviceScaleFactor:2});
for(const j of JSON.parse(fs.readFileSync('/tmp/lh/j.json'))){await p.setViewportSize({width:j.w,height:j.h});await p.setContent('<style>*{margin:0}svg{display:block}</style>'+j.svg);await p.screenshot({path:'/tmp/lh/'+j.n+'.png'})}await b.close()})()""")
subprocess.run(["node", TMP + "/r.js"], check=True)

def run(p, s, size, col=INK, bold=False, font="Inter"):
    r = p.add_run(s); r.font.size = Pt(size); r.font.color.rgb = col; r.font.bold = bold; r.font.name = font
    f = r._element.get_or_add_rPr().get_or_add_rFonts()
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"): f.set(qn(a), font)
    return r
def tight(p, before=0, after=0, line=1.0):
    p.paragraph_format.space_before, p.paragraph_format.space_after, p.paragraph_format.line_spacing = Pt(before), Pt(after), line; return p
def no_borders(t):
    b = OxmlElement("w:tblBorders")
    for s in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement("w:" + s); e.set(qn("w:val"), "nil"); b.append(e)
    t._tbl.tblPr.append(b); m = OxmlElement("w:tblCellMar")
    for s in ("left", "right"):
        e = OxmlElement("w:" + s); e.set(qn("w:w"), "0"); e.set(qn("w:type"), "dxa"); m.append(e)
    t._tbl.tblPr.append(m)
def footer(f):
    p = tight(f.paragraphs[0]); p.alignment = AL.CENTER
    p.add_run().add_picture(TMP + "/ridges.png", width=Inches(6.5))
    p = tight(f.add_paragraph(), 4); p.alignment = AL.CENTER
    run(p, "Contour Expeditions LLC   |   " + C["place"] + "   |   " + C["web"], 8, GREY)

def letter(path, body):
    d = Document(); s = d.sections[0]
    s.page_width, s.page_height = Inches(8.5), Inches(11); s.left_margin = s.right_margin = Inches(1)
    s.top_margin, s.bottom_margin, s.header_distance, s.footer_distance = Inches(2.2), Inches(1.4), Inches(.4), Inches(.4)
    s.different_first_page_header_footer = True
    st = d.styles["Normal"]; st.font.name = "Inter"; st.font.size = Pt(10.5); st.font.color.rgb = INK; st._element.rPr.rFonts.set(qn("w:eastAsia"), "Inter")
    st.paragraph_format.space_after, st.paragraph_format.line_spacing = Pt(8), 1.25
    for n, z in (("Heading 1", 18), ("Heading 2", 13)):   # so titles match the website
        h = d.styles[n]; h.font.name = "Oswald"; h.font.size = Pt(z); h.font.bold = False; h.font.color.rgb = INK
        rf = h._element.get_or_add_rPr().get_or_add_rFonts()
        for a in list(rf.attrib):
            if "Theme" in a: del rf.attrib[a]
        for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"): rf.set(qn(a), "Oswald")
    h = s.first_page_header; t = h.add_table(1, 2, Inches(6.5)); no_borders(t); t.autofit = False
    for c, w in zip(t.rows[0].cells, (3.5, 3.0)): c.width = Inches(w)
    tight(t.cell(0, 0).paragraphs[0]).add_run().add_picture(TMP + "/logo.png", width=Inches(2.35))
    c = t.cell(0, 1)
    for i, k in enumerate(("phone", "office_email", "web")):
        p = tight(c.paragraphs[0] if i == 0 else c.add_paragraph(), 14 if i == 0 else 0, 0, 1.3); p.alignment = AL.RIGHT; run(p, C[k], 9, GREY)
    h._element.remove(h.paragraphs[0]._element) if h.paragraphs and h.paragraphs[0]._element.getnext() is not None else None
    tight(h.add_paragraph())
    tight(s.header.paragraphs[0]).add_run().add_picture(TMP + "/logo.png", width=Inches(1.5))
    footer(s.first_page_footer); footer(s.footer)
    for x in body:
        p = d.add_paragraph()
        if x: run(p, x, 10.5)
    for part in (s.first_page_header, s.header, s.first_page_footer, s.footer):   # without this some apps push pictures 1/8 in to the right
        for e in part._element.iter(qn("wp:inline")):
            for a in ("distT", "distB", "distL", "distR"): e.set(a, "0")
    d.core_properties.author = "Contour Expeditions"; d.core_properties.title = os.path.basename(path)[:-5]; d.save(path)
letter(OUT + "/Contour letterhead (blank).docx", [""])
letter(OUT + "/Contour letter (fill in).docx", ["[Date]", "[Name]\n[Company]\n[Address]", "Dear [Name],", "[Write your letter here. The logo and the footer are already on every page.]", "", "Sincerely,", "", C["name"] + "\n" + C["title"] + ", Contour Expeditions\n" + C["phone"] + "\n" + C["email"]])
letter(TMP + "/twopage.docx", ["Test paragraph. " * 40] * 9)
