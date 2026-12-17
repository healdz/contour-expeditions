# Contour Expeditions app (iPhone first)

Expo / React Native app, Expo SDK 58, Expo Router. Routes live in `src/app/`; the five tabs are in `src/app/(tabs)/`.

- **My Trips** (`index.tsx`): add a trip code; current/upcoming and past trips; booking details with hut reservation codes.
- **Map** (`map.tsx`): offline route drawing (bundled), live GPS dot, distance and climb left for the day, SOS sheet with emergency numbers.
- **Trip Sheet** (`sheet.tsx`): the trip sheet in sections (same order as the PDF).
- **Packing** (`packing.tsx`): checklist saved on the phone, plus the guest's own items.
- **Explore** (`explore.tsx`): every trip on the website, opening its page to book.

Branding matches the website: colours and fonts in `src/lib/theme.ts`, the logo in `src/components/ui.tsx`.

## Data
- Trip content is generated from the website and trip sheet: run `python3 -I tools/app-data/export.py` from the repo root after changing `tools/site-builder/trips.py` or `tools/trip-sheets/content.py`. It writes `src/data/catalog.json` and `src/data/trips/<slug>.json`.
- Bookings (trip codes, dates, group size, hut reservation codes) are in `src/lib/bookings.ts` for now. `VA-DEMO` and `VA-PAST` are sample bookings for testing.
- Everything the guest does (codes, ticks, own items) is saved on the phone with AsyncStorage.

## Develop and check
- `npm install`, then `npx tsc --noEmit` (typecheck).
- Web preview for screenshots: `EXPO_OFFLINE=1 npx expo export --platform web --output-dir /tmp/app-web` and serve that folder.

## Install on Zane's iPhone (free, no Apple Developer account)
On the Mac, once Xcode is installed (Mac App Store) and opened once:
1. `cd app && npm install`
2. Plug the iPhone in with a cable, unlock it and tap "Trust this computer".
3. `npx expo run:ios --device --configuration Release` and pick the iPhone. The first time, Xcode asks to sign in with an Apple ID (Xcode → Settings → Accounts) and to pick a "Personal Team" for signing.
4. On the iPhone: Settings → General → VPN & Device Management → trust the developer app. Also turn on Developer Mode (Settings → Privacy & Security → Developer Mode) when asked.
5. Free installs stop opening after 7 days; run step 3 again to refresh.
