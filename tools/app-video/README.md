# App explainer video (2026-12-24)

29.7 seconds with music: trip code, map with elevation profile and stops, trip sheet, packing list. Features the Via Alpina (`VA-DEMO`).

- `output/`: the full-quality videos, vertical (1080x1920) and landscape (1920x1080). `build.sh` makes them; they are kept on branch `claude/project-thread-xmuw5l`, not on main, to keep the repo small. The smaller website copies are in `assets/video/`.
- `rec/b.mov`: the screen recording of the real app (iPhone 18 Pro simulator).
- `edl.py`: captions, timing, cuts and tap markers. Change it, then run `./build.sh`.
- `music.py`: the music, original and made entirely in code, so there is nothing to license. Its last chord lands on the end card (`END`).
- `compose.swift`: draws the phone, captions and title cards. `./compose v.json still 10.2` saves a still at 10.2 seconds.

The recording was made from a temporary copy of the app with three changes in `src/app/(tabs)/index.tsx`: the "Testing codes" line and the
"Sample booking for testing" label were hidden, and the trip photo was made to fill its card (in the app a grey strip shows on the right).
The owner asked (2026-12-24) for no "launching in 2027" line at the end. The end card credits OpenStreetMap and Copernicus for the map: keep it.
