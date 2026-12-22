import { OfflineManager, type LngLatBounds } from "@maplibre/maplibre-react-native";
import type { TripContent } from "./types";

// Our own topo map (made by tools/map-builder from OpenStreetMap and Copernicus elevation data) is built into
// the app itself (assets/map/ContourMap.bundle, see plugins/withMapBundle.js), so it works offline from the
// first launch with nothing to download. It is not on the website (owner: keep the map app-only).
// The style's file locations start with {MAP}, filled in here with asset://ContourMap.bundle (MapLibre reads
// asset:// URLs from inside the app).
const BUNDLED: Record<string, object> = {
  "swiss-via-alpina": require("../../assets/map/ContourMap.bundle/swiss-via-alpina/style.json"),
  "dolomites-hut-to-hut": require("../../assets/map/ContourMap.bundle/dolomites-hut-to-hut/style.json"),
  "vajolet-loop": require("../../assets/map/ContourMap.bundle/dolomites-hut-to-hut/style.json"), // same map area
  // The three Anillo de Picos loops share one map area.
  "picos-de-europa-lakes": require("../../assets/map/ContourMap.bundle/picos-de-europa/style.json"),
  "picos-de-europa-vindio": require("../../assets/map/ContourMap.bundle/picos-de-europa/style.json"),
  "picos-de-europa-grand": require("../../assets/map/ContourMap.bundle/picos-de-europa/style.json"),
  // The three Fishermen's Trail walks share one map area.
  "portugal-fishermens-trail-alentejo": require("../../assets/map/ContourMap.bundle/portugal-fishermens-trail/style.json"),
  "portugal-fishermens-trail-algarve": require("../../assets/map/ContourMap.bundle/portugal-fishermens-trail/style.json"),
  "portugal-fishermens-trail-full": require("../../assets/map/ContourMap.bundle/portugal-fishermens-trail/style.json"),
  "slovenia-julian-alps-summit": require("../../assets/map/ContourMap.bundle/slovenia-julian-alps/style.json"),
};

// Trips without a built-in map yet use a hosted style, saved for offline use with the button on the Map tab.
const HOSTED: Record<string, string> = {};

export const hasMap = (slug: string) => slug in BUNDLED || slug in HOSTED;
export const isBuiltIn = (slug: string) => slug in BUNDLED;

export function mapStyle(slug: string): string {
  if (slug in BUNDLED) return JSON.stringify(BUNDLED[slug]).replaceAll("{MAP}", "asset://ContourMap.bundle");
  return HOSTED[slug];
}

type Part = { part: string; bounds: LngLatBounds; minZoom: number; maxZoom: number };

function bbox(points: [number, number][], padDeg: number): LngLatBounds {
  let w = 180, s = 90, e = -180, n = -90;
  for (const [lat, lon] of points) {
    w = Math.min(w, lon); e = Math.max(e, lon); s = Math.min(s, lat); n = Math.max(n, lat);
  }
  return [w - padDeg * 1.45, s - padDeg, e + padDeg * 1.45, n + padDeg];
}

const allPoints = (trip: TripContent) => trip.days.flatMap((d) => d.route.map(([lat, lon]) => [lat, lon] as [number, number]));

// The area the map lets you move around in.
export function tripBounds(trip: TripContent, padDeg = 0.025): LngLatBounds {
  return bbox(allPoints(trip), padDeg);
}

// What gets saved: an overview of the whole area (zoom 9–14), plus close-up detail (zoom 15–16)
// in a corridor of approx. 1 km around each day's route. Approx. 1,750 map tiles for the Via Alpina.
export function offlineParts(trip: TripContent): Part[] {
  return [
    { part: "overview", bounds: tripBounds(trip), minZoom: 9, maxZoom: 14 },
    ...trip.days.map((d) => ({
      part: `day-${d.n}`,
      bounds: bbox(d.route.map(([lat, lon]) => [lat, lon] as [number, number]), 0.012),
      minZoom: 15,
      maxZoom: 16,
    })),
  ];
}

// True when every part of the trip's map is saved on the phone.
export async function isSaved(slug: string, trip: TripContent) {
  const packs = (await OfflineManager.getPacks()).filter((p) => p.metadata?.trip === slug);
  const parts = offlineParts(trip).map((p) => p.part);
  for (const part of parts) {
    const pack = packs.find((p) => p.metadata?.part === part);
    if (!pack || (await pack.status()).state !== "complete") return false;
  }
  return true;
}

export async function downloadPack(
  trip: TripContent,
  onProgress: (percent: number, done: boolean) => void,
  onError: (message: string) => void,
) {
  for (const p of await OfflineManager.getPacks()) if (p.metadata?.trip === trip.slug) await OfflineManager.deletePack(p.id);
  const parts = offlineParts(trip);
  const progress: Record<string, number> = {};
  const report = () => {
    const pct = parts.reduce((sum, p) => sum + (progress[p.part] ?? 0), 0) / parts.length;
    onProgress(pct, parts.every((p) => (progress[p.part] ?? 0) >= 100));
  };
  for (const p of parts) {
    await OfflineManager.createPack(
      {
        mapStyle: mapStyle(trip.slug),
        bounds: p.bounds,
        minZoom: p.minZoom,
        maxZoom: p.maxZoom,
        metadata: { trip: trip.slug, part: p.part, savedAt: new Date().toISOString() },
      },
      (_pack, status) => {
        progress[p.part] = status.state === "complete" ? 100 : status.percentage;
        report();
      },
      (_pack, err) => onError(err.message),
    );
  }
}
