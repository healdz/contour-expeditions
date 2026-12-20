---
name: contour-new-unguided-trip
description: Add a new unguided (self-guided, hut-to-hut or refuge-to-refuge) trip to the Contour Expeditions website, including a live hut availability calendar, from intake through build, screenshots and publishing.
---

# New unguided trip for Contour Expeditions

Use this when Zane wants a new **unguided** (self-guided) trip on contour-expeditions.com: Contour books the huts or lodgings and supplies route notes, GPX and a support line, and guests walk on their own on a flexible start date. For partner-guided trips with scheduled departures, use `contour-new-guided-trip` instead.

Before anything else, read `CLAUDE.md` in the repo (healdz/contour-expeditions). It wins over this skill where they differ. Pull first: `git pull --rebase origin main`.

## 1. Gather what's needed (one message, then start)

Ask Zane for whatever is missing in a single short list, and start building with placeholders for the rest. Never stall waiting.

Must have:
- Region and route: start/finish, each night's hut, refuge or guesthouse in order
- Whether there are several versions (e.g. 3-day taste, classic, grand loop). Up to three versions go on one page with a picker.
- Price per person and deposit for each version (placeholders are fine)

Nice to have (placeholders otherwise):
- Season (when the huts are open)
- Photos: which files in `~/Desktop/Contour Expeditions Trip Sheets/` (or uploads)
- Difficulty 1–5 and fitness notes
- Whether the huts have an online booking system (for the live calendar)

Research the route yourself (day distances, ascent, times, hut altitudes) from the web and OpenStreetMap, and write "approx." on every figure.

## 2. Write the trip in `tools/site-builder/trips.py`

Add a dict to `TRIPS` with `"type": "unguided"`. Copy the closest existing trip:
- Single version with a live hut calendar: `swiss-via-alpina`.
- Several versions with live calendars: `picos-de-europa` (newest) or `dolomites-hut-to-hut`.

Required top-level fields: `slug`, `type`, `name`, `subtitle`, `nav`, `navsub`, `coords`, `max_elev`, `duration`, `group` (usually "Your Group (2–6 recommended)"), `difficulty`, `start_end`, `accommodation`, `activities`, `price`, `deposit`, `card`, `overview`, `itinerary` (or `variants`), `included`, `excluded`, `why` (three items), `dates`, `route` (`[lat, lng, "label"]`), `fitness`.
- No photo yet: add `"colors": (sky, mist, ground)` for a placeholder. With photos: `image`, `thumb`, `alt`, `photos`, `gallery`.
- Versions: `picker` (`title`, `eyebrow`, `noun` e.g. "Loop", `intro`, `default`) and `variants`, each with `key`, `alias`, `value` (`<slug>-<key>`), `label`, `name`, `head`, `blurb`, `tags`, `duration`, `difficulty`, `max_elev`, `start_end`, `accommodation`, `activities`, `price`, `deposit`, `nights`, `short`, `availability`, `dates` (flexible-start row plus a next-season waitlist row), `route` (labels from the top-level `route`), `itinerary`, `included`, `excluded`, `fitness`. Versions that aren't ready get `dates` with a waitlist row and no `availability` ("coming soon").
- Standard included list: all nights booked, half board (breakfast and dinner) where it applies, route notes and GPX files, offline map set-up and video briefing, packing list and hut etiquette guide, 24/7 emergency support line. Standard excluded: a guide, travel to the start, lunches and drinks, travel insurance with mountain rescue cover.
- Add an FAQ "What does half board mean?" whenever huts are half board.
- To list it near the top of the unguided page, add the slug to `_UNGUIDED_FIRST` in `build.py`.

Copy rules (owner):
- **Never link to hut or refuge websites, or hut-reservation.org, anywhere on the site.** Hut details live only in the app and trip sheets.
- Use "approx." not "about". No reply-time promises. Don't say "our guides".
- Only `price_confirmed: True` when Zane confirms the price.

## 3. Live hut calendar

Each version's `availability` is `{"data": "/assets/data/huts/<value>.json", "nights": N, "short": "...", "season": "..."}`.
- Find out whether the huts publish availability: hut-reservation.org (Swiss/Austrian huts, see `tools/hut_availability.py`), care4uhotel booking tables (`tools/dolomites_availability.py`), reservarefugios.com (`tools/picos_availability.py`), or another public feed. Allowed hosts may need adding to the environment's network list; ask Zane if a host is refused.
- Write `tools/<region>_availability.py OUT_DIR` in the same JSON format (start date -> per night: free beds, `null` = not bookable yet or "we confirm it when you book", `-1` = full or closed). Nights with no public booking (guesthouses, huts without a table) are `null`. A start date is available only when every hut has enough beds on consecutive nights. Keep the last file if the feed fails.
- Add a step to `.github/workflows/hut-availability.yml` and commit a first JSON file so the calendar works immediately.
- If no hut has a public feed, give the version `"season_window": ["2027-06-15", "2027-09-30"]` (and optionally `huts`: `[{"name": ...}]`) and let the build write an "all available in season" file, or use waitlist `dates` only.

## 4. Build and check

1. `python3 -I tools/site-builder/build.py .` from the repo root (edit `trips.py`/`build.py`, never the generated HTML). Raise `VER` if `styles.css` or `main.js` changed.
2. Preview: `python3 -I tools/site-builder/serve.py . 8765`, open `http://127.0.0.1:8765/trips/<slug>`.
3. Screenshot desktop (1440 wide) and phone (500 wide; 390 with Playwright): the trip page, each version via `#<key>`, the calendar with a group size picked, the unguided listing page, and `/reserve?trip=<slug>` with the date pop-up open.
4. Grep the generated pages for any hut or refuge URL, "our guides", and "about " where "approx." belongs.

## 5. Publish and record

1. Update `CLAUDE.md`: a row in the Trips table and a short "<Trip> versions" section (keys, select values, availability source and hut ids, placeholders).
2. Commit with author `Zane <zheald@amplify.com>` and the required co-author line, push to `main` (or the session's branch and a PR, if the session requires one). It deploys in about a minute.
3. Confirm it's live through `https://r.jina.ai/https://contour-expeditions.com/trips/<slug>` with header `X-No-Cache: true`.
4. Tell Zane in plain language what's live, what's placeholder, and the short list still needed from them.

Optional follow-ups to offer once: a booking sheet for the huts (Claude Doc), a client trip sheet with day maps and a GPX/KML file (`tools/trip-sheets/`, outputs copied to `tools/trip-sheets/output/` and the project folder), the app's bookings data, and online payments (`payments.py`, test mode first).
