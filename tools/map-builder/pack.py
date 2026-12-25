"""Pack an area's tile folders into PMTiles files, one download each, for the app to fetch when a guest adds a trip code.

  <area>.pmtiles      vector tiles (OpenStreetMap detail and contours), gzip-compressed
  <area>-dem.pmtiles  elevation tiles for hill shading (Terrarium PNGs)

Owner, 2026-12-25: the maps reach 15 miles past the route, too big to build them all into the app, so each guest
downloads only their own trip's map. The files are attached to a GitHub release of this repo (see README.md).
Needs `pip install pmtiles`.
"""
import gzip
import os

from pmtiles.tile import Compression, TileType, zxy_to_tileid
from pmtiles.writer import Writer

ATTRIBUTION = "© OpenStreetMap contributors · Copernicus DEM © DLR/Airbus"


def _tiles(folder, ext):
    for z in sorted(os.listdir(folder), key=int):
        for x in os.listdir(os.path.join(folder, z)):
            for name in os.listdir(os.path.join(folder, z, x)):
                if name.endswith(ext):
                    yield int(z), int(x), int(name[: -len(ext)]), os.path.join(folder, z, x, name)


def pack(folder, ext, out, bbox, name, vector):
    tiles = sorted(_tiles(folder, ext), key=lambda t: zxy_to_tileid(t[0], t[1], t[2]))
    zooms = [t[0] for t in tiles]
    w, s, e, n = bbox
    tmp = out + ".part"
    with open(tmp, "wb") as f:
        writer = Writer(f)
        for z, x, y, p in tiles:
            with open(p, "rb") as t:
                data = t.read()
            writer.write_tile(zxy_to_tileid(z, x, y), gzip.compress(data, 9, mtime=0) if vector else data)
        writer.finalize(
            {
                "tile_type": TileType.MVT if vector else TileType.PNG,
                "tile_compression": Compression.GZIP if vector else Compression.NONE,
                "min_zoom": min(zooms), "max_zoom": max(zooms),
                "min_lon_e7": int(w * 1e7), "min_lat_e7": int(s * 1e7),
                "max_lon_e7": int(e * 1e7), "max_lat_e7": int(n * 1e7),
                "center_zoom": min(zooms) + 2,
                "center_lon_e7": int((w + e) / 2 * 1e7), "center_lat_e7": int((s + n) / 2 * 1e7),
            },
            {"name": name, "attribution": ATTRIBUTION},
        )
    os.replace(tmp, out)
    return len(tiles), os.path.getsize(out)
