# App explainer video (2026-12-24)

29.7 seconds, no sound: trip code, map with elevation profile and stops, trip sheet, packing list. Features the Via Alpina (`VA-DEMO`).

- `output/`: the finished videos, vertical (1080x1920) and landscape (1920x1080).
- `rec/b.mov`: the screen recording of the real app (iPhone 18 Pro simulator).
- `edl.py`: captions, timing, cuts and tap markers. Change it, then run `./build.sh`.
- `compose.swift`: draws the phone, captions and title cards. `./compose v.json still 10.2` saves a still at 10.2 seconds.

The recording was made from a temporary copy of the app with three changes in `src/app/(tabs)/index.tsx`: the "Testing codes" line and the
"Sample booking for testing" label were hidden, and the trip photo was made to fill its card (in the app a grey strip shows on the right).
The end card credits OpenStreetMap and Copernicus for the map: keep it.
