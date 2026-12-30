import type { LngLatBounds } from "@maplibre/maplibre-react-native";
import * as FS from "expo-file-system/legacy";
import { useEffect, useState } from "react";
import { Platform } from "react-native";
import manifest from "../../assets/map/maps.json";
import type { TripContent } from "./types";
import { styleInUnits, type Units } from "./units";

// Our own topo map (made by tools/map-builder from OpenStreetMap and Copernicus elevation data).
// Since 2026-12-25 (owner) each map reaches 15 miles past the route, too big to build every trip's map into the app,
// so a guest downloads only their own trip's map when they add their trip code: two files per map area
// (<area>.pmtiles, <area>-dem.pmtiles), on a branch of this repo named after the release (manifest: assets/map/maps.json).
// Once downloaded, the map works offline. The style and fonts stay in the app (assets/map/ContourMap.bundle):
// {MAP} in a style is asset://ContourMap.bundle, {MAPFILES} the folder of downloaded files. Not on the website.
const STYLES: Record<string, object> = {
  "swiss-via-alpina": require("../../assets/map/ContourMap.bundle/swiss-via-alpina/style.json"),
  "dolomites-hut-to-hut": require("../../assets/map/ContourMap.bundle/dolomites-hut-to-hut/style.json"),
  "picos-de-europa": require("../../assets/map/ContourMap.bundle/picos-de-europa/style.json"),
  "portugal-fishermens-trail": require("../../assets/map/ContourMap.bundle/portugal-fishermens-trail/style.json"),
  "slovenia-julian-alps": require("../../assets/map/ContourMap.bundle/slovenia-julian-alps/style.json"),
};

// Which map area each trip uses (trips in the same region share one).
const AREA: Record<string, string> = {
  "swiss-via-alpina": "swiss-via-alpina",
  "dolomites-hut-to-hut": "dolomites-hut-to-hut",
  "vajolet-loop": "dolomites-hut-to-hut",
  "picos-de-europa-lakes": "picos-de-europa",
  "picos-de-europa-vindio": "picos-de-europa",
  "picos-de-europa-grand": "picos-de-europa",
  "portugal-fishermens-trail-alentejo": "portugal-fishermens-trail",
  "portugal-fishermens-trail-algarve": "portugal-fishermens-trail",
  "portugal-fishermens-trail-full": "portugal-fishermens-trail",
  "slovenia-julian-alps-summit": "slovenia-julian-alps",
};

type MapFile = { name: string; bytes: number };
type Manifest = { release: string; areas: Record<string, { name: string; bbox: number[]; files: MapFile[] }> };
const MANIFEST = manifest as Manifest;
// Each set of map files is its own branch of the repo, named after the release (GitHub releases can't be made from
// here), served by raw.githubusercontent.com. Only the app uses these; they aren't linked from the website.
const RELEASE_URL = `https://raw.githubusercontent.com/healdz/contour-expeditions/${MANIFEST.release}`;
// Files live in a folder named after the release, so a new release fetches fresh files.
const DIR = `${FS.documentDirectory ?? ""}maps/${MANIFEST.release}/`;

export const areaFor = (slug: string) => AREA[slug];
export const hasMap = (slug: string) => !!AREA[slug] && !!MANIFEST.areas[AREA[slug]];
const files = (area: string) => MANIFEST.areas[area]?.files ?? [];
export const mapMB = (area: string) => Math.max(1, Math.round(files(area).reduce((n, f) => n + f.bytes, 0) / 1e6));

export function mapStyle(slug: string, units: Units): string {
  return JSON.stringify(styleInUnits(STYLES[AREA[slug]], units))
    .replaceAll("{MAP}", "asset://ContourMap.bundle")
    .replaceAll("{MAPFILES}", DIR.replace(/\/$/, ""));
}

// Download state per map area, shared by My Trips and the Map tab.
export type MapState = { state: "checking" | "missing" | "downloading" | "ready" | "error"; pct?: number; msg?: string };
const states: Record<string, MapState> = {};
const listeners = new Set<() => void>();
const set = (area: string, s: MapState) => {
  states[area] = s;
  listeners.forEach((l) => l());
};

async function fileOk(f: MapFile) {
  const info = await FS.getInfoAsync(DIR + f.name);
  return info.exists && !info.isDirectory && (f.bytes ? info.size === f.bytes : info.size > 0);
}

export async function checkMap(area: string) {
  if (Platform.OS === "web" || !MANIFEST.areas[area]) return;
  if (states[area]?.state === "downloading") return;
  try {
    const ok = (await Promise.all(files(area).map(fileOk))).every(Boolean);
    set(area, { state: ok ? "ready" : "missing" });
  } catch {
    set(area, { state: "missing" });
  }
}

// Fetch the area's files that aren't on the phone yet. Safe to call again: a finished file is skipped.
export async function downloadMap(area: string) {
  if (Platform.OS === "web" || !MANIFEST.areas[area] || states[area]?.state === "downloading") return;
  const list = files(area);
  const total = list.reduce((n, f) => n + f.bytes, 0) || 1;
  set(area, { state: "downloading", pct: 0 });
  try {
    await FS.makeDirectoryAsync(DIR, { intermediates: true }).catch(() => {});
    let done = 0;
    for (const f of list) {
      if (await fileOk(f)) {
        done += f.bytes;
        continue;
      }
      const part = DIR + f.name + ".part";
      await FS.deleteAsync(part, { idempotent: true });
      const task = FS.createDownloadResumable(`${RELEASE_URL}/${f.name}`, part, {}, (p) =>
        set(area, { state: "downloading", pct: Math.min(99, ((done + p.totalBytesWritten) / total) * 100) }),
      );
      const res = await task.downloadAsync();
      if (!res || res.status !== 200) throw new Error(`The map server answered ${res?.status ?? "nothing"}.`);
      await FS.moveAsync({ from: part, to: DIR + f.name });
      if (!(await fileOk(f))) throw new Error("The download was incomplete.");
      done += f.bytes;
    }
    // Tidy away files from older releases.
    const root = `${FS.documentDirectory ?? ""}maps/`;
    for (const d of await FS.readDirectoryAsync(root).catch(() => [] as string[]))
      if (d !== MANIFEST.release) await FS.deleteAsync(root + d, { idempotent: true });
    set(area, { state: "ready" });
  } catch (e) {
    set(area, { state: "error", msg: String((e as Error)?.message ?? e) });
  }
}

// The download state of a map area, kept up to date.
export function useMapState(area: string | undefined): MapState {
  const [, tick] = useState(0);
  useEffect(() => {
    const l = () => tick((n) => n + 1);
    listeners.add(l);
    if (area && !states[area]) checkMap(area);
    return () => void listeners.delete(l);
  }, [area]);
  if (Platform.OS === "web") return { state: "ready" };
  return (area && states[area]) || { state: "checking" };
}

function bbox(points: [number, number][], padDeg: number): LngLatBounds {
  let w = 180, s = 90, e = -180, n = -90;
  for (const [lat, lon] of points) {
    w = Math.min(w, lon); e = Math.max(e, lon); s = Math.min(s, lat); n = Math.max(n, lat);
  }
  return [w - padDeg * 1.45, s - padDeg, e + padDeg * 1.45, n + padDeg];
}

const allPoints = (trip: TripContent) => trip.days.flatMap((d) => d.route.map(([lat, lon]) => [lat, lon] as [number, number]));

// The area the map lets you move around in: the downloaded map's own box (15 miles past the route).
export function tripBounds(trip: TripContent): LngLatBounds {
  const box = MANIFEST.areas[AREA[trip.slug]]?.bbox;
  return box && box.length === 4 ? (box as LngLatBounds) : bbox(allPoints(trip), 0.22);
}
