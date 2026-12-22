"""The Contour Expeditions map style (MapLibre style JSON): a light topo map in the website's palette."""

INK = "#1f2326"
GREEN = "#3e5c4d"
PAPER = "#f6f3ec"
WATER = "#a9cfe4"
WATER_LINE = "#6fa6c8"
WATER_TEXT = "#2f6a94"
CONTOUR = "#cdbfa8"
CONTOUR_IDX = "#b3a184"
HALO = "rgba(255,255,255,0.9)"

SANS = ["Inter Regular"]
SANS_MED = ["Inter Medium"]
SANS_BOLD = ["Inter SemiBold"]
SANS_ITALIC = ["Inter Italic"]
HEAD = ["Oswald Medium"]
HEAD_BOLD = ["Oswald SemiBold"]

ATTRIBUTION = "© OpenStreetMap contributors · Elevation: Copernicus DEM · Map by Contour Expeditions"


def z(*stops):
    """Interpolate by zoom: z(10, 0.5, 14, 2) -> ["interpolate", ["linear"], ["zoom"], 10, 0.5, 14, 2]."""
    return ["interpolate", ["linear"], ["zoom"], *stops]


def by_kind(major, minor):
    """Line width by zoom, different for major and minor roads (stops must share the same zooms)."""
    stops = []
    for (zm, a), (_, b) in zip(zip(major[::2], major[1::2]), zip(minor[::2], minor[1::2])):
        stops += [zm, ["match", ["get", "kind"], "major", a, b]]
    return ["interpolate", ["linear"], ["zoom"], *stops]


def kind(*kinds):
    return ["match", ["get", "kind"], list(kinds), True, False]


def style(base, glyphs, bounds, name):
    v = "contour"
    layers = [
        {"id": "background", "type": "background", "paint": {"background-color": PAPER}},
        {"id": "town", "type": "fill", "source": v, "source-layer": "landcover", "filter": kind("town"),
         "paint": {"fill-color": "#ece6dc"}},
        {"id": "grass", "type": "fill", "source": v, "source-layer": "landcover", "filter": kind("grass"),
         "paint": {"fill-color": "#e6eed5"}},
        {"id": "wetland", "type": "fill", "source": v, "source-layer": "landcover", "filter": kind("wetland"),
         "paint": {"fill-color": "#e3eee6"}},
        {"id": "scree", "type": "fill", "source": v, "source-layer": "landcover", "filter": kind("scree"),
         "paint": {"fill-color": "#ebe7df"}},
        {"id": "rock", "type": "fill", "source": v, "source-layer": "landcover", "filter": kind("rock"),
         "paint": {"fill-color": "#e2ddd4"}},
        {"id": "forest", "type": "fill", "source": v, "source-layer": "landcover", "filter": kind("forest"),
         "paint": {"fill-color": "#a8c796", "fill-opacity": z(9, 0.8, 13, 0.95)}},  # deeper green, like the cycle map
        {"id": "beach", "type": "fill", "source": v, "source-layer": "landcover", "filter": kind("beach"),
         "paint": {"fill-color": "#f3e3b3"}},
        {"id": "hillshade", "type": "hillshade", "source": "dem",
         # Light from the north, so south-facing slopes are shaded (as on the cycle map); fixed to the map, not the screen.
         "paint": {"hillshade-shadow-color": "#5b544c", "hillshade-highlight-color": "rgba(255,255,255,0.55)",
                   "hillshade-accent-color": "rgba(0,0,0,0)", "hillshade-exaggeration": z(8, 0.45, 14, 0.3),
                   "hillshade-illumination-direction": 0, "hillshade-illumination-anchor": "map"}},
        {"id": "glacier", "type": "fill", "source": v, "source-layer": "landcover", "filter": kind("glacier"),
         "paint": {"fill-color": "#f3f9fc", "fill-opacity": 0.82}},
        {"id": "glacier-edge", "type": "line", "source": v, "source-layer": "landcover", "filter": kind("glacier"),
         "paint": {"line-color": "#7fb0cf", "line-width": z(10, 0.4, 15, 1), "line-dasharray": [3, 1.5]}},
        {"id": "water", "type": "fill", "source": v, "source-layer": "water",
         "paint": {"fill-color": WATER, "fill-outline-color": WATER_LINE}},
        {"id": "river", "type": "line", "source": v, "source-layer": "waterway", "filter": kind("river"),
         "paint": {"line-color": WATER_LINE, "line-width": z(9, 0.8, 15, 3)}},
        {"id": "stream", "type": "line", "source": v, "source-layer": "waterway",
         "filter": ["all", kind("stream"), ["!", ["has", "seasonal"]]],
         "paint": {"line-color": WATER_LINE, "line-width": z(12, 0.5, 16, 1.4)}},
        {"id": "stream-seasonal", "type": "line", "source": v, "source-layer": "waterway",
         "filter": ["all", kind("stream"), ["has", "seasonal"]],
         "paint": {"line-color": WATER_LINE, "line-width": z(12, 0.5, 16, 1.2), "line-dasharray": [3, 2]}},
        {"id": "contour", "type": "line", "source": v, "source-layer": "contour", "filter": ["!", ["has", "idx"]],
         "minzoom": 13,
         "paint": {"line-color": CONTOUR, "line-width": z(13, 0.5, 16, 0.9), "line-opacity": z(13, 0.55, 14.5, 0.95)}},
        {"id": "contour-index", "type": "line", "source": v, "source-layer": "contour", "filter": ["has", "idx"],
         # Faint when zoomed out (like the OpenStreetMap cycle map), firmer close up.
         "paint": {"line-color": CONTOUR_IDX, "line-width": z(10, 0.35, 12, 0.55, 14, 0.9, 16, 1.3),
                   "line-opacity": z(10, 0.25, 11.5, 0.4, 13, 0.8, 14, 1)}},
        {"id": "ridge", "type": "line", "source": v, "source-layer": "ridge",
         "paint": {"line-color": "#8a7d6c", "line-width": 0.8, "line-opacity": 0.7}},
        {"id": "building", "type": "fill", "source": v, "source-layer": "building",
         "paint": {"fill-color": "#cfc6ba", "fill-outline-color": "#b3a899"}},
        # Roads, tracks and trails
        {"id": "road-casing", "type": "line", "source": v, "source-layer": "transport",
         "filter": ["all", kind("major", "minor"), ["!", ["has", "tunnel"]]],
         "layout": {"line-cap": "round", "line-join": "round"},
         "paint": {"line-color": "#a99f92", "line-width": by_kind(major=(8, 1.6, 12, 3.4, 14, 6, 17, 14), minor=(8, 0, 12, 1.4, 14, 3, 17, 7))}},
        {"id": "road", "type": "line", "source": v, "source-layer": "transport",
         "filter": ["all", kind("major", "minor"), ["!", ["has", "tunnel"]]],
         "layout": {"line-cap": "round", "line-join": "round"},
         "paint": {"line-color": ["match", ["get", "kind"], "major", "#fbe3b4", "#ffffff"],
                   "line-width": by_kind(major=(8, 0.8, 12, 2.2, 14, 4.4, 17, 11), minor=(8, 0, 12, 0.6, 14, 1.8, 17, 5))}},
        {"id": "track", "type": "line", "source": v, "source-layer": "transport", "filter": kind("track"),
         "paint": {"line-color": "#8b7457", "line-width": z(12, 0.7, 16, 1.6), "line-dasharray": [4, 1.5]}},
        {"id": "path-hiking", "type": "line", "source": v, "source-layer": "transport",
         "filter": ["all", kind("path"), ["==", ["get", "grade"], "hiking"]],
         "paint": {"line-color": INK, "line-width": z(12, 0.7, 16, 1.6), "line-dasharray": [3, 1.6]}},
        {"id": "path-mountain", "type": "line", "source": v, "source-layer": "transport",
         "filter": ["all", kind("path"), ["==", ["get", "grade"], "mountain"]],
         "paint": {"line-color": INK, "line-width": z(12, 0.7, 16, 1.6), "line-dasharray": [2, 2]}},
        {"id": "path-alpine", "type": "line", "source": v, "source-layer": "transport",
         "filter": ["all", kind("path"), ["==", ["get", "grade"], "alpine"]],
         "paint": {"line-color": "#2f6db5", "line-width": z(12, 0.7, 16, 1.5), "line-dasharray": [1, 2]}},
        {"id": "rail", "type": "line", "source": v, "source-layer": "transport", "filter": kind("rail"),
         "paint": {"line-color": "#4a4a4a", "line-width": z(9, 0.8, 15, 2.2),
                   "line-opacity": ["case", ["has", "tunnel"], 0.35, 1]}},
        {"id": "lift", "type": "line", "source": v, "source-layer": "transport", "filter": kind("lift"),
         "paint": {"line-color": "#4a4a4a", "line-width": z(11, 0.6, 16, 1.2), "line-dasharray": [6, 1, 1, 1]}},
        # Labels
        {"id": "contour-label", "type": "symbol", "source": v, "source-layer": "contour", "filter": ["has", "idx"],
         "minzoom": 13,
         "layout": {"symbol-placement": "line", "text-field": ["to-string", ["get", "ele"]], "text-font": SANS,
                    "text-size": 10, "symbol-spacing": 350, "text-max-angle": 25, "text-padding": 2},
         "paint": {"text-color": CONTOUR_IDX, "text-halo-color": PAPER, "text-halo-width": 1.5}},
        {"id": "stream-label", "type": "symbol", "source": v, "source-layer": "waterway", "minzoom": 13,
         "filter": ["has", "name"],
         "layout": {"symbol-placement": "line", "text-field": ["get", "name"], "text-font": SANS_ITALIC,
                    "text-size": 11, "symbol-spacing": 400},
         "paint": {"text-color": WATER_TEXT, "text-halo-color": HALO, "text-halo-width": 1.2}},
        {"id": "water-label", "type": "symbol", "source": v, "source-layer": "water_label",
         "layout": {"text-field": ["get", "name"], "text-font": SANS_ITALIC,
                    "text-size": ["case", ["has", "big"], 14, 12], "text-max-width": 8},
         "paint": {"text-color": WATER_TEXT, "text-halo-color": HALO, "text-halo-width": 1.2}},
        {"id": "lift-label", "type": "symbol", "source": v, "source-layer": "transport", "minzoom": 14,
         "filter": ["all", kind("lift"), ["has", "name"]],
         "layout": {"symbol-placement": "line", "text-field": ["get", "name"], "text-font": SANS, "text-size": 10},
         "paint": {"text-color": "#4a4a4a", "text-halo-color": HALO, "text-halo-width": 1.2}},
        {"id": "poi-dot", "type": "circle", "source": v, "source-layer": "poi",
         "filter": kind("station", "lift_station", "water", "viewpoint", "food", "lodging"),
         "paint": {"circle-radius": ["match", ["get", "kind"], "station", 4, 3],
                   "circle-color": ["match", ["get", "kind"], "water", WATER_LINE, "station", INK, "#7a6f63"],
                   "circle-stroke-color": "#ffffff", "circle-stroke-width": 1.2}},
        {"id": "poi-label", "type": "symbol", "source": v, "source-layer": "poi", "minzoom": 13,
         "filter": ["all", kind("station", "lift_station", "food", "lodging", "viewpoint"), ["has", "name"]],
         "layout": {"text-field": ["get", "name"], "text-font": SANS, "text-size": 11, "text-anchor": "left",
                    "text-offset": [0.6, 0], "text-max-width": 9, "text-optional": True},
         "paint": {"text-color": "#4a4540", "text-halo-color": HALO, "text-halo-width": 1.2}},
        {"id": "pass", "type": "symbol", "source": v, "source-layer": "poi", "filter": kind("pass"),
         "layout": {"text-field": ["format", ["get", "name"], {},
                                   ["case", ["has", "ele"], ["concat", "\n", ["to-string", ["get", "ele"]], " m"], ""],
                                   {"font-scale": 0.85}],
                    "text-font": SANS_ITALIC, "text-size": 12, "text-max-width": 8},
         "paint": {"text-color": "#5a4f44", "text-halo-color": HALO, "text-halo-width": 1.4}},
        {"id": "peak", "type": "symbol", "source": v, "source-layer": "poi", "filter": kind("peak"),
         "layout": {"text-field": ["format", "▲\n", {"text-color": "#5a4f44", "font-scale": 0.8}, ["get", "name"], {},
                                   ["case", ["has", "ele"], ["concat", "\n", ["to-string", ["get", "ele"]], " m"], ""],
                                   {"font-scale": 0.85}],
                    "text-font": SANS_MED, "text-size": z(11, 11, 15, 13), "text-max-width": 8,
                    "text-anchor": "top", "text-offset": [0, -0.55]},
         "paint": {"text-color": "#3b342d", "text-halo-color": HALO, "text-halo-width": 1.4}},
        {"id": "hut", "type": "circle", "source": v, "source-layer": "poi", "filter": kind("hut"),
         "paint": {"circle-radius": z(10, 3.5, 15, 6), "circle-color": GREEN, "circle-stroke-color": "#ffffff",
                   "circle-stroke-width": 1.6}},
        {"id": "hut-label", "type": "symbol", "source": v, "source-layer": "poi", "filter": kind("hut"),
         "layout": {"text-field": ["get", "name"], "text-font": SANS_BOLD, "text-size": z(10, 11, 15, 13),
                    "text-anchor": "left", "text-offset": [0.8, 0], "text-max-width": 10},
         "paint": {"text-color": GREEN, "text-halo-color": HALO, "text-halo-width": 1.5}},
        {"id": "place", "type": "symbol", "source": v, "source-layer": "place",
         "layout": {"text-field": ["get", "name"],
                    "text-font": ["match", ["get", "kind"], ["city", "town", "village"], ["literal", HEAD_BOLD], ["literal", HEAD]],
                    "text-transform": ["match", ["get", "kind"], ["city", "town", "village"], "uppercase", "none"],
                    "text-letter-spacing": ["match", ["get", "kind"], ["city", "town", "village"], 0.08, 0],
                    "text-size": ["match", ["get", "kind"], "city", 18, "town", 16, "village", 14, "hamlet", 12, 11],
                    "text-max-width": 8},
         "paint": {"text-color": INK, "text-halo-color": HALO, "text-halo-width": 1.6}},
    ]
    return {
        "version": 8,
        "name": name,
        "glyphs": glyphs,
        "sources": {
            v: {"type": "vector", "tiles": [f"{base}/tiles/{{z}}/{{x}}/{{y}}.pbf"], "minzoom": 8, "maxzoom": 14,
                "bounds": bounds, "attribution": ATTRIBUTION},
            "dem": {"type": "raster-dem", "tiles": [f"{base}/dem/{{z}}/{{x}}/{{y}}.png"], "encoding": "terrarium",
                    "tileSize": 512, "minzoom": 8, "maxzoom": 12, "bounds": bounds},
        },
        "layers": layers,
    }
