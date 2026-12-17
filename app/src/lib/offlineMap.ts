import { Directory, File, Paths } from "expo-file-system";
import { useEffect, useState } from "react";
import type { TripMap } from "./types";

// Offline topo map. The tiles for a trip (listed in its JSON by tools/app-data/export.py) are downloaded
// to the phone once, as soon as the guest adds their trip, so the map works with no signal on the trail.
// They are stored the way react-native-maps' UrlTile cache reads them: <folder>/{z}/{x}/{y}, no extension.

export type MapStatus = { state: "idle" | "downloading" | "ready" | "error"; done: number; total: number };

const status: Record<string, MapStatus> = {};
const listeners = new Set<() => void>();
const running = new Set<string>();
const emit = () => listeners.forEach((l) => l());

const folder = (m: TripMap) => new Directory(Paths.document, "maps", m.id);
const marker = (m: TripMap) => new File(folder(m), "complete.json");

// The cache folder as react-native-maps wants it: a file:// URL without the trailing slash.
export const tileCachePath = (m: TripMap) => folder(m).uri.replace(/\/$/, "");

export function mapStatus(m: TripMap): MapStatus {
  if (!status[m.id]) {
    let ready = false;
    try {
      ready = marker(m).exists;
    } catch {}
    status[m.id] = { state: ready ? "ready" : "idle", done: ready ? m.tiles.length : 0, total: m.tiles.length };
  }
  return status[m.id];
}

export async function downloadMap(m: TripMap) {
  if (running.has(m.id) || mapStatus(m).state === "ready") return;
  running.add(m.id);
  const set = (s: Partial<MapStatus>) => {
    status[m.id] = { ...mapStatus(m), ...s };
    emit();
  };
  set({ state: "downloading", done: 0 });
  let failed = 0;
  let done = 0;
  const queue = [...m.tiles];
  const worker = async () => {
    for (let t = queue.shift(); t; t = queue.shift()) {
      const [z, x, y] = t;
      try {
        const dir = new Directory(folder(m), `${z}`, `${x}`);
        const file = new File(dir, `${y}`);
        if (!file.exists) {
          dir.create({ intermediates: true, idempotent: true });
          const url = m.template.replace("{z}", `${z}`).replace("{x}", `${x}`).replace("{y}", `${y}`);
          await File.downloadFileAsync(url, file, { idempotent: true });
        }
      } catch {
        failed++;
      }
      done++;
      if (done % 10 === 0 || done === m.tiles.length) set({ done });
    }
  };
  try {
    await Promise.all(Array.from({ length: 6 }, worker));
    // A few missing tiles (a server hiccup) don't stop the map working; many mean no connection.
    if (failed <= m.tiles.length * 0.02) {
      await marker(m).write(JSON.stringify({ tiles: m.tiles.length, failed, at: new Date().toISOString() }));
      set({ state: "ready", done: m.tiles.length });
    } else set({ state: "error" });
  } catch {
    set({ state: "error" });
  } finally {
    running.delete(m.id);
  }
}

export function useMapStatus(m?: TripMap): MapStatus | undefined {
  const [, tick] = useState(0);
  useEffect(() => {
    const l = () => tick((n) => n + 1);
    listeners.add(l);
    return () => {
      listeners.delete(l);
    };
  }, []);
  return m ? mapStatus(m) : undefined;
}
