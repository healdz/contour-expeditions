import type { StyleSpecification } from "@maplibre/maplibre-react-native";

// Miles and feet, or kilometres and metres (owner, 2026-12-30). All trip content is written in metric; this file turns it into
// miles, feet, pounds and ounces when the guest picks that. The switch is in the header of every screen.
export type Units = "metric" | "imperial";

const MI = 0.621371;
const FT = 3.28084;
const LB = 2.20462;
const OZ = 33.814;

// Until the guest picks: miles for phones set to a country that hikes in miles and feet, kilometres everywhere else.
export function defaultUnits(): Units {
  try {
    return /[-_](US|LR|MM)\b/i.test(Intl.DateTimeFormat().resolvedOptions().locale) ? "imperial" : "metric";
  } catch {
    return "metric";
  }
}

// Feet to the nearest 10, like the website, and miles to one decimal for anything walked in a day, like the elevation profile.
const feet = (m: number) => (Math.abs(m) < 30 ? Math.round(m * FT) : Math.round((m * FT) / 10) * 10);
const miles = (km: number) => {
  const v = km * MI;
  return km < 30 ? Math.round(v * 10) / 10 : v < 1000 ? Math.round(v) : Math.round(v / 100) * 100;
};
const num = (n: number) => n.toLocaleString("en-US", { maximumFractionDigits: 1 });

// ---- Live figures (map, elevation profile, cards) ----

// A distance along the route, always with one decimal.
export const fmtKm = (km: number, u: Units) => (u === "metric" ? `${km.toFixed(1)} km` : `${(km * MI).toFixed(1)} mi`);
// A distance to go: whole numbers once it's long.
export const fmtFar = (m: number, u: Units) => {
  const v = u === "metric" ? m / 1000 : (m / 1000) * MI;
  return `${v >= 10 ? Math.round(v) : v.toFixed(1)} ${u === "metric" ? "km" : "mi"}`;
};
// A height, a climb or a short distance.
export const fmtM = (m: number, u: Units) => (u === "metric" ? `${num(Math.round(m))} m` : `${num(feet(m))} ft`);
export const fmtClimb = (m: number, u: Units) =>
  u === "metric" ? `+${num(Math.round(m / 10) * 10)} m` : `+${num(Math.round((m * FT) / 10) * 10)} ft`;

// The line widths for a map scale bar: the longest round distance that fits in maxPx.
export function scaleBar(metresPerPx: number, maxPx: number, u: Units) {
  const imp = u === "imperial";
  const steps: [number, string][] = imp
    ? [...[50, 100, 200, 500, 1000, 2000].map((f): [number, string] => [f / FT, `${num(f)} ft`]),
       ...[0.5, 1, 2, 5, 10, 20, 50, 100].map((x): [number, string] => [(x / MI) * 1000, `${x} mi`])]
    : [...[20, 50, 100, 200, 500].map((x): [number, string] => [x, `${x} m`]),
       ...[1, 2, 5, 10, 20, 50, 100, 200].map((x): [number, string] => [x * 1000, `${x} km`])];
  const [m, label] = [...steps].reverse().find(([x]) => x / metresPerPx <= maxPx) ?? steps[0];
  return { px: m / metresPerPx, label };
}

// Gridlines and distance marks for the elevation profile, in round numbers of the guest's units (at = metres).
export function profileTicks(lo: number, hi: number, total: number, u: Units) {
  const k = u === "metric" ? 1 : FT;
  const span = (hi - lo) * k;
  const step = u === "metric" ? (span > 1200 ? 500 : span > 500 ? 200 : 100) : span > 4500 ? 2000 : span > 2200 ? 1000 : span > 1100 ? 500 : 250;
  const heights: { at: number; label: string }[] = [];
  for (let e = Math.ceil((lo * k) / step) * step; e <= hi * k; e += step) heights.push({ at: e / k, label: num(e) });
  const one = u === "metric" ? 1000 : 1000 / MI;
  const far = total / one;
  const by = u === "metric" ? (far > 15 ? 5 : far > 6 ? 2 : 1) : far > 12 ? 3 : far > 5 ? 2 : 1;
  const distances: { at: number; label: string }[] = [];
  for (let d = by; d < far * 0.93; d += by) distances.push({ at: d * one, label: `${d} ${u === "metric" ? "km" : "mi"}` });
  return { heights, distances };
}

// ---- Written text ----

const N = "\\d[\\d,]*(?:\\.\\d+)?";
// "39 km (24 miles)": both are written out, so drop the miles and convert the rest like any other figure.
const BOTH = new RegExp(`(${N}) km \\((${N}) (?:miles|mi)\\)`, "g");
// One figure or a pair ("8–10 kg", "3 to 3.5 km", "+1,000 / −600 m"), then its unit.
const FIGURE = new RegExp(
  `(?<![\\d.,A-Za-z])(${N})(?:(\\s?[-–]\\s?|\\s(?:to|or|and)\\s|\\s/\\s)([+−-]?)(${N}))?([\\s-]?)(km|kilomet(?:re|er)s?|m|met(?:re|er)s?|kg|lit(?:re|er)s?)(?![A-Za-z²³/])`,
  "g",
);

const ROUGHLY = /\b(?:above|below|nearly|almost|more than|toward) $/;

export function convertText(text: string, u: Units): string {
  text = text.replace(BOTH, "$1 km");
  if (u === "metric") return text;
  // Words in “quotation marks” are what a signpost says, so they stay as they are on the sign.
  return text
    .split(/(“[^”]*”)/)
    .map((part) => (part.startsWith("“") ? part : toImperial(part)))
    .join("");
}

function toImperial(text: string) {
  return text.replace(FIGURE, (all, a: string, sep: string | undefined, sign: string, b: string | undefined, gap: string, unit: string, at: number, whole: string) => {
    const x = Number(a.replace(/,/g, ""));
    const y = b === undefined ? undefined : Number(b.replace(/,/g, ""));
    let fn: (n: number) => number;
    let to: string;
    if (/^k(m|ilo)/.test(unit)) [fn, to] = [y !== undefined && y >= 16 ? (n) => Math.round(n * MI) : miles, gap === "-" ? "mile" : "mi"];
    else if (unit === "kg") [fn, to] = [(n) => Math.round(n * LB), "lb"];
    else if (unit.startsWith("l")) {
      // Backpacks are sold in litres everywhere, so only drinking water changes (1.5 litres = 50 oz, as on US bottles).
      if (Math.max(x, y ?? 0) >= 10) return all;
      [fn, to] = [(n) => Math.round((n * OZ) / 5) * 5, "oz"];
    } else {
      // "Passes above 5,000 m" and "6,000-metre peaks" are round figures, so they stay round in feet.
      const round = x >= 1000 && (gap === "-" || ROUGHLY.test(whole.slice(0, at)) || whole.slice(at + all.length).startsWith(" or more"));
      [fn, to] = [round ? (n) => Math.round((n * FT) / 100) * 100 : feet, gap === "-" ? "foot" : "ft"];
    }
    return `${num(fn(x))}${y === undefined ? "" : `${sep}${sign}${num(fn(y))}`}${gap || " "}${to}`;
  });
}

// Every piece of text in a trip, converted. Routes, links and keys are passed through untouched.
const SKIP = new Set(["route", "coords", "url", "image", "hero", "book", "slug", "key", "price"]);
const cache = new WeakMap<object, Partial<Record<Units, unknown>>>();
function walk(x: unknown, u: Units): unknown {
  if (typeof x === "string") return convertText(x, u);
  if (Array.isArray(x)) return x.map((v) => walk(v, u));
  if (x && typeof x === "object") return Object.fromEntries(Object.entries(x).map(([k, v]) => [k, SKIP.has(k) ? v : walk(v, u)]));
  return x;
}
export function inUnits<T extends object>(content: T, u: Units): T {
  const hit = cache.get(content) ?? {};
  if (!hit[u]) {
    hit[u] = walk(content, u);
    cache.set(content, hit);
  }
  return hit[u] as T;
}

// The topo map's own height labels (contour lines, passes and peaks).
export function styleInUnits<T extends object>(style: T, u: Units): T {
  if (u === "metric") return style;
  const ft = ["to-string", ["*", 10, ["round", ["/", ["*", ["to-number", ["get", "ele"]], FT], 10]]]];
  const swap = (x: unknown): unknown => {
    if (!Array.isArray(x)) return x;
    if (JSON.stringify(x) === '["to-string",["get","ele"]]') return ft;
    if (x[0] === "concat") return x.map((v) => (v === " m" ? " ft" : swap(v)));
    return x.map(swap);
  };
  const s = style as unknown as StyleSpecification;
  return {
    ...s,
    layers: s.layers.map((l) => {
      const layout = l.layout as Record<string, unknown> | undefined;
      if (!layout?.["text-field"]) return l;
      let field = swap(layout["text-field"]);
      // Contour lines have no unit on the map in metres; in feet they do, so a figure like 6560 is clear.
      if (l.id === "contour-label") field = ["concat", field, " ft"];
      return { ...l, layout: { ...layout, "text-field": field } };
    }),
  } as unknown as T;
}
