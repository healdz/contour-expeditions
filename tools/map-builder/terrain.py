"""Elevation for the map: contour lines (vector) and hill-shading data (Terrarium-encoded raster-dem tiles).

Source: Copernicus GLO-30, a free global 30 m elevation model (© DLR/Airbus, provided under COPERNICUS by the EU and ESA).
"""
import json
import math
import os
import subprocess
import urllib.error
import urllib.request

import numpy as np
from osgeo import gdal

gdal.UseExceptions()

COP30 = "https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_{ns}{lat:02d}_00_{ew}{lon:03d}_00_DEM/Copernicus_DSM_COG_10_{ns}{lat:02d}_00_{ew}{lon:03d}_00_DEM.tif"
R = 6378137.0


def fetch_dem(bbox, src_dir):
    """Download the 1x1 degree Copernicus tiles covering bbox (w, s, e, n); return their paths."""
    w, s, e, n = bbox
    paths = []
    for lat in range(math.floor(s), math.ceil(n)):
        for lon in range(math.floor(w), math.ceil(e)):
            ns, ew = ("N" if lat >= 0 else "S"), ("E" if lon >= 0 else "W")
            out = os.path.join(src_dir, f"cop30_{ns}{abs(lat):02d}_{ew}{abs(lon):03d}.tif")
            if not os.path.exists(out):
                url = COP30.format(ns=ns, lat=abs(lat), ew=ew, lon=abs(lon))
                print("downloading", url)
                try:
                    urllib.request.urlretrieve(url, out)
                except urllib.error.HTTPError as err:
                    if err.code != 404:
                        raise
                    print("  no such tile: open sea, counted as 0 m")
                    continue
            paths.append(out)
    return paths


def dem_vrt(paths, work):
    vrt = os.path.join(work, "dem.vrt")
    gdal.BuildVRT(vrt, paths)
    return vrt


def contours(dem, bbox, work, interval=20, index=100):
    """Contour lines every `interval` m from a smoothed, upsampled copy of the DEM (smoother lines than raw 30 m)."""
    w, s, e, n = bbox
    fine = os.path.join(work, "dem_fine.tif")
    lat_m = 111320 * math.cos(math.radians((s + n) / 2))
    gdal.Warp(fine, dem, outputBounds=(w, s, e, n), xRes=10 / lat_m, yRes=10 / 110540, resampleAlg="cubicspline",
              dstSRS="EPSG:4326", creationOptions=["COMPRESS=DEFLATE", "TILED=YES"])
    raw = os.path.join(work, "contours.geojson")
    if os.path.exists(raw):
        os.remove(raw)
    subprocess.run(["gdal_contour", "-q", "-a", "ele", "-i", str(interval), "-f", "GeoJSON", fine, raw], check=True)
    out = os.path.join(work, "layers", "contour.geojsonseq")
    with open(raw, encoding="utf-8") as f, open(out, "w", encoding="utf-8") as o:
        for feat in json.load(f)["features"]:
            ele = int(round(feat["properties"]["ele"]))
            if ele <= 0:
                continue
            idx = ele % index == 0
            o.write(json.dumps({"type": "Feature", "geometry": feat["geometry"],
                                "properties": {"ele": ele, **({"idx": True} if idx else {})},
                                "tippecanoe": {"minzoom": 10 if idx else 12}}) + "\n")
    return out


def tile_bounds(z, x, y):
    size = 2 * math.pi * R / 2 ** z
    minx = -math.pi * R + x * size
    maxy = math.pi * R - y * size
    return minx, maxy - size, minx + size, maxy


def lonlat_to_tile(lon, lat, z):
    n = 2 ** z
    x = int((lon + 180) / 360 * n)
    y = int((1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n)
    return x, y


def dem_tiles(dem, bbox, out_dir, zooms=range(8, 13), size=512):
    """Terrarium-encoded elevation tiles for MapLibre's hillshade layer (and 3D terrain later)."""
    w, s, e, n = bbox
    count = 0
    for z in zooms:
        x0, y0 = lonlat_to_tile(w, n, z)
        x1, y1 = lonlat_to_tile(e, s, z)
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                minx, miny, maxx, maxy = tile_bounds(z, x, y)
                ds = gdal.Warp("", dem, format="MEM", outputBounds=(minx, miny, maxx, maxy), width=size, height=size,
                               dstSRS="EPSG:3857", resampleAlg="cubicspline", dstNodata=-32768)
                ele = ds.GetRasterBand(1).ReadAsArray().astype(np.float64)
                ele[ele < -1000] = 0
                v = np.round(ele) + 32768  # whole metres: the blue channel stays 0, so the PNGs compress far better
                rgb = np.stack([np.floor(v / 256), v % 256, np.zeros_like(v)]).astype(np.uint8)
                mem = gdal.GetDriverByName("MEM").Create("", size, size, 3, gdal.GDT_Byte)
                for i in range(3):
                    mem.GetRasterBand(i + 1).WriteArray(rgb[i])
                path = os.path.join(out_dir, str(z), str(x))
                os.makedirs(path, exist_ok=True)
                gdal.GetDriverByName("PNG").CreateCopy(os.path.join(path, f"{y}.png"), mem, options=["ZLEVEL=9"])
                count += 1
    return count
