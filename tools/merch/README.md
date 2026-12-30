# Merchandise designs
Proposal stage (2026-12-30). Nothing is for sale and nothing here is on the website.
- `topo.py` makes `build/topo.json`: real contour lines (AWS Terrain Tiles) and our traced routes inside the logo's hexagon.
- `art.py`: the logo for printing, a simpler logo for stitching (lines under 0.05 in can't be stitched), topography, ridgelines, the Via Alpina elevation profile.
- `garments.py`: the drawn hoodies, shirts, hats, beanies and bottles. `mockups.py OUT` puts the designs on them; `render.js OUT 1.5` saves pictures.
- Needs `pip install numpy scipy matplotlib pillow`. Chest prints are kept within 12 inches wide.
