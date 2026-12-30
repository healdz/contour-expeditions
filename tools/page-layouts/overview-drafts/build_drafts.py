"""Preview of two drafts of the Guided, Unguided and Customize pages, next to the pages as they are now.
Run build.py, then: python3 -I tools/review-copy/build_review.py REV
              then: python3 -I tools/page-layouts/overview-drafts/build_drafts.py REV OUT
Nothing here changes the website. When the owner picks a draft, move its CSS and structure into build.py and styles.css."""
import os, re, shutil, sys

REV, OUT = map(os.path.abspath, sys.argv[1:3])
HERE = os.path.dirname(os.path.abspath(__file__))
PAGES = [("unguided", "unguided-trips", "Unguided Adventures"), ("guided", "guided-trips", "Guided Expeditions"), ("customize", "customize", "Customize Your Adventure")]
DRAFTS = [("d1", "Draft 1: less blank space"), ("d2", "Draft 2: new structure")]
SITE = "https://contour-expeditions.com/"


def one(rx, s, flags=re.S):
    m = re.findall(rx, s, flags)
    assert len(m) == 1, (len(m), rx)
    return m[0]


def section(s, start, end):
    i = s.index(start); return s[i:s.index(end, i)]


def d2_unguided(s):
    photo = one(r'<img src="[^"]*meadow-rest-sm\.jpg"[^>]*>', s)
    lead = one(r'What to Expect</h2>\s*(<p class="lead">.*?</p>)', s)
    lists = one(r'(<div class="grid grid-2 ov-lists">.*?</ul></div>\s*</div>)', s)
    video = one(r'(<figure class="app-video">.*?</figure>)', s)
    app_lead = one(r'Your Trip on Your Phone</h2>\s*(<p class="lead">.*?</p>)', s)
    names = "".join(f"<li>{n}</li>" for n in re.findall(r"<li><h3>(.*?)</h3>", one(r'(<ul class="app-list">.*?</ul>)', s)))
    stores = one(r'(<div class="app-stores.*?</div>)\s*<p class="app-note">', s)
    note = one(r'(<p class="app-note">.*?</p>)', s)
    return f'''<section class="section" aria-labelledby="expect-h"><div class="container">
      <div class="split ov-intro"><div><span class="label">How It Works</span><h2 id="expect-h">What to Expect</h2>{lead}</div>{photo}</div>
      {lists}</div></section>
    <section class="section app-feature" id="app"><div class="container d2-app">
      <div><span class="label">The Contour App</span><h2>Your Trip on Your Phone</h2>{app_lead}<ul class="checklist">{names}</ul></div>
      <div>{video}{stores}{note}</div></div></section>
    ''' + trips(s)


def d2_guided(s):
    photo = one(r'<img src="[^"]*high-trail-sm\.jpg"[^>]*>', s)
    lead = one(r'What to Expect</h2>\s*<p class="lead">(.*?)</p>', s)
    feats = one(r'(<ul class="app-list">.*?</ul>)', s)
    note = one(r'(<p class="app-note">.*?</p>)', s)
    return f'''<section class="section" aria-labelledby="expect-h"><div class="container">
      <div class="split ov-intro"><div><span class="label">How It Works</span><h2 id="expect-h">What to Expect</h2><p class="lead">{lead} We take no more than 10 guests on a trip.</p></div>{photo}</div>
      <h2 class="d2-inc" id="included">What's Included</h2>{feats}{note}</div></section>
    ''' + trips(s)


def trips(s):
    t = section(s, '<section class="section section-panel" id="trips"', '<section class="section cta-band')
    # The black bar just below already asks "Have Questions?", so the second link goes.
    t, n = re.subn(r'<a class="text-link" href="contact\.html">.*?</a>', "", t, flags=re.S)
    assert n == 1
    return t


def d2_customize(s):
    lead = one(r'A Trip Planned for You</h2>\s*(<p class="lead">.*?</p>)', s)
    form = one(r'(<form\b[^>]*custom-expedition-form.*?</form>)', s) if 'custom-expedition-form' in s else None
    box = section(s, '<section class="section" id="custom-form"', '<section class="section cta-band')
    head = one(r'<div class="section-head">(.*?)</div>', box)
    inner = box[box.index('</div>', box.index('section-head')) + 6:box.rindex('</div>')]
    steps = one(r'<ol class="steps">(.*?)</ol>', s).replace("<h3>", "<h4>").replace("</h3>", "</h4>").replace("Use the form below to", "Use the form to")
    helps = ["Route planning, with time to acclimatize and ways to cut the route short if you need to",
             "Introductions to guiding organizations and outfitters in the area you're visiting",
             "Permits, park fees, transfers, accommodation and gear rental",
             "Updates on the weather and trail conditions, and a support line you can call 24/7"]
    return f'''<section class="section" aria-labelledby="form-h"><div class="container d2-cz">
      <div class="d2-cz-intro"><span class="label">What We Do</span><h2>A Trip Planned for You</h2>{lead}
        <p>You can also start from one of our existing trips and tell us what you'd like to change. We can plan the whole trip, or only the parts you don't want to do yourself.</p></div>
      <div class="d2-cz-form" id="custom-form">{head}{inner}</div>
      <div class="d2-cz-more"><h3>How It Works</h3><ol class="steps steps-compact">{steps}</ol>
        <h3>How We Can Help</h3><ul class="checklist">{"".join(f"<li>{h}</li>" for h in helps)}</ul></div>
    </div></section>
    '''


opts = [("index", "Compare the drafts")] + [(f"{d}-{k}", f"{dn.split(':')[0]}: {n}") for d, dn in DRAFTS for k, _, n in PAGES]
def bar(cur):
    return ('<div class="review-bar" data-uncommentable><label for="review-page">Page <select id="review-page">' + "".join(f'<option value="{v}"{" selected" if v == cur else ""}>{n}</option>' for v, n in opts)
            + '</select></label><span>Draft: not on the website.</span><a id="review-go" href="index.html" hidden></a></div>')


shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)
used = {"assets/js/main.js", "assets/img/contours.svg", "assets/css/styles.css"}
for key, src, name in PAGES:
    s = open(f"{REV}/{src}.html").read()
    for d, dn in DRAFTS:
        p = s
        if d == "d2":
            a = p.index("</section>", p.index('<section class="hero')) + 10; b = p.index('<section class="section cta-band')
            p = p[:a] + "\n" + {"unguided": d2_unguided, "guided": d2_guided, "customize": d2_customize}[key](p) + p[b:]
            if key == "customize":
                assert p.count('id="custom-form"') == 1 and p.count("<form") == s.count("<form")
        p = re.sub(r"<body", f'<body class="{d}"', p, count=1); assert p.count("<body class=") == 1
        p = p.replace('href="assets/css/styles.css"', 'href="assets/css/styles.css"', 1).replace("</head>", '<link rel="stylesheet" href="assets/css/drafts.css"></head>', 1)
        p = re.sub(r'<div class="review-bar".*?</div>', lambda m: bar(f"{d}-{key}"), p, count=1, flags=re.S)
        p = re.sub(r'(<title>)[^<]*', rf"\g<1>{dn.split(':')[0]}: {name}", p, count=1)
        p = re.sub(r'(<meta name="claude:search" content=")[^"]*', rf"\g<1>{dn} of the {name} page of a travel company's website, for leaving comments.", p, count=1)
        own = {t: k for k, t, _ in PAGES}
        def link(m):
            f, h = m.group(1), m.group(2) or ""
            return f'href="{d}-{own[f]}.html{h}"' if f in own else f'href="{SITE}{"" if f == "index" else f}{h}"'
        p = re.sub(r'href="([\w/-]+)\.html(#[^"]*)?"', link, p)
        open(f"{OUT}/{d}-{key}.html", "w").write(p)
        body = re.sub(r'<script type="application/ld\+json">.*?</script>|<meta property="og:[^>]*>|<meta name="twitter:[^>]*>', "", p, flags=re.S)
        used |= {u for u in re.findall(r"assets/[\w./-]+\.\w+", body) if "drafts.css" not in u}
for u in used:
    if os.path.isfile(f"{REV}/{u}"):
        os.makedirs(os.path.dirname(f"{OUT}/{u}"), exist_ok=True); shutil.copyfile(f"{REV}/{u}", f"{OUT}/{u}")
    else:
        print("missing", u)
shutil.copyfile(HERE + "/drafts.css", OUT + "/assets/css/drafts.css")
shutil.copyfile(REV + "/review.js", OUT + "/review.js")
open(OUT + "/.font", "w").write(re.search(r"<link[^>]*fonts\.googleapis\.com/css[^>]*>", open(REV + "/index.html").read())[0])
