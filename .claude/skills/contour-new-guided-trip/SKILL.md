---
name: contour-new-guided-trip
description: Add a new guided trip (partner-guided trek, climb or multisport trip) to the Contour Expeditions website, from intake questions through build, screenshots and publishing.
---

# New guided trip for Contour Expeditions

Use this when Zane wants a new **guided** trip on contour-expeditions.com: a trek, climb or multisport trip where experienced local partner guides lead the group on scheduled departures. For self-guided hut-to-hut trips, use `contour-new-unguided-trip` instead.

Before anything else, read `CLAUDE.md` in the repo (healdz/contour-expeditions). It wins over this skill where they differ. Pull first: `git pull --rebase origin main`.

## 1. Gather what's needed (one message, then start)

Ask Zane for whatever is missing in a single short list, and start building with placeholders for the rest. Never stall waiting.

Must have:
- Destination and route (start/end town, key camps, passes or summits), and roughly how many days
- Whether there are several versions (e.g. 5/8/14 days, or two peaks plus a combined trip). Up to three versions go on one page with a picker.
- Price per person and deposit for each version (placeholders are fine; say so on the page by leaving `price_confirmed` off)

Nice to have (placeholders otherwise):
- Departure dates and places left, max group size, guide-to-client ratio
- An optional add-on (e.g. acclimatization days): name, days, price, what it includes
- Photos: which files in `~/Desktop/Contour Expeditions Trip Sheets/` (or uploads)
- Difficulty 1–5 and any fitness notes
- A partner's published route notes or schedule to work from

If Zane shares a partner's itinerary or schedule: use only facts (dates, places left, geography). **Never name, link to or reuse names, guides, pricing or wording from the partner.** Write all copy fresh.

## 2. Write the trip in `tools/site-builder/trips.py`

Add a dict to `TRIPS` with `"type": "guided"`. Copy the shape of the closest existing guided trip:
- Single version: `dolomites-multisport` (simplest).
- Several versions with an add-on: `ecuador-mountaineering` (picker wording set in the dict) or `peru-huayhuash`.

Required top-level fields: `slug`, `type`, `name`, `subtitle`, `nav`, `navsub`, `coords`, `max_elev`, `duration`, `group`, `difficulty`, `start_end`, `accommodation`, `activities`, `price`, `deposit`, `card`, `overview`, `itinerary` (or `variants`), `included`, `excluded`, `why` (three items), `dates`, `route` (`[lat, lng, "label"]` points, approximate is fine), `fitness`.
- No photo yet: add `"colors": (sky, mist, ground)` and the build makes a placeholder SVG. With photos: `image`, `thumb`, `alt`, optional `hero_pos`, `photos`, `gallery`.
- Versions: `picker` (`title`, `eyebrow`, `noun`, `intro`, `default`), and `variants`, each with `key`, `alias`, `value` (`<slug>-<key>`), `label`, `name`, `head`, `blurb`, `tags`, `duration`, `difficulty`, `max_elev`, `start_end`, `accommodation`, `activities`, `price`, `deposit`, `nights`, `short`, `route` (labels from the top-level `route`), `itinerary`, `included`, `excluded`, `departures`, `fitness`. Add `addon: True` per version if the trip has an `addon` dict. Also set `included_faq`, `extra_faqs` ("Which version should I choose?" etc.) and top-level `fitness` that points to each version.
- `departures` are `(ISO date, places left)` lists; build them with `_dep()` at the top of `trips.py`. They feed the calendar. The Dates & Prices table shows booking options, not dates.
- Set `max_group` if it's not the default.

Copy rules (owner):
- Contour has **no guides of its own**: say "experienced local partner guides". Never "our guides", "Contour trip leader" or certifications (IFMGA etc.) unless Zane confirms them.
- Use "approx." not "about". No reply-time promises. No links to hut or partner websites.
- Half board always reads "half board (breakfast and dinner)".

## 3. Wire it into the site

- New trips appear in the nav, listing page, footer, reserve and contact selects automatically.
- To feature it on the home page, add it to `FEATURED` in `build.py` (ask Zane first, since six cards fit).
- If you changed `styles.css` or `main.js`, raise `VER` in `build.py`.
- Photos: resize with Pillow (or `sips` on the Mac) to approx. 1920px for heroes and 1100–1400px for cards, JPEG quality 68–72, saved in `assets/img/photos/` as `<slug>.jpg`, `<slug>-card.jpg`, `<slug>-<suffix>.jpg`.

## 4. Build and check

1. `python3 -I tools/site-builder/build.py .` from the repo root (edit `trips.py`/`build.py`, never the generated HTML).
2. Preview: `python3 -I tools/site-builder/serve.py . 8765`, open `http://127.0.0.1:8765/trips/<slug>`.
3. Screenshot desktop (1440 wide) and phone (500 wide; 390 with Playwright) of the trip page, each version via `#<key>`, the guided listing page and `/reserve?trip=<slug>`. Check the picker, map, calendar, dates table and reserve select.
4. Grep the generated page for banned words: `our guides`, `trip leader`, `about ` (where "approx." belongs), any partner name, any hut or partner URL.

## 5. Publish and record

1. Update `CLAUDE.md`: add a row to the Trips table and a short "<Trip> versions" section (keys, select values, what's placeholder, sources).
2. Commit with author `Zane <zheald@amplify.com>` and the required co-author line, push to `main` (or the session's branch and a PR, if the session requires one). It deploys in about a minute.
3. Confirm it's live through `https://r.jina.ai/https://contour-expeditions.com/trips/<slug>` with header `X-No-Cache: true`.
4. Tell Zane in plain language what's live, which parts are placeholders, and the short list of things still needed from them (real prices, dates, photos).

Optional follow-ups to offer once: a client trip sheet and GPX (`tools/trip-sheets/`, copy outputs to `tools/trip-sheets/output/` and the project folder), and online payments (`payments.py`, test mode first).
