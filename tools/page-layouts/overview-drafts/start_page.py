"""The start page of the drafts: python3 -I start_page.py OUT (after shots.js has filled OUT/shots)."""
import os, sys
OUT = sys.argv[1]
from PIL import Image
size = lambda f: Image.open(f"{OUT}/shots/{f}.jpg").size
font = open(OUT + "/.font").read(); os.remove(OUT + "/.font")
P = [("unguided", "Unguided Adventures",
      ["What to Expect goes straight to the two lists of what we do and what you do. The three numbered boxes go, because the lists cover the same points.",
       "The app section is about a third of its length. It keeps the text, the video and the list of what the app does. The three phone pictures and the large Vajolet map go.",
       "On a phone, the six trips become a short list with small photos."]),
     ("guided", "Guided Expeditions",
      ["What to Expect and What's Included become one section, because both covered the guide, the transport and the places to stay.",
       "The limit of 10 guests moves into the opening text. The row of three photos goes, because the same trips are pictured just below.",
       "On a phone, the six trips become a short list with small photos."]),
     ("customize", "Customize Your Adventure",
      ["The form sits at the top on the right, with the explanation beside it. Now it comes after three other sections.",
       "The introduction is shorter, and How We Can Help becomes four short lines under the steps.",
       "The gondola photo goes, because it's the same one as at the top of the Guided page.",
       "On a phone, the order is a short introduction, the form, then the steps."])]
V = [("now", "Now"), ("d1", "Draft 1: Less Blank Space"), ("d2", "Draft 2: New Structure")]
opts = '<option value="index" selected>Compare the drafts</option>' + "".join(f'<option value="{d}-{k}">Draft {d[1]}: {n}</option>' for d in ("d1", "d2") for k, n, _ in P)
h = f'''<!DOCTYPE html>
<html lang="en" data-review-root=""><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Shorter overview pages: two drafts</title>
<meta name="claude:search" content="Two drafts of shorter Unguided, Guided and Customize pages for a travel company website, compared with the pages as they are now. The owner leaves comments on it.">
{font}<link rel="stylesheet" href="assets/css/styles.css"><script src="review.js"></script>
<style>.review-bar{{display:flex;flex-wrap:wrap;align-items:center;gap:4px 16px;padding:8px 16px;background:#3e5c4d;color:#fff;font:14px/1.4 Inter,system-ui,sans-serif}}.review-bar label{{display:flex;align-items:center;gap:8px;margin:0;color:#fff}}.review-bar select{{font:16px Inter,system-ui,sans-serif;min-height:40px;max-width:60vw;padding:0 8px;border:0;border-radius:4px;background:#fff;color:#1f2326}}
.pv{{padding:2rem 0 3rem}}.pv h1{{font-size:clamp(2rem,5vw,3rem)}}.pv section{{margin-top:2.75rem}}.pv ul{{margin:.5rem 0 0;padding-left:1.2rem;max-width:75ch}}.pv li{{margin:.3rem 0}}.pv h3{{margin:1.5rem 0 .75rem}}.pv figure{{margin:0;min-width:0}}.pv figcaption{{margin-bottom:.5rem;font-weight:600;line-height:1.4}}.pv figcaption span{{display:block;font-weight:400;color:var(--slate);font-size:.9rem}}
.pv figure img{{display:block;width:100%;height:auto;border:1px solid var(--rule);border-radius:4px}}.pv .three{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:1.25rem;align-items:start}}.pv .phone3{{max-width:760px}}.pv .btns{{display:flex;flex-wrap:wrap;gap:.75rem;margin:1rem 0 0}}
@media(max-width:640px){{.pv .three{{gap:.6rem}}.pv figcaption{{font-size:.8rem}}.pv figcaption span{{font-size:.75rem}}}}</style></head>
<body><div class="review-bar" data-uncommentable><label for="review-page">Page <select id="review-page">{opts}</select></label><span>Draft: not on the website.</span><a id="review-go" href="index.html" hidden></a></div>
<main class="container pv"><h1>Shorter Pages: Two Drafts</h1>
<p class="lead">Draft 1 keeps all the text and pictures in the same order, and roughly halves the blank space between sections. Draft 2 also removes what is said twice and puts related parts side by side. I recommend Draft 2 for all three pages.</p>
<p>Open a draft to try it, on your computer or your phone. You can leave comments on the drafts and on this page. You can also pick a different draft for each page.</p>'''
for k, n, why in P:
    base = {w: size(f"{k}-now-{w}")[1] for w in (1280, 390)}
    def fig(v, t, w):
        W, H = size(f"{k}-{v}-{w}"); less = round(100 - 100 * H / base[w])
        note = "As it is on the website" if v == "now" else f"{less}% shorter"
        return f'<figure><figcaption>{t}<span>{note}</span></figcaption><img src="shots/{k}-{v}-{w}.jpg" width="{W}" height="{H}" alt="{n}, {t}, {"on a computer" if w == 1280 else "on a phone"}" loading="lazy"></figure>'
    print(k, [(v, w, round(100 - 100 * size(f"{k}-{v}-{w}")[1] / base[w])) for v in ("d1", "d2") for w in (1280, 390)])
    h += f'''<section><h2>{n}</h2><p><strong>What changes in Draft 2:</strong></p><ul>{"".join(f"<li>{x}</li>" for x in why)}</ul>
<p class="btns"><a class="btn btn-outline" href="d1-{k}.html">Open Draft 1 →</a><a class="btn" href="d2-{k}.html">Open Draft 2 →</a></p>
<h3>On a Computer</h3><div class="three">{"".join(fig(v, t, 1280) for v, t in V)}</div><h3>On a Phone</h3><div class="three phone3">{"".join(fig(v, t, 390) for v, t in V)}</div></section>'''
open(OUT + "/index.html", "w").write(h + "</main></body></html>")
