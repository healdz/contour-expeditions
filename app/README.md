# Contour Expeditions app (iPhone first)

Expo / React Native app, Expo SDK 58, Expo Router. Routes live in `src/app/`; the five tabs are in `src/app/(tabs)/`.

- **My Trips** (`index.tsx`): add a trip code; current/upcoming and past trips; booking details with hut reservation codes.
- **Map** (`map.tsx`): offline route drawing (bundled), live GPS dot, distance and climb left for the day, SOS sheet with emergency numbers.
- **Trip Sheet** (`sheet.tsx`): the trip sheet in sections (same order as the PDF).
- **Packing** (`packing.tsx`): checklist saved on the phone, plus the guest's own items.
- **Explore** (`explore.tsx`): every trip on the website, opening its page to book.

Branding matches the website: colours and fonts in `src/lib/theme.ts`, the logo in `src/components/ui.tsx`.

The MI / KM switch in the header (`src/components/UnitSwitch.tsx`) converts everything through `src/lib/units.ts`.

## Data
- Trip content is generated from the website and trip sheet: run `python3 -I tools/app-data/export.py` from the repo root after changing `tools/site-builder/trips.py` or `tools/trip-sheets/content.py`. It writes `src/data/catalog.json` and `src/data/trips/<slug>.json`.
- Bookings (trip codes, dates, group size, hut reservation codes) are in `src/lib/bookings.ts` for now. `VA-DEMO`, `VA-PAST`, `VT-DEMO` and the `PE-` codes are sample bookings for testing.
- Everything the guest does (codes, ticks, own items) is saved on the phone with AsyncStorage.

## Develop and check
- `npm install`, then `npx tsc --noEmit` (typecheck).
- Web preview for screenshots: `EXPO_OFFLINE=1 npx expo export --platform web --output-dir /tmp/app-web` and serve that folder.

## Install on Zane's iPhone (free, no Apple Developer account)
Set up on 2026-12-17 and moved to the owner's personal Apple ID on 2026-12-22 (Xcode 27, free "Personal Team" FH34WY8H52, app ID `com.contourexpeditions.guide`; the team is saved as `ios.appleTeamId` in `app.json`; Developer Mode is on and the developer app is trusted on the iPhone).

To install or refresh: from `app/` run `./scripts/install-iphone.sh`. No cable needed when the iPhone is unlocked and on the same wifi as the Mac (worked 2026-12-24; `devicectl list devices` shows it as "available (paired)"). If it isn't found, plug it in. It regenerates `ios/`, builds Release with `xcodebuild` and installs with `devicectl`.
- Free installs stop opening after **7 days** from when Xcode last renewed the profile, not from the install (check `ExpirationDate` in the built app's `embedded.mobileprovision`); run the script again to refresh (the app's saved data is kept).
- The script sets `DEVELOPER_DIR` to Xcode, because `xcode-select` on this Mac still points at the Command Line Tools (fixing that needs `sudo xcode-select -s /Applications/Xcode.app/Contents/Developer`).
- It passes `ENABLE_USER_SCRIPT_SANDBOXING=NO`: with Xcode's script sandbox on, the "Bundle React Native code" step fails with `Sandbox: node deny file-read-data`.
- A new Mac or Apple ID: add the Apple ID in Xcode → Settings → Accounts, and change `appleTeamId` in `app.json` to that account's team.
