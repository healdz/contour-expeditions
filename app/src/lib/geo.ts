import type { RoutePoint } from "./types";

const R = 6371000;
const rad = (d: number) => (d * Math.PI) / 180;

export function distanceM(a: [number, number], b: [number, number]) {
  const dLat = rad(b[0] - a[0]);
  const dLon = rad(b[1] - a[1]);
  const h = Math.sin(dLat / 2) ** 2 + Math.cos(rad(a[0])) * Math.cos(rad(b[0])) * Math.sin(dLon / 2) ** 2;
  return 2 * R * Math.asin(Math.sqrt(h));
}

// Where the guest is relative to a route: how far off it, and the distance and climb left to the end.
export function progressOn(route: RoutePoint[], here: [number, number]) {
  let best = 0;
  let bestD = Infinity;
  route.forEach((p, i) => {
    const d = distanceM(here, [p[0], p[1]]);
    if (d < bestD) {
      bestD = d;
      best = i;
    }
  });
  let left = 0;
  let up = 0;
  for (let i = best; i < route.length - 1; i++) {
    left += distanceM([route[i][0], route[i][1]], [route[i + 1][0], route[i + 1][1]]);
    up += Math.max(0, route[i + 1][2] - route[i][2]);
  }
  return { offRouteM: bestD, leftM: left, upM: up, index: best };
}

export type Bounds = { minLat: number; maxLat: number; minLon: number; maxLon: number };

export function boundsOf(points: [number, number][], padFrac = 0.08): Bounds {
  let minLat = 90, maxLat = -90, minLon = 180, maxLon = -180;
  for (const [la, lo] of points) {
    minLat = Math.min(minLat, la); maxLat = Math.max(maxLat, la);
    minLon = Math.min(minLon, lo); maxLon = Math.max(maxLon, lo);
  }
  const pLat = (maxLat - minLat) * padFrac || 0.005;
  const pLon = (maxLon - minLon) * padFrac || 0.005;
  return { minLat: minLat - pLat, maxLat: maxLat + pLat, minLon: minLon - pLon, maxLon: maxLon + pLon };
}

// Fit the bounds into a width x height box (keeping true proportions) and return a projector.
export function projector(b: Bounds, width: number, height: number) {
  const k = Math.cos(rad((b.minLat + b.maxLat) / 2));
  const spanX = (b.maxLon - b.minLon) * k;
  const spanY = b.maxLat - b.minLat;
  const scale = Math.min(width / spanX, height / spanY);
  const offX = (width - spanX * scale) / 2;
  const offY = (height - spanY * scale) / 2;
  return {
    scale,
    toXY: (lat: number, lon: number): [number, number] => [offX + (lon - b.minLon) * k * scale, offY + (b.maxLat - lat) * scale],
    metresPerPx: 110540 / scale,
  };
}

export const km = (m: number) => (m >= 10000 ? `${Math.round(m / 1000)} km` : `${(m / 1000).toFixed(1)} km`);
