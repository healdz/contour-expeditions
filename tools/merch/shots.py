"""Every picture in the shop: which product, which print and which of Printful's views.
  python3 shots.py REF OUT [name ...]    REF: a pushed commit that holds prints/. Names: beginnings of item names, to redo a few.
Then copy OUT/*.jpg to tools/site-builder/shop/photos/. Product and view numbers are Printful's (catalog and "mockup styles")."""
import glob, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from printful import run
TRIPS = "via-alpina vajolet triglav picos fishermens multisport balkans huayhuash chimborazo cotopaxi morocco".split()
D, E = (lambda f: ("dtg", f)), (lambda f: ("embroidery", f))
J = {}   # item: (product, variant, prints, {picture name: view})
men, women, tee, teew = (380, 10780), (1412, 32028), (586, 15115), (360, 10188)
for t in TRIPS:
    for d in ("hex", "line"):
        J[f"hoodie-{d}-men-{t}"] = (*men, {"front": D("chest-a"), "back": D(f"back-{d}-{t}")}, {f"hoodie-{d}-men-{t}": 19840, f"hoodie-{d}-flat-men-{t}": 19945, f"print-{d}-{t}": 22333})
        J[f"hoodie-{d}-women-{t}"] = (*women, {"front": D("chest-d"), "back": D(f"back-{'tee' if d == 'hex' else 'linew'}-{t}")}, {f"hoodie-{d}-women-{t}": 29016, f"hoodie-{d}-flat-women-{t}": 28923})
    J[f"tee-hex-men-{t}"] = (*tee, {"front": D("chest-b"), "back": D("back-tee-" + t)}, {f"tee-hex-men-{t}": 2304, f"tee-hex-flat-men-{t}": 20524})
    J[f"tee-hex-women-{t}"] = (*teew, {"front": D("chest-d"), "back": D("back-hexw-" + t)}, {f"tee-hex-women-{t}": 20550, f"tee-hex-flat-women-{t}": 26080})
    J["bottle-" + t] = (382, 16030, {"default": ("uv", "bottle-" + t)}, {"bottle-" + t: 22986, "bottle-hand-" + t: 20019})
    J["mug-" + t] = (407, 11189, {"default": ("sublimation", "mug-" + t)}, {"mug-" + t: 3325, "mug-out-" + t: 3330, "mug-hand-" + t: 3328})
    for s in ("sticker", "stickerdark"): J[f"{s}-{t}"] = (358, 10165, {"default": ("digital", f"{s}-{t}")}, {f"{s}-{t}": 19014, f"{s}-flat-{t}": 19002, f"{s}-book-{t}": 19050, f"{s}-car-{t}": 19066})   # 5.5 in kiss-cut
    for s in ("stickername",): J[f"{s}-{t}"] = (957, 24966, {"front": ("digital", f"{s}-{t}")}, {f"{s}-{t}": 28014, f"{s}-lid-{t}": 28024, f"{s}-book-{t}": 28019})
# The other colors (owner, 2026-12-31): {our name: Printful's variant}. Printful's own color names are in shop.json ("fabric").
MEN = {"grey": 11483, "dark-green": 16164, "navy": 11493}; TEE = {"grey": 17699, "dark-green": 17692, "navy": 17499}; TEEW = {"grey": 10195, "dark-green": 46522, "navy": 10237}
for t in TRIPS:
    for d in ("hex", "line"):
        for c, v in MEN.items(): J[f"hoodie-{d}-men-{t}-{c}"] = (380, v, {"front": D("chest-a"), "back": D(f"back-{'linec' if d == 'line' else d}-{t}")}, {f"hoodie-{d}-men-{t}-{c}": 19840, f"hoodie-{d}-flat-men-{t}-{c}": 19945, f"print-{d}-{t}-{c}": 22333})
        J[f"hoodie-{d}-women-{t}-light-grey"] = (1412, 32027, {"front": D("chest-d-ink"), "back": D(f"back-{d}inkw-{t}")}, {f"hoodie-{d}-women-{t}-light-grey": 29016, f"hoodie-{d}-flat-women-{t}-light-grey": 28923})
        J[f"print-{d}-{t}-light-grey"] = (380, 10786, {"back": D(f"back-{d}ink-{t}")}, {f"print-{d}-{t}-light-grey": 22333})
    for c, v in TEE.items(): J[f"tee-hex-men-{t}-{c}"] = (586, v, {"front": D("chest-b"), "back": D("back-tee-" + t)}, {f"tee-hex-men-{t}-{c}": 2304, f"tee-hex-flat-men-{t}-{c}": 20524})
    for c, v in TEEW.items(): J[f"tee-hex-women-{t}-{c}"] = (360, v, {"front": D("chest-d"), "back": D("back-hexw-" + t)}, {f"tee-hex-women-{t}-{c}": 20550, f"tee-hex-flat-women-{t}-{c}": 26080})
J["fronts-women-light-grey"] = (1412, 32027, {"front": D("chest-d-ink")}, {"hoodie-front-women-light-grey": 29021})
for c, v in MEN.items(): J["fronts-" + c] = (380, v, {"front": D("chest-a")}, {f"hoodie-front-men-{c}": 19837, f"hoodie-logo-{c}": 27309, f"hoodie-logo-women-{c}": 27310, f"hoodie-logo-folded-{c}": 19934, f"hoodie-logo-back-{c}": 19982})
for c, v in TEE.items(): J["tee-fronts-" + c] = (586, v, {"front": D("chest-b")}, {f"tee-front-men-{c}": 2305, f"tee-logo-{c}": 2280, f"tee-logo-women-{c}": 25998, f"tee-logo-folded-{c}": 25726, f"tee-logo-back-{c}": 2259})
for c, v in TEEW.items(): J["tee-front-women-" + c] = (360, v, {"front": D("chest-d")}, {"tee-front-women-" + c: 20552})
for c, v in {"black": 15115, **TEE}.items(): J["tee-profile-" + c] = (586, v, {"front": D("front-profile-light")}, {f"tee-profile-{c}": 2258, f"tee-profile-women-{c}": 25998, f"tee-profile-flat-{c}": 2311})
for c, v in (("black", 11256), ("grey", 11261), ("navy", 13254)): J["crew-" + c] = (411, v, {"front": D("front-ridges")}, {f"crew-ridge-{c}": 20456, f"crew-women-{c}": 3440, f"crew-folded-{c}": 3457, f"crew-back-{c}": 3341})
for c, v in (("black", 16717), ("light-grey", 16737)): J["quarterzip-" + c] = (674, v, {"embroidery_chest_left": E("stitch-chest")}, {f"quarterzip-{c}": 6480, f"quarterzip-men-{c}": 6473, f"quarterzip-women-{c}": 6478, f"quarterzip-back-{c}": 6479})
for s in ("logo", "words", "ridges", "round", "topo"): J["st-" + s] = (957, 24966, {"front": ("digital", "st-" + s)}, {f"st-{s}": 28014, f"st-{s}-lid": 28024, f"st-{s}-book": 28019})
J["fronts"] = (*men, {"front": D("chest-a")}, {"hoodie-front-men": 19837, "hoodie-logo": 27309, "hoodie-logo-women": 27310, "hoodie-logo-folded": 19934, "hoodie-logo-back": 19982})
# Trip quarter zip: Printful can't stitch the logo and print the back on the same one, so both are printed (DTF).
for c, v in (("", 16717), ("-navy", 16742), ("-light-grey", 16737)):
    for t in TRIPS: J[f"quarterzip-trip-{t}{c}"] = (674, v, {"chest_left_dtf": ("dtfilm", "stitch-chest"), "back_dtf": ("dtfilm", f"back-line{'inkw' if 'light' in c else 'w'}-{t}")},
        {f"quarterzip-trip-{t}{c}": 6467} | ({f"quarterzip-trip-front{c}": 6466, f"quarterzip-trip-side{c}": 6488} if t == TRIPS[0] else {}))
J["fronts-women"] = (*women, {"front": D("chest-d")}, {"hoodie-front-women": 29021})
J["tee-fronts"] = (*tee, {"front": D("chest-b")}, {"tee-front-men": 2305, "tee-logo": 2280, "tee-logo-women": 25998, "tee-logo-folded": 25726, "tee-logo-back": 2259})
J["tee-front-women"] = (*teew, {"front": D("chest-d")}, {"tee-front-women": 20552})
J["tee-profile"] = (586, 16524, {"front": D("front-profile")}, {"tee-profile": 2258, "tee-profile-women": 25998, "tee-profile-flat": 2311, "tee-profile-print": 22469})
J["crew"] = (411, 16157, {"front": D("front-ridges")}, {"crew-ridge": 20456, "crew-women": 3440, "crew-folded": 3457, "crew-back": 3341})
J["quarterzip"] = (674, 16742, {"embroidery_chest_left": E("stitch-chest")}, {"quarterzip": 6480, "quarterzip-men": 6473, "quarterzip-women": 6478, "quarterzip-back": 6479})
for c, v in (("dark-green", 20571), ("grey", 10807), ("navy", 5595), ("black", 5531)):
    J["ridge-" + c] = (146, v, {"front": D("chest-c"), "back": D("back-ridges")}, {f"ridge-{c}": 1416, f"ridge-front-{c}": 1415, f"ridge-women-{c}": 1421, f"ridge-flat-{c}": 1646})
for c, v in (("khaki", 4625), ("black", 4622)):
    J["fivepanel-" + c] = (92, v, {"embroidery_front": E("stitch-fivepanel")}, {f"fivepanel-{c}": 12896, f"fivepanel-men-{c}": 12903, f"fivepanel-women-{c}": 12904, f"fivepanel-side-{c}": 12899, f"fivepanel-back-{c}": 12897})
for c, v in (("black", 20487), ("walnut", 20489)):
    J["beanie-" + c] = (809, v, {"embroidery_front": E("stitch-beanie")}, {f"beanie-{c}": 23674, f"beanie-women-{c}": 23673, f"beanie-men-{c}": 23672, f"beanie-side-{c}": 23679, f"beanie-floor-{c}": 23676})
J["trucker"] = (422, 16711, {"embroidery_front": E("stitch-trucker")}, {"trucker": 5260, "trucker-women": 5276, "trucker-men": 5284, "trucker-side": 5265, "trucker-back": 5261})
J["bottle-other"] = (382, 16030, {"default": ("uv", "bottle-via-alpina")}, {"bottle-other": 22981})
J["mug-other"] = (407, 11189, {"default": ("sublimation", "mug-via-alpina")}, {"mug-other": 3324})
J["bottle-logo"] = (382, 16030, {"default": ("uv", "bottle-logo")}, {"bottle-logo": 20029, "bottle-logo-hand": 20017, "bottle-logo-open": 19998, "bottle-logo-wood": 20028})
J["straw"] = (788, 20175, {"default": ("sublimation", "straw-logo")}, {"straw": 22883, "straw-hand": 22878, "straw-open": 22867, "straw-lid": 22877, "straw-back": 22860})
J["mug-logo"] = (407, 11189, {"default": ("sublimation", "mug-logo")}, {"mug-logo": 3326, "mug-logo-hand": 3329, "mug-logo-men": 3331, "mug-logo-pair": 22343})

if __name__ == "__main__":
    from PIL import Image
    ref, out = sys.argv[1:3]; pick = {n: j for n, j in J.items() if len(sys.argv) < 4 or n.startswith(tuple(sys.argv[3:]))}
    run(ref, out, {n: (p, v, pl, list(s.values())) for n, (p, v, pl, s) in pick.items()})
    for n, (_, _, _, s) in pick.items():
        for pic, style in s.items():
            f = f"{out}/raw/{n}.{style}.jpg"
            if os.path.exists(f): Image.open(f).convert("RGB").save(f"{out}/{pic}.jpg", quality=82, optimize=True, progressive=True)
            else: print("missing", pic)
    # the sets: each sticker's own print, side by side on plain paper
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "prints")
    def sheet(pic, spots):
        from PIL import ImageFilter
        S = Image.new("RGB", (1000, 1000), "#e9e6e0")
        for f, w, x, y in spots:
            m = Image.open(f"{here}/{f}.png").convert("RGBA"); m = m.crop(m.getbbox()); m = m.resize((w, round(w * m.height / m.width)), Image.LANCZOS)
            a = Image.new("L", (1000, 1000)); p = (x - m.width // 2, y - m.height // 2); a.paste(m.getchannel("A").point(lambda v: v * 32 // 100), (p[0] + 4, p[1] + 7))
            S.paste("#2a2a2a", (0, 0), a.filter(ImageFilter.GaussianBlur(9))); S.paste(m, p, m)
        S.save(f"{out}/{pic}.jpg", quality=86, optimize=True, progressive=True)
    for t in TRIPS: sheet("stickerset-" + t, [("sticker-" + t, 380, 275, 325), ("stickerdark-" + t, 380, 725, 325), ("stickername-" + t, 590, 500, 795)])
    sheet("st-pack", [("st-logo", 285, 185, 250), ("st-topo", 285, 500, 250), ("st-round", 285, 815, 250), ("st-words", 560, 500, 560), ("st-ridges", 560, 500, 830)])
