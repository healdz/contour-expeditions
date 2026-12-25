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
import pack  # noqa: E402
import terrain  # noqa: E402

MAP_DIR = os.path.join(ROOT, "app", "assets", "map", "ContourMap.bundle")
PLACEHOLDER = "{MAP}"
FILES_PLACEHOLDER = "{MAPFILES}"  # the app's folder of downloaded map files
# The name of the set of map files: the branch of this repo that holds them (an orphan branch with only the .pmtiles
# files, served by raw.githubusercontent.com). Use a new name when the files change, so phones that already have the
# old files notice the change and fetch the new ones; then delete the old branch.
RELEASE = "maps-2026-12-25"

# Trip areas: bbox is west, south, east, north. Since 2026-12-25 (owner) each box reaches 15 miles (approx. 24 km)
# past the furthest point of every route in the area, on every side. osm is the Geofabrik extract that covers it (or a list of extracts,
# joined together, where the area crosses a regional border).
AREAS = {
    "swiss-via-alpina": {
        "name": "Via Alpina, Bernese Oberland",
        "bbox": [7.36, 46.28, 8.22, 46.82],
        "osm": "https://download.geofabrik.de/europe/switzerland-latest.osm.pbf",
    },
    "dolomites-hut-to-hut": {
        "name": "Vajolet Towers, Catinaccio / Rosengarten",
        "bbox": [11.30, 46.20, 12.02, 46.70],
        "osm": "https://download.geofabrik.de/europe/italy/nord-est-latest.osm.pbf",
    },
    "picos-de-europa": {  # shared by the three Anillo de Picos loops
        "name": "Picos de Europa, Western and Central Massifs",
        "bbox": [-5.31, 42.93, -4.49, 43.50],
        "osm": ["https://download.geofabrik.de/europe/spain/asturias-latest.osm.pbf",
                "https://download.geofabrik.de/europe/spain/castilla-y-leon-latest.osm.pbf",
                "https://download.geofabrik.de/europe/spain/cantabria-latest.osm.pbf"],
    },
    "portugal-fishermens-trail": {  # shared by the three Fishermen's Trail walks (Porto Covo to Lagos)
        "name": "Fishermen's Trail, Alentejo and Algarve Coast",
        "bbox": [-9.27, 36.79, -8.39, 38.07],
        "osm": "https://download.geofabrik.de/europe/portugal-latest.osm.pbf",
    },
    "slovenia-julian-alps": {  # Triglav National Park: the Julian Alps treks from Lake Bohinj
        "name": "Julian Alps, Triglav National Park",
        "bbox": [13.45, 46.06, 14.21, 46.60],
        # The 15-mile border reaches into Italy and Austria. The extracts are from different days, so after the merge
        # keep only the newest copy of border objects (osmium time-filter), as was done for the 2026-12-25 build.
        "osm": ["https://download.geofabrik.de/europe/slovenia-latest.osm.pbf",
                "https://download.geofabrik.de/europe/italy/nord-est-latest.osm.pbf",
                "https://download.geofabrik.de/europe/austria-latest.osm.pbf"],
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


def build(area_id, data_dir, base_url, files_url, skip_download=False):
    area = AREAS[area_id]
    bbox = area["bbox"]
    src = os.path.join(data_dir, "src")
    work = os.path.join(data_dir, area_id)
    layers_dir = os.path.join(work, "layers")
    out = os.path.join(MAP_DIR, area_id)  # only style.json stays in the app; the tiles are downloaded (pack.py)
    tiles_dir = os.path.join(work, "tiles")
    dem_dir = os.path.join(work, "dem")
    packs = os.path.join(data_dir, "packs")
    os.makedirs(packs, exist_ok=True)
    os.makedirs(out, exist_ok=True)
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
    shutil.rmtree(dem_dir, ignore_errors=True)
    print("elevation tiles:", terrain.dem_tiles(dem, bbox, dem_dir))

    # 3. Vector tiles.
    tiles = tiles_dir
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

    # 5. One download file each for the vector and elevation tiles, and the list of files the app reads.
    files = []
    for fname, folder, ext, vector in ((f"{area_id}.pmtiles", tiles, ".pbf", True), (f"{area_id}-dem.pmtiles", dem_dir, ".png", False)):
        n, size = pack.pack(folder, ext, os.path.join(packs, fname), bbox, area["name"], vector)
        print(f"packed {fname}: {n} tiles, {size / 1e6:.1f} MB")
        files.append({"name": fname, "bytes": size})
    manifest_path = os.path.join(MAP_DIR, "..", "maps.json")
    manifest = json.load(open(manifest_path)) if os.path.exists(manifest_path) else {"release": RELEASE, "areas": {}}
    manifest["release"] = RELEASE
    manifest["areas"][area_id] = {"name": area["name"], "bbox": bbox, "files": files}
    with open(manifest_path, "w") as f:
        json.dump(manifest, f, indent=1, ensure_ascii=False)
        f.write("\n")

    # 6. Style (in the app): glyphs from the app itself ({MAP}), tiles from the downloaded files ({MAPFILES}).
    for old in ("tiles", "dem"):  # tiles from before 2026-12-25, when the maps were built into the app
        shutil.rmtree(os.path.join(out, old), ignore_errors=True)
    with open(os.path.join(out, "style.json"), "w", encoding="utf-8") as f:
        json.dump(style.style(f"{files_url}/{area_id}", f"{base_url}/glyphs/{{fontstack}}/{{range}}.pbf",
                              bbox, f"Contour Expeditions: {area['name']}"), f, ensure_ascii=False, indent=1)
    total = sum(x["bytes"] for x in files)
    print(f"done: {packs}/{area_id}*.pmtiles ({total / 1e6:.1f} MB to download); push them to the branch {RELEASE} (see README.md)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("area", choices=sorted(AREAS))
    ap.add_argument("--data", default=os.path.expanduser("~/contour-maps-data"), help="downloads and working files")
    ap.add_argument("--base-url", default=PLACEHOLDER, help="where the map folder is served; default {MAP} (filled in by the app)")
    ap.add_argument("--files-url", default="pmtiles://" + FILES_PLACEHOLDER,
                    help="where the .pmtiles files are; default pmtiles://{MAPFILES} (filled in by the app)")
    a = ap.parse_args()
    build(a.area, a.data, a.base_url.rstrip("/"), a.files_url.rstrip("/"))
