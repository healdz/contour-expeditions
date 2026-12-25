# Contour Expeditions map builder

Builds our own topo map for a trip area, with no map company involved:
- **Map detail** from OpenStreetMap (Geofabrik extracts): trails with SAC grades, huts, peaks, passes, water, glaciers, scree, forest, villages, rail and lifts.
- **Contours and hill shading** from Copernicus GLO-30, the free worldwide 30 m elevation model.
- **Fonts** Oswald and Inter (from the app's node_modules), turned into MapLibre glyph files.
- **Style** in the website's palette (`style.py`).

**Since 2026-12-25 (owner) each map reaches 15 miles (approx. 24 km) past every route in its area, and each guest downloads only their own trip's map** when they add their trip code (too big to build every map into the app). The build writes:
- `~/contour-maps-data/packs/<area>.pmtiles` (vector tiles, gzip) and `<area>-dem.pmtiles` (elevation tiles), made by `pack.py`. These are the downloads.
- `app/assets/map/maps.json`: the release tag and, per area, its box and the file names and exact sizes. The app checks downloads against these sizes.
- `app/assets/map/ContourMap.bundle/<area>/style.json` and `.../glyphs/`: these stay in the app (config plugin `app/plugins/withMapBundle.js`). In a style, `{MAP}` is the app's bundle (fonts) and `{MAPFILES}` the phone's folder of downloaded files (`pmtiles://file:///...`).

The files are attached to a **GitHub release** of this repo, tag `RELEASE` in `build_map.py` (e.g. `maps-2026-12-25`); the app fetches `https://github.com/healdz/contour-expeditions/releases/download/<tag>/<file>`. When any map changes, use a new tag (in `build_map.py`; the build writes it into `maps.json`) and upload every area's files to it, so phones fetch the new files and tidy away the old ones. Anyone with the link can download the files, but they are not linked from the website (owner, 2026-12-17: keep the map app-only).

## Set up once (Mac)
```
brew install osmium-tool gdal tippecanoe
/opt/homebrew/bin/python3 -m venv --system-site-packages ~/contour-maps-data/.venv   # keeps Homebrew's GDAL bindings and numpy
~/contour-maps-data/.venv/bin/pip install freetype-py scipy pmtiles
```
`app/node_modules` must exist (`cd app && npm install`) for the fonts.

## Build an area
```
GDAL_PAM_ENABLED=NO ~/contour-maps-data/.venv/bin/python tools/map-builder/build_map.py swiss-via-alpina
```
To preview in a browser, serve a folder with `maplibre-gl` and `pmtiles` (npm) and links to `app/assets/map/ContourMap.bundle` and `~/contour-maps-data/packs`, from a server that answers byte-range requests (`npx http-server`; Python's `http.server` doesn't), and replace `{MAP}` and `{MAPFILES}` in a copy of the style. Downloads and working files go to `~/contour-maps-data`.

To add a trip area, add it to `AREAS` in `build_map.py` (bbox and the Geofabrik extract that covers it).

Credit required on the map: "© OpenStreetMap contributors" (in the style's attribution).
