# Merchandise designs
The shop is built but switched off (2026-12-30): see "Merchandise shop" in `CLAUDE.md`. Its page, items and pictures are in `tools/site-builder/shop/`; orders are in `tools/merch-orders/`.
- `topo.py` makes `build/topo.json`: real contour lines (AWS Terrain Tiles) and our traced routes inside the logo's hexagon.
- `art.py`: the logo for printing, a simpler logo for stitching (lines under 0.05 in can't be stitched), topography, ridgelines, the Via Alpina elevation profile.
- `garments.py`: the drawn hoodies, shirts, hats, beanies and bottles. `mockups.py OUT` puts the designs on them; `render.js OUT 1.5` saves pictures.
- Needs `pip install numpy scipy matplotlib pillow`. Chest prints are kept within 12 inches wide.
- `art_png.py`: every print as a transparent PNG. `stitch.py`: the logo as embroidery, thread by thread, for hats and the quarter zip.
- **`prints.py`** (print files at Printful's sizes, in `prints/`) and **`shots.py REF OUT`** (every shop picture, made by Printful's mockup tool through `printful.py`) are how the pictures are made since 2026-12-31. A new store can ask for one batch a minute, so all of them take approx. 20 minutes; give names to redo a few.
- Old way, only the gift card still uses it: `photos.py OUT [name ...]`: puts them onto stock photos of blank garments (`masks.json` outlines the garments we recolour). All of them take approx. 2 minutes; give name beginnings to redo a few. Copy the results to `tools/site-builder/shop/photos/`. Also needs `opencv-python-headless shapely`.
- `shop-preview/build_preview.py OUT`: the private preview, made by the real site generator with the shop switched on.
