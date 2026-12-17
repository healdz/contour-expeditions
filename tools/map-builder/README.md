# Contour Expeditions map builder

Builds our own topo map for a trip area, with no map company involved:
- **Map detail** from OpenStreetMap (Geofabrik extracts): trails with SAC grades, huts, peaks, passes, water, glaciers, scree, forest, villages, rail and lifts.
- **Contours and hill shading** from Copernicus GLO-30, the free worldwide 30 m elevation model.
- **Fonts** Oswald and Inter (from the app's node_modules), turned into MapLibre glyph files.
- **Style** in the website's palette (`style.py`).

Output goes to `assets/map/<area>/` (vector tiles, elevation tiles, style.json) and `assets/map/glyphs/`, served by GitHub Pages and saved to phones by the app for offline use. Approx. 35 MB for the Via Alpina area.

## Set up once (Mac)
```
brew install osmium-tool gdal tippecanoe
/opt/homebrew/bin/python3 -m venv --system-site-packages ~/contour-maps-data/.venv   # keeps Homebrew's GDAL bindings and numpy
~/contour-maps-data/.venv/bin/pip install freetype-py scipy
```
`app/node_modules` must exist (`cd app && npm install`) for the fonts.

## Build an area
```
GDAL_PAM_ENABLED=NO ~/contour-maps-data/.venv/bin/python tools/map-builder/build_map.py swiss-via-alpina
```
Add `--base-url http://127.0.0.1:8765` to test locally (the style then points at a local server). Downloads and working files go to `~/contour-maps-data`.

To add a trip area, add it to `AREAS` in `build_map.py` (bbox and the Geofabrik extract that covers it).

Credit required on the map: "© OpenStreetMap contributors" (in the style's attribution).
