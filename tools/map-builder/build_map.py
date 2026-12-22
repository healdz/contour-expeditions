#!/usr/bin/env python3
"""Build Contour Expeditions' own topo map for a trip area: vector tiles from OpenStreetMap, contour lines and
hill shading from the free Copernicus 30 m elevation model, our own fonts, and a style in the website's colours.

Output goes inside the app (shipped in the app itself, so the map works offline from the first launch;
it is NOT published on the website: app/ is excluded by _config.yml, and the owner wants the map app-only):
  app/assets/map/ContourMap.bundle/glyphs/<font>/<range>.pbf
  app/assets/map/ContourMap.bundle/<area>/tiles/{z}/{x}/{y}.pbf   vector tiles, zoom 8-14 (drawn sharp beyond 14)
  app/assets/map/ContourMap.bundle/<area>/dem/{z}/{x}/{y}.png     elevation for hill shading, zoom 8-12
  app/assets/map/ContourMap.bundle/<area>/style.json
The style's URLs start with {MAP}; the app swaps that for the folder's location on the phone
(app/src/lib/offlineMap.ts). For a browser preview pass --base-url http://127.0.0.1:8765/app/assets/map/ContourMap.bundle

Needs (Homebrew): osmium-tool, gdal, tippecanoe; Python packages: freetype-py, scipy, numpy, GDAL bindings.
Set-up and usage: see README.md in this folder.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)

import glyphs  # noqa: E402
import osm_layers  # noqa: E402
import sea  # noqa: E402
import style  # noqa: E402
import terrain  # noqa: E402

MAP_DIR = os.path.join(ROOT, "app", "assets", "map", "ContourMap.bundle")
PLACEHOLDER = "{MAP}"

# Trip areas: bbox is west, south, east, north. osm is the Geofabrik extract that covers it (or a list of extracts,
# joined together, where the area crosses a regional border).
AREAS = {
    "swiss-via-alpina": {
        "name": "Via Alpina, Bernese Oberland",
        "bbox": [7.50, 46.40, 8.10, 46.70],
        "osm": "https://download.geofabrik.de/europe/switzerland-latest.osm.pbf",
    },
    "dolomites-hut-to-hut": {
        "name": "Vajolet Towers, Catinaccio / Rosengarten",
        "bbox": [11.50, 46.36, 11.85, 46.56],
        "osm": "https://download.geofabrik.de/europe/italy/nord-est-latest.osm.pbf",
    },
    "picos-de-europa": {  # shared by the three Anillo de Picos loops
        "name": "Picos de Europa, Western and Central Massifs",
        "bbox": [-5.10, 43.11, -4.74, 43.32],
        "osm": ["https://download.geofabrik.de/europe/spain/asturias-latest.osm.pbf",
                "https://download.geofabrik.de/europe/spain/castilla-y-leon-latest.osm.pbf",
                "https://download.geofabrik.de/europe/spain/cantabria-latest.osm.pbf"],
    },
    "portugal-fishermens-trail": {  # shared by the three Fishermen's Trail walks (Porto Covo to Lagos)
        "name": "Fishermen's Trail, Alentejo and Algarve Coast",
        "bbox": [-9.03, 36.98, -8.64, 37.89],
        "osm": "https://download.geofabrik.de/europe/portugal-latest.osm.pbf",
    },
    "slovenia-julian-alps": {  # Triglav National Park: the Julian Alps treks from Lake Bohinj
        "name": "Julian Alps, Triglav National Park",
        "bbox": [13.70, 46.25, 13.95, 46.41],
        "osm": "https://download.geofabrik.de/europe/slovenia-latest.osm.pbf",
    },
}

APP_FONTS = os.path.join(ROOT, "app", "node_modules", "@expo-google-fonts")
FONTS = {
    "Inter Regular": "inter/400Regular/Inter_400Regular.ttf",
    "Inter Medium": "inter/500Medium/Inter_500Medium.ttf",
    "Inter SemiBold": "inter/600SemiBold/Inter_600SemiBold.ttf",
    "Inter Italic": "inter/400Regular_Italic/Inter_400Regular_Italic.ttf",
    "Oswald Medium": "oswald/500Medium/Oswald_500Medium.ttf",
    "Oswald SemiBold": "oswald/600SemiBold/Oswald_600SemiBold.ttf",
}
# Latin, Latin Extended, punctuation (– ’ …) and geometric shapes (▲).
GLYPH_RANGES = list(range(0, 8448, 256)) + [9472]


def run(*cmd):
    print("$", " ".join(cmd))
    subprocess.run(cmd, check=True)


def build(area_id, data_dir, base_url, skip_download=False):
    area = AREAS[area_id]
    bbox = area["bbox"]
    src = os.path.join(data_dir, "src")
    work = os.path.join(data_dir, area_id)
    layers_dir = os.path.join(work, "layers")
    out = os.path.join(MAP_DIR, area_id)
    os.makedirs(src, exist_ok=True)
    os.makedirs(layers_dir, exist_ok=True)

    # 1. OpenStreetMap: cut out the area and sort it into map layers.
    urls = [area["osm"]] if isinstance(area["osm"], str) else area["osm"]
    cut = os.path.join(work, "area.osm.pbf")
    cuts = []
    for i, url in enumerate(urls):
        pbf = os.path.join(src, os.path.basename(url))
        if not os.path.exists(pbf) and not skip_download:
            print("downloading", url)
            urllib.request.urlretrieve(url, pbf)
        cuts.append(cut if len(urls) == 1 else os.path.join(work, f"area-{i}.osm.pbf"))
        run("osmium", "extract", "-b", ",".join(map(str, bbox)), "-s", "smart", pbf, "-o", cuts[-1], "--overwrite")
    if len(cuts) > 1:
        run("osmium", "merge", *cuts, "-o", cut, "--overwrite")
    cfg = os.path.join(work, "export.json")
    with open(cfg, "w") as f:
        json.dump({"attributes": {"type": False, "id": False}, "linear_tags": True, "area_tags": True}, f)
    seq = os.path.join(work, "area.geojsonseq")
    run("osmium", "export", cut, "-f", "geojsonseq", "-c", cfg, "-o", seq, "--overwrite")
    print("OSM layers:", osm_layers.split(seq, layers_dir))
    print("sea pieces:", sea.sea(seq, bbox, layers_dir))

    # 2. Elevation: contours as a vector layer, plus elevation tiles for hill shading.
    dem = terrain.dem_vrt(terrain.fetch_dem(bbox, src), work)
    terrain.contours(dem, bbox, work)
    shutil.rmtree(os.path.join(out, "dem"), ignore_errors=True)
    print("elevation tiles:", terrain.dem_tiles(dem, bbox, os.path.join(out, "dem")))

    # 3. Vector tiles.
    tiles = os.path.join(out, "tiles")
    shutil.rmtree(tiles, ignore_errors=True)
    layer_args = [f"-L{os.path.splitext(f)[0]}:{os.path.join(layers_dir, f)}" for f in sorted(os.listdir(layers_dir))]
    run("tippecanoe", "-q", "-Z8", "-z14", "--output-to-directory", tiles, "--no-tile-compression",
        "--no-feature-limit", "--no-tile-size-limit", "--detect-shared-borders", "--simplification=2",
        "--clip-bounding-box", ",".join(map(str, bbox)), "--force", *layer_args)
    os.remove(os.path.join(tiles, "metadata.json"))

    # 4. Fonts (shared by every area).
    gl = os.path.join(MAP_DIR, "glyphs")
    for stack, rel in FONTS.items():
        glyphs.build(os.path.join(APP_FONTS, rel), stack, gl, GLYPH_RANGES)

    # 5. Style.
    with open(os.path.join(out, "style.json"), "w", encoding="utf-8") as f:
        json.dump(style.style(f"{base_url}/{area_id}", f"{base_url}/glyphs/{{fontstack}}/{{range}}.pbf",
                              bbox, f"Contour Expeditions: {area['name']}"), f, ensure_ascii=False, indent=1)
    size = sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(out) for f in fs)
    print(f"done: {out} ({size / 1e6:.1f} MB)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("area", choices=sorted(AREAS))
    ap.add_argument("--data", default=os.path.expanduser("~/contour-maps-data"), help="downloads and working files")
    ap.add_argument("--base-url", default=PLACEHOLDER, help="where the map folder is served; default {MAP} (filled in by the app)")
    a = ap.parse_args()
    build(a.area, a.data, a.base_url.rstrip("/"))
