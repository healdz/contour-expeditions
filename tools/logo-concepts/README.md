# Contour logo concepts (2026-12-17)

Hexagon logos filled with the real contour lines of a mountain, centred on the summit, with the red dot on the high point.

- `dem.py` downloads elevation tiles (AWS Terrain Tiles, terrarium format) around each peak and saves a 360×360 grid to `/tmp/dem/`.
- `build_logos.py OUT_DIR` traces contours (smoothed, about 6 lines inside the hexagon at a round interval), clips them to the hexagon and writes one 40×40 SVG per peak, plus `meta.json`.
- `svg/` holds round 2 (smoother lines; thin grey contours with a bold black index line every third). `svg-round1/` keeps the first set. Peaks: Sopris, Capitol, Maroon Bells, Pyramid, Chimborazo, Denali, Rainier, Yotei (owner's picks), Matterhorn, Cotopaxi, Yerupajá (Claude's picks) and a made-up peak.

Needs `numpy scipy scikit-image matplotlib pillow`. Concepts only: the site logo is unchanged.
- `simple.py OUT_DIR` writes `svg-simple/`: six simpler invented peaks (fewer lines, no noise).
- `hexstack.py OUT_DIR` writes `svg-hexagons/`: contour rings drawn as nested, slightly offset hexagons.
- `twist.py OUT_DIR` writes `svg-twist/`: stronger twists of the hexagon rings (45° to 150°).
- `gallery.py` builds the "Every version" board from the git history of this folder.
