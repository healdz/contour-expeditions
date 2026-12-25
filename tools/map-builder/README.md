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

The files live on their own **orphan branch** of this repo, named like `RELEASE` in `build_map.py` (e.g. `maps-2026-12-25`), holding only the `.pmtiles` files (each must stay under GitHub's 100 MB file limit). The app fetches `https://raw.githubusercontent.com/healdz/contour-expeditions/<branch>/<file>`. (A GitHub release would be tidier, but Claude's cloud sessions can't create releases.) When any map changes, use a new name (in `build_map.py`; the build writes it into `maps.json`), push every area's files to a new orphan branch, and delete the old branch once the app that uses it is gone. Anyone with the link can download the files, but they are not linked from the website (owner, 2026-12-17: keep the map app-only). Normal work pulls `main` only (`git pull --rebase origin main`), so the map branch isn't downloaded; a fresh `git clone` fetches it too (use `--single-branch` to skip it).

**tippecanoe 2.5 or newer is needed.** Ubuntu's 2.49 package quietly drops most features from each tile (2026-12-25); build it from github.com/felt/tippecanoe instead (`make`, approx. 2 minutes).

**In the cloud (2026-12-25):** Geofabrik refuses the cloud's connection, so the Mac cut each area (`osmium extract -b <bbox> -s smart`, merged where an area spans several extracts) and pushed the cuts to branch `map-sources-2026-12-25` (`tools/map-builder/osm-cuts/`); the cloud built from those with `build()` and `skip_download=True` (apt: `gdal-bin python3-gdal python3-scipy python3-freetype`, pip: `pmtiles`, Python 3.12 for the GDAL bindings).

## Build an area
```
GDAL_PAM_ENABLED=NO ~/contour-maps-data/.venv/bin/python tools/map-builder/build_map.py swiss-via-alpina
```
To preview in a browser, serve a folder with `maplibre-gl` and `pmtiles` (npm) and links to `app/assets/map/ContourMap.bundle` and `~/contour-maps-data/packs`, from a server that answers byte-range requests (`npx http-server`; Python's `http.server` doesn't), and replace `{MAP}` and `{MAPFILES}` in a copy of the style. Downloads and working files go to `~/contour-maps-data`.

To add a trip area, add it to `AREAS` in `build_map.py` (bbox and the Geofabrik extract that covers it).

Credit required on the map: "© OpenStreetMap contributors" (in the style's attribution).
