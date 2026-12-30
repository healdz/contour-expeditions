"""Flat garment drawings (viewBox 0 0 800 920; about 20 units to the inch) for the design proposal."""
from art import uid
def shade(c, f):
    r = [int(c[i:i+2], 16) for i in (1, 3, 5)]
    r = [max(0, min(255, int(v * f if f < 1 else v + (255 - v) * (f - 1)))) for v in r]
    return "#%02x%02x%02x" % tuple(r)
def dark(c): return sum(int(c[i:i+2], 16) for i in (1, 3, 5)) < 330

def mir(p):  # mirror a list of path commands [(cmd, [coords])] around x=400
    return p
def sym(right):
    """Closed path from its right half: list of ('L',x,y) or ('Q',cx,cy,x,y) starting with ('M',x,y) at centre top, ending at centre bottom."""
    d = ""; pts = []
    for s in right:
        d += s[0] + " ".join(str(v) for v in s[1:]); pts.append(s)
    for i in range(len(pts) - 1, 0, -1):
        s, p = pts[i], pts[i - 1]; ex, ey = p[-2], p[-1]
        if s[0] == "L": d += f"L{800-ex} {ey}"
        elif s[0] == "Q": d += f"Q{800-s[1]} {s[2]} {800-ex} {ey}"
        elif s[0] == "C": d += f"C{800-s[3]} {s[4]} {800-s[1]} {s[2]} {800-ex} {ey}"
    return d + "Z"

FOLDS = {
 "tee": ["M232 330Q250 470 238 640", "M568 330Q550 470 562 640", "M250 300Q300 350 330 420", "M550 300Q500 350 470 420", "M260 790Q330 740 350 660", "M540 790Q470 740 450 660", "M170 250Q200 290 215 340", "M630 250Q600 290 585 340"],
 "hood": ["M225 380Q250 520 235 700", "M575 380Q550 520 565 700", "M165 330Q190 480 150 640", "M635 330Q610 480 650 640", "M140 520Q165 560 170 600", "M660 520Q635 560 630 600", "M240 330Q300 380 330 450", "M560 330Q500 380 470 450", "M260 770Q330 740 370 690", "M540 770Q470 740 430 690"],
}
def base(paths, color, folds, extra=""):
    c, b = uid(), uid(); hl, sh = ("#ffffff", "#000000")
    a1, a2 = (.075, .55) if dark(color) else (.5, .13)
    body = "".join(f'<path d="{p}"/>' for p in paths)
    f = "".join(f'<path d="{p}" stroke="{sh}" stroke-opacity="{a2}" stroke-width="20" transform="translate(7 5)"/><path d="{p}" stroke="{hl}" stroke-opacity="{a1}" stroke-width="16" transform="translate(-6 -3)"/>' for p in folds)
    g = uid()
    return (f'<defs><clipPath id="{c}">{body}</clipPath><filter id="{b}" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="11"/></filter>'
            f'<linearGradient id="{g}" x1="0" x2="1"><stop offset="0" stop-color="#000" stop-opacity=".28"/><stop offset=".22" stop-color="#000" stop-opacity="0"/><stop offset=".45" stop-color="#fff" stop-opacity="{.05 if dark(color) else .16}"/><stop offset=".78" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".28"/></linearGradient></defs>'
            f'<g fill="{color}">{body}</g><g clip-path="url(#{c})"><g filter="url(#{b})" fill="none" stroke-linecap="round">{f}</g><rect width="800" height="920" fill="url(#{g})" opacity=".6"/>{extra}</g>')

def fit(s):
    """True proportions: about 21.8 units to the inch across the body. The artwork is never stretched."""
    return f'<g transform="translate(400 110) scale(1.12 .9) translate(-400 -110)">{s}</g>'
def seam(color, d, w=2, o=.5, dash=""):
    s = "#fff" if dark(color) else "#000"
    return f'<path d="{d}" fill="none" stroke="{s}" stroke-opacity="{o*.35 if dark(color) else o*.5}" stroke-width="{w}" {f"stroke-dasharray={chr(34)}{dash}{chr(34)}" if dash else ""}/>'
def edge(color, d, w=2.5):
    return f'<path d="{d}" fill="none" stroke="{shade(color, 1.16) if dark(color) else shade(color, .8)}" stroke-width="{w}" stroke-linejoin="round"/>'

def tee(color, back=False, art="", women=False):
    neck = ("Q", 460, 118, 478, 88)
    if women:
        r = [("M", 400, 132 if not back else 106), ("Q", 452, 130 if not back else 106, 482, 90), ("Q", 545, 106, 594, 136), ("Q", 648, 190, 690, 282), ("Q", 650, 316, 604, 330), ("L", 584, 286), ("Q", 566, 440, 566, 520), ("Q", 566, 660, 582, 786), ("Q", 490, 800, 400, 800)]
    else:
        r = [("M", 400, 128 if not back else 102), ("Q", 452, 126 if not back else 102, 482, 84), ("Q", 555, 104, 612, 134), ("Q", 680, 210, 728, 330), ("Q", 690, 366, 632, 384), ("L", 606, 306), ("Q", 598, 560, 610, 820), ("Q", 500, 836, 400, 836)]
    p = sym(r)
    x = 606 if not women else 584; hem = 822 if not women else 788
    s = ""
    if women:
        s += seam(color, "M594 136Q572 210 584 286", 2) + seam(color, "M206 136Q228 210 216 286", 2)
        s += seam(color, "M681 273Q642 304 600 318", 2, .6, "5 4") + seam(color, "M119 273Q158 304 200 318", 2, .6, "5 4") + seam(color, "M219 774Q400 790 581 774", 2, .6, "5 4")
    else:
        s += seam(color, "M612 134Q590 220 606 306", 2) + seam(color, "M188 134Q210 220 194 306", 2)
        s += seam(color, "M721 316Q684 350 628 370", 2, .6, "5 4") + seam(color, "M79 316Q116 350 172 370", 2, .6, "5 4") + seam(color, "M190 804Q400 822 610 804", 2, .6, "5 4")
    y = 84 if not women else 90
    if back:
        col = f'<path d="M318 {y}Q400 {y+34} 482 {y}L474 {y-9}Q400 {y+9} 326 {y-9}Z" fill="{shade(color,.86 if not dark(color) else 1.09)}"/>' + seam(color, f"M312 {y+4}Q400 122 488 {y+4}", 2, .6, "5 4")
        inner = ""
    else:
        inner = f'<path d="M318 {y}Q400 {y+20} 482 {y}Q452 {y+46} 400 {y+46}Q348 {y+46} 318 {y}Z" fill="{shade(color,.62)}"/><path d="M326 {y-6}Q400 {y+12} 474 {y-6}L482 {y}Q400 {y+22} 318 {y}Z" fill="{shade(color,.8 if not dark(color) else 1.05)}"/>'
        col = f'<path d="M318 {y}Q342 {y+62} 400 {y+62}Q458 {y+62} 482 {y}L472 {y-6}Q448 {y+44} 400 {y+44}Q352 {y+44} 328 {y-6}Z" fill="{shade(color,.9 if not dark(color) else 1.09)}"/>' + seam(color, f"M312 {y+4}Q340 {y+68} 400 {y+68}Q460 {y+68} 488 {y+4}", 2, .6, "5 4")
    return fit(base([p], color, FOLDS["tee"], s) + edge(color, p) + inner + col) + art

def _torso(back):
    return [("M", 400, 132), ("Q", 462, 126, 500, 118), ("Q", 566, 132, 616, 168), ("Q", 668, 240, 690, 420), ("Q", 706, 560, 716, 700), ("L", 654, 712), ("Q", 626, 560, 606, 400), ("Q", 600, 560, 604, 760), ("L", 604, 826), ("Q", 500, 840, 400, 840)]
def _ribs(color):
    o = ""
    d = "M196 770Q400 786 604 770L604 826Q400 852 196 826Z"
    o += f'<path d="{d}" fill="{shade(color,.92 if not dark(color) else 1.05)}"/>'
    o += "".join(f'<path d="M{x} {772+ (1-((x-400)/204)**2)*7:.0f}V{827+(1-((x-400)/204)**2)*11:.0f}" stroke="{"#fff" if dark(color) else "#000"}" stroke-opacity=".07" stroke-width="2.4"/>' for x in range(204, 604, 7))
    for m in (1, -1):
        t = "" if m == 1 else ' transform="translate(800 0) scale(-1 1)"'
        o += f'<g{t}><path d="M647 652L709 642Q714 672 716 700L654 712Z" fill="{shade(color,.92 if not dark(color) else 1.05)}"/>' + "".join(f'<path d="M{648+i*7.8:.0f} {654-i*1.3:.0f}L{655+i*7.8:.0f} {710-i*1.5:.0f}" stroke="{"#fff" if dark(color) else "#000"}" stroke-opacity=".07" stroke-width="2.4"/>' for i in range(8)) + seam(color, "M647 652L709 642", 2, .6) + '</g>'
    return o + seam(color, "M196 770Q400 786 604 770", 2, .8)

def hoodie(color, back=False, art="", cord=None):
    p = sym(_torso(back)); cord = cord or shade(color, 1.25 if dark(color) else .8)
    s = _ribs(color) + seam(color, "M616 168Q588 280 606 400", 2) + seam(color, "M184 168Q212 280 194 400", 2)
    o = base([p], color, FOLDS["hood"], s) + edge(color, p)
    hc = shade(color, 1.05 if dark(color) else .95)
    if back:
        hd = "M296 128Q288 60 340 34Q400 14 460 34Q512 60 504 128Q500 214 400 250Q300 214 296 128Z"
        o += base([hd], hc, ["M330 70Q350 160 392 222", "M470 70Q450 160 408 222"]) + edge(color, hd) + seam(color, "M400 24V248", 2, .8)
        o += seam(color, "M308 160Q330 214 400 238Q470 214 492 160", 2, .5, "5 4")
    else:
        pk = "M286 742L318 604Q400 612 482 604L514 742L514 772Q400 784 286 772Z"
        o += f'<path d="{pk}" fill="{shade(color,1.035 if dark(color) else .97)}"/>' + seam(color, pk, 2.4, 1) + seam(color, "M296 744L326 612", 2, .8, "5 4") + seam(color, "M504 744L474 612", 2, .8, "5 4")
        out = "M292 150Q276 60 338 32Q400 10 462 32Q524 60 508 150Q470 190 400 236Q330 190 292 150Z"
        o += base([out], hc, ["M312 70Q300 130 340 190", "M488 70Q500 130 460 190"]) + edge(color, out)
        inn = "M326 134Q318 72 352 54Q400 40 448 54Q482 72 474 134Q450 176 400 214Q350 176 326 134Z"
        o += f'<path d="{inn}" fill="{shade(color,.5 if dark(color) else .72)}"/>' + seam(color, inn, 2, .8)
        o += f'<path d="M330 132Q400 158 470 132Q450 176 400 214Q350 176 330 132Z" fill="{shade(color,.72 if dark(color) else .84)}"/>'
        o += f'<g fill="none" stroke="{cord}" stroke-width="6" stroke-linecap="round"><path d="M362 200Q352 260 358 352"/><path d="M438 200Q450 260 442 340"/></g><g fill="{shade(cord,.8)}"><rect x="353.500" y="346" width="9" height="20" rx="2"/><rect x="437" y="334" width="9" height="20" rx="2"/></g>'
    return fit(o) + art

def crew(color, back=False, art="", zipc=None):
    p = sym([("M", 400, 140)] + _torso(back)[1:])
    s = _ribs(color) + seam(color, "M616 168Q588 280 606 400", 2) + seam(color, "M184 168Q212 280 194 400", 2)
    o = base([p], color, FOLDS["hood"], s) + edge(color, p)
    rc = shade(color, .9 if not dark(color) else 1.09)
    if zipc is not None:   # quarter zip with a stand collar
        k = "M306 122Q300 84 318 60Q400 40 482 60Q500 84 494 122Q470 156 400 172Q330 156 306 122Z"
        o += base([k], shade(color, .97 if not dark(color) else 1.04), []) + edge(color, k)
        o += f'<path d="M318 60Q400 40 482 60Q450 82 400 84Q350 82 318 60Z" fill="{shade(color,.6)}"/>'
        o += f'<path d="M400 84V330" stroke="{shade(color,.55)}" stroke-width="12"/><path d="M400 84V330" stroke="{zipc}" stroke-width="5" stroke-dasharray="3 2.500"/><rect x="394" y="92" width="12" height="30" rx="3" fill="{zipc}"/>' + seam(color, "M386 88V340H414V88", 2, 1, "5 4")
        return fit(o) + art
    if back: 
        o += f'<path d="M300 118Q400 158 500 118L488 100Q400 134 312 100Z" fill="{rc}"/>' + edge(color, "M300 118Q400 158 500 118")
    else:
        o += f'<path d="M312 104Q400 128 488 104Q470 168 400 168Q330 168 312 104Z" fill="{shade(color,.6)}"/><path d="M300 118Q330 194 400 194Q470 194 500 118L484 102Q458 166 400 166Q342 166 316 102Z" fill="{rc}"/>' + edge(color, "M300 118Q330 194 400 194Q470 194 500 118", 2)
        o += seam(color, "M384 194L400 222L416 194", 2, .8)
    return fit(o) + art

# hats, beanie, bottle: viewBox 0 0 800 620
def five_panel(color, art="", strap="#4a3a2a", cord=False):
    crown = "M182 372Q172 190 270 122Q330 88 400 86Q470 88 530 122Q628 190 618 372Q510 342 400 342Q290 342 182 372Z"
    bill = "M180 364Q290 334 400 338Q510 334 620 364L634 384Q668 430 660 462Q540 410 400 410Q260 410 140 462Q132 430 166 384Z"
    s = seam(color, "M278 118Q250 230 262 352", 3, 1.1) + seam(color, "M522 118Q550 230 538 352", 3, 1.1) + seam(color, "M270 124Q242 230 254 354", 2, .8, "5 4") + seam(color, "M530 124Q558 230 546 354", 2, .8, "5 4")
    s += "".join(f'<circle cx="{x}" cy="230" r="6" fill="{shade(color,.55)}"/>' for x in (222, 578))
    o = base([crown], color, ["M210 180Q200 260 214 350", "M590 180Q600 260 586 350", "M330 110Q300 130 290 180", "M470 110Q500 130 510 180"], s) + edge(color, crown)
    o += f'<ellipse cx="400" cy="87" rx="13" ry="6" fill="{shade(color,.85)}"/>'
    b = base([bill], shade(color, .97), ["M200 420Q300 385 400 385"], "".join(seam(color, f"M{166-i*5} {398+i*15}Q290 {352+i*15} 400 {352+i*15}Q510 {352+i*15} {634+i*5} {398+i*15}", 2, .9, "5 4") for i in range(4))) + edge(color, bill)
    o += f'<path d="M182 372Q290 342 400 342Q510 342 618 372L622 384Q510 350 400 350Q290 350 178 384Z" fill="#000" opacity=".28"/>' + b
    if cord: o += f'<path d="M176 378Q290 338 400 338Q510 338 624 378" fill="none" stroke="{cord}" stroke-width="9" stroke-linecap="round"/><path d="M176 378Q290 338 400 338Q510 338 624 378" fill="none" stroke="#000" stroke-opacity=".25" stroke-width="9" stroke-dasharray="3 7"/><circle cx="178" cy="378" r="8" fill="{cord}"/><circle cx="622" cy="378" r="8" fill="{cord}"/>'
    return o + art

def trucker(front, mesh, bill_c, art=""):
    crown = "M176 376Q160 190 262 108Q330 70 400 68Q470 70 538 108Q640 190 624 376Q510 344 400 344Q290 344 176 376Z"
    fp = "M250 116Q330 70 400 68Q470 70 550 116Q576 230 560 356Q480 344 400 344Q320 344 240 356Q224 230 250 116Z"
    bill = "M174 368Q290 336 400 336Q510 336 626 368L638 388Q676 438 668 474Q540 416 400 416Q260 416 132 474Q124 438 162 388Z"
    m = uid()
    o = f'<defs><pattern id="{m}" width="11" height="11" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="11" height="11" fill="{mesh}"/><circle cx="5.500" cy="5.500" r="3" fill="#000" opacity=".5"/></pattern></defs>'
    o += f'<path d="{crown}" fill="url(#{m})"/>' + edge(mesh, crown)
    o += base([fp], front, ["M270 150Q250 240 262 340", "M530 150Q550 240 538 340"], seam(front, "M400 68V344", 0, 0)) + edge(front, fp)
    o += seam(front, "M258 120Q234 230 249 350", 2, .8, "5 4") + seam(front, "M542 120Q566 230 551 350", 2, .8, "5 4") + f'<ellipse cx="400" cy="69" rx="14" ry="6" fill="{bill_c}"/>'
    o += '<path d="M176 376Q290 344 400 344Q510 344 624 376L628 388Q510 352 400 352Q290 352 172 388Z" fill="#000" opacity=".3"/>'
    o += base([bill], bill_c, ["M200 432Q300 392 400 392"], "".join(seam(bill_c, f"M{160-i*5} {402+i*16}Q290 {355+i*16} 400 {355+i*16}Q510 {355+i*16} {640+i*5} {402+i*16}", 2, .9, "5 4") for i in range(4))) + edge(bill_c, bill)
    return o + art

def beanie(color, art=""):
    top = "M196 360Q186 170 300 104Q350 78 400 78Q450 78 500 104Q614 170 604 360Z"
    cuff = "M182 344Q400 312 618 344Q628 420 616 498Q400 526 184 498Q172 420 182 344Z"
    s = "".join(f'<path d="M{400+(x-400)*.36:.0f} 80Q{x} 200 {x} 370" fill="none" stroke="#000" stroke-opacity="{.34 if dark(color) else .13}" stroke-width="5"/>' for x in range(200, 612, 15))
    s2 = "".join(f'<path d="M{x} 310V530" stroke="#000" stroke-opacity="{.34 if dark(color) else .13}" stroke-width="5"/>' for x in range(188, 620, 15))
    o = base([top], color, ["M260 160Q220 260 230 350", "M540 160Q580 260 570 350"], s) + edge(color, top)
    o += '<path d="M182 336Q400 304 618 336L620 352Q400 320 180 352Z" fill="#000" opacity=".35"/>'
    o += base([cuff], shade(color, 1.03 if dark(color) else .98), ["M210 360Q200 430 214 490", "M590 360Q600 430 586 490"], s2) + edge(color, cuff)
    return o + art

def bottle(color, art="", cap="#1b1c1e"):   # viewBox 0 0 400 920
    b = "M96 250Q96 206 150 186L150 168L250 168L250 186Q304 206 304 250L304 850Q304 880 272 880L128 880Q96 880 96 850Z"
    c, g = uid(), uid(); d = dark(color)
    return (f'<defs><clipPath id="{c}"><path d="{b}"/></clipPath><linearGradient id="{g}" x1="96" x2="304" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#000" stop-opacity=".45"/><stop offset=".16" stop-color="#fff" stop-opacity="{.16 if d else .55}"/><stop offset=".28" stop-color="#fff" stop-opacity="0"/><stop offset=".7" stop-color="#000" stop-opacity=".04"/><stop offset="1" stop-color="#000" stop-opacity=".45"/></linearGradient></defs>'
            f'<path d="M168 60Q168 26 200 26Q232 26 232 60V96H216V62Q216 44 200 44Q184 44 184 62V96H168Z" fill="{cap}"/><rect x="142" y="88" width="116" height="84" rx="9" fill="{cap}"/>' + "".join(f'<path d="M{x} 96V164" stroke="#fff" stroke-opacity=".09" stroke-width="3"/>' for x in range(150, 256, 9)) +
            f'<rect x="150" y="168" width="100" height="16" fill="#b9bec2"/><path d="{b}" fill="{color}"/><g clip-path="url(#{c})">{art}<rect x="96" y="160" width="208" height="730" fill="url(#{g})"/><rect x="96" y="862" width="208" height="3" fill="#000" opacity=".25"/></g><path d="{b}" fill="none" stroke="#000" stroke-opacity=".25" stroke-width="2"/>')
