"""Sort OpenStreetMap features (osmium export GeoJSON lines) into the layers of the Contour Expeditions map.

Each output feature keeps only the properties the map style uses, plus a tippecanoe minzoom so low zooms stay light.
"""
import json
import os

MAJOR = {"motorway", "trunk", "primary", "secondary", "tertiary", "motorway_link", "trunk_link", "primary_link",
         "secondary_link", "tertiary_link"}
MINOR = {"unclassified", "residential", "living_street", "service", "road", "pedestrian"}
PATH = {"path", "footway", "bridleway", "steps", "via_ferrata", "cycleway"}
RAIL = {"rail", "narrow_gauge", "light_rail", "funicular", "rack", "tram"}
LIFT = {"cable_car", "gondola", "chair_lift", "mixed_lift", "drag_lift", "t-bar", "j-bar", "platter", "rope_tow", "zip_line"}
PLACE_ZOOM = {"city": 8, "town": 9, "village": 11, "hamlet": 13, "locality": 14, "isolated_dwelling": 14}


def flag(p, k):
    return p.get(k) not in (None, "no")


def ring_area_centroid(geom):
    """Approximate area (deg²) and label point of a polygon's largest outer ring."""
    if geom["type"] == "Polygon":
        rings = [geom["coordinates"][0]]
    elif geom["type"] == "MultiPolygon":
        rings = [poly[0] for poly in geom["coordinates"]]
    else:
        return 0, None
    best = (0, None)
    for r in rings:
        a = cx = cy = 0.0
        for (x0, y0), (x1, y1) in zip(r, r[1:]):
            c = x0 * y1 - x1 * y0
            a += c
            cx += (x0 + x1) * c
            cy += (y0 + y1) * c
        if abs(a) > abs(best[0]) and a:
            best = (a, [cx / (3 * a), cy / (3 * a)])
    return abs(best[0]) / 2, best[1]


def classify(f):
    """Yield (layer, geometry, properties, minzoom) for one OSM feature."""
    p = f["properties"]
    g = f["geometry"]
    t = g["type"]
    poly = t in ("Polygon", "MultiPolygon")
    line = t in ("LineString", "MultiLineString")
    name = p.get("name")  # local names, as on the signposts and the trip sheet
    named = {"name": name} if name else {}

    if poly:
        nat, lu = p.get("natural"), p.get("landuse")
        if nat == "water" or lu in ("reservoir", "basin") or p.get("waterway") == "riverbank":
            area, c = ring_area_centroid(g)
            yield "water", g, {}, 8
            if name and c and area > 2e-6:
                yield "water_label", {"type": "Point", "coordinates": c}, {**named, "big": area > 2e-5}, 11 if area > 2e-5 else 13
        elif nat == "glacier":
            yield "landcover", g, {"kind": "glacier"}, 8
        elif nat == "wood" or lu == "forest":
            yield "landcover", g, {"kind": "forest"}, 9
        elif nat in ("scree", "shingle"):
            yield "landcover", g, {"kind": "scree"}, 11
        elif nat in ("beach", "sand"):
            yield "landcover", g, {"kind": "beach"}, 10
        elif nat == "bare_rock":
            yield "landcover", g, {"kind": "rock"}, 11
        elif nat in ("grassland", "heath") or lu in ("meadow", "grass"):
            yield "landcover", g, {"kind": "grass"}, 11
        elif nat == "wetland":
            yield "landcover", g, {"kind": "wetland"}, 12
        elif lu in ("residential", "commercial", "retail", "industrial"):
            yield "landcover", g, {"kind": "town"}, 10
        if "building" in p and p["building"] != "no":
            yield "building", g, {}, 14
        # Huts mapped as buildings: also add a point for the hut symbol.
        if p.get("tourism") in ("alpine_hut", "wilderness_hut"):
            _, c = ring_area_centroid(g)
            if c:
                yield "poi", {"type": "Point", "coordinates": c}, {**named, "kind": "hut", "ele": p.get("ele")}, 10
        return

    if line:
        hw, ww, rw, aw = p.get("highway"), p.get("waterway"), p.get("railway"), p.get("aerialway")
        common = {**named}
        if flag(p, "tunnel"):
            common["tunnel"] = True
        if flag(p, "bridge"):
            common["bridge"] = True
        if ww in ("river", "canal"):
            yield "waterway", g, {**named, "kind": "river"}, 9
        elif ww in ("stream", "ditch", "drain"):
            yield "waterway", g, {**named, "kind": "stream", **({"seasonal": True} if flag(p, "intermittent") else {})}, 12
        if hw in MAJOR:
            yield "transport", g, {**common, "kind": "major"}, 8
        elif hw in MINOR:
            yield "transport", g, {**common, "kind": "minor"}, 12
        elif hw == "track":
            yield "transport", g, {**common, "kind": "track"}, 12
        elif hw in PATH:
            sac = p.get("sac_scale", "")
            grade = ("alpine" if "alpine" in sac else "mountain" if "mountain" in sac else "hiking")
            yield "transport", g, {**common, "kind": "path", "grade": grade, **({"steps": True} if hw == "steps" else {})}, 12
        elif rw in RAIL:
            yield "transport", g, {**common, "kind": "rail"}, 9
        elif aw in LIFT:
            yield "transport", g, {**common, "kind": "lift"}, 11
        elif p.get("natural") in ("ridge", "arete"):
            yield "ridge", g, named, 12
        return

    if t == "Point":
        place = p.get("place")
        if place in PLACE_ZOOM and name:
            yield "place", g, {**named, "kind": place}, PLACE_ZOOM[place]
            return
        ele = p.get("ele", "").split(";")[0].replace("m", "").strip()
        try:
            ele = int(float(ele)) if ele else None
        except ValueError:
            ele = None
        extra = {"ele": ele} if ele else {}
        if p.get("tourism") in ("alpine_hut", "wilderness_hut"):
            yield "poi", g, {**named, **extra, "kind": "hut"}, 10
        elif p.get("natural") in ("peak", "volcano") and name:
            yield "poi", g, {**named, **extra, "kind": "peak"}, 11 if (ele or 0) > 3000 else 12
        elif (p.get("mountain_pass") == "yes" or p.get("natural") == "saddle") and name:
            yield "poi", g, {**named, **extra, "kind": "pass"}, 12
        elif p.get("railway") in ("station", "halt"):
            yield "poi", g, {**named, "kind": "station"}, 11
        elif p.get("aerialway") == "station":
            yield "poi", g, {**named, "kind": "lift_station"}, 13
        elif p.get("amenity") == "drinking_water" or p.get("natural") == "spring":
            yield "poi", g, {**named, "kind": "water"}, 14
        elif p.get("tourism") in ("viewpoint",):
            yield "poi", g, {**named, "kind": "viewpoint"}, 14
        elif p.get("amenity") in ("restaurant", "cafe") and name:
            yield "poi", g, {**named, "kind": "food"}, 14
        elif p.get("tourism") in ("hotel", "guest_house", "hostel") and name:
            yield "poi", g, {**named, "kind": "lodging"}, 14


def split(src, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    files = {}
    counts = {}
    with open(src, encoding="utf-8") as f:
        for line in f:
            line = line.strip().lstrip("\x1e")
            if not line:
                continue
            feat = json.loads(line)
            for layer, geom, props, minzoom in classify(feat):
                props = {k: v for k, v in props.items() if v not in (None, False)}
                if layer not in files:
                    files[layer] = open(os.path.join(out_dir, f"{layer}.geojsonseq"), "w", encoding="utf-8")
                files[layer].write(json.dumps({"type": "Feature", "geometry": geom, "properties": props,
                                               "tippecanoe": {"minzoom": minzoom}}, ensure_ascii=False) + "\n")
                counts[layer] = counts.get(layer, 0) + 1
    for fh in files.values():
        fh.close()
    return counts
