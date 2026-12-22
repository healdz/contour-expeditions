"""The sea, for coastal areas. OpenStreetMap has no sea polygon, only the coastline, drawn with land on its left and
water on its right. We cut the area's box along the coastline and keep the pieces on the right-hand side.
"""
import json
import os

from osgeo import ogr

ogr.UseExceptions()


def sea(seq, bbox, layers_dir):
    """Append the sea to the water layer. Returns the number of pieces (0 for inland areas)."""
    w, s, e, n = bbox
    box = ogr.CreateGeometryFromWkt(f"POLYGON(({w} {s},{e} {s},{e} {n},{w} {n},{w} {s}))")
    lines = box.Boundary()
    right = []  # a point just off the right-hand (water) side of each coastline segment
    with open(seq, encoding="utf-8") as f:
        for row in f:
            if '"coastline"' not in row:
                continue
            x = json.loads(row.lstrip("\x1e"))
            if x["properties"].get("natural") != "coastline" or x["geometry"]["type"] != "LineString":
                continue  # closed ones (islands) are exported as a line too, which keeps the direction
            c = x["geometry"]["coordinates"]
            lines = lines.Union(ogr.CreateGeometryFromJson(json.dumps(x["geometry"])).Intersection(box))
            for (x0, y0), (x1, y1) in zip(c, c[1:]):
                dx, dy = x1 - x0, y1 - y0
                d = (dx * dx + dy * dy) ** .5
                if d:
                    right.append(((x0 + x1) / 2 + dy / d * 2e-6, (y0 + y1) / 2 - dx / d * 2e-6))
    if not right:
        return 0
    faces = lines.Polygonize()
    faces = [faces.GetGeometryRef(i).Clone() for i in range(faces.GetGeometryCount())]
    count = 0
    with open(os.path.join(layers_dir, "water.geojsonseq"), "a", encoding="utf-8") as out:
        for face in faces:
            x0, x1, y0, y1 = face.GetEnvelope()
            wet = 0
            for px, py in right:
                if x0 <= px <= x1 and y0 <= py <= y1:
                    p = ogr.Geometry(ogr.wkbPoint)
                    p.AddPoint_2D(px, py)
                    if face.Contains(p):
                        wet += 1
                        if wet == 3:
                            break
            if wet >= 3:  # at least three coastline segments have this piece on their water side
                out.write(json.dumps({"type": "Feature", "geometry": json.loads(face.ExportToJson()), "properties": {},
                                      "tippecanoe": {"minzoom": 8}}) + "\n")
                count += 1
    return count
