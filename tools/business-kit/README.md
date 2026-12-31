# Business cards and letterhead (2026-12-30)
- `cards.py CONTACT.json OUT`: three card designs (A trip maps, one back per trip, B ridgelines, C centered) and five newer white sides (D) as print-ready PDFs, for MOO (3.66 x 2.16 in) and for printers that want 1/8 in bleed (3.75 x 2.25 in), plus pictures.
- `letterhead.py CONTACT.json OUT`: blank letterhead and a fill-in letter as Word files. Google Drive turns them into Google Docs when uploaded.
- `CONTACT.json` and the finished files are in the project folder, `business/cards and letterhead/`, not in this public repo. The Google Docs are in Drive: Contour Expeditions Trip Sheets > Contour Letterhead and Business Cards.
- Needs Oswald (`Oswald.ttf` in `FONTS`, default `/tmp/fonts`, from github.com/google/fonts), Inter, `python-docx`, and `tools/merch/build/topo.json` (`tools/merch/topo.py`). The first run makes `maps.json` in approx. 1 minute.
- Never put the street address on either one: it's a home address.
