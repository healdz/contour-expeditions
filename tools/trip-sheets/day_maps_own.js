// Renders the trip sheet's day maps (daymap-N.jpg) in our own map style with headless Chrome.
// Needs the map preview server (see tools/map-builder/README.md): a folder served at http://127.0.0.1:8765 with
// node_modules/maplibre-gl, pmtiles and puppeteer-core, an `app` link to the repo's app folder, a `packs` link to ~/contour-maps-data/packs (the .pmtiles files), and style-<area>.json (the app's style.json with {MAP} replaced by http://127.0.0.1:8765/app/assets/map/ContourMap.bundle and {MAPFILES} by http://127.0.0.1:8765/packs). The server must answer byte-range requests (e.g. npx http-server).
// Usage: node day_maps_own.js <preview folder> <trip config, e.g. daymaps-swiss-via-alpina.json> [CE_DOC folder]
// Optional config fields, for coastal or tall routes: `fit` {pad (px), east (map data's eastern edge: the frame is moved west to
// stay inside it), sea ([west, south] edges of the map data, open sea beyond;
// optionally also [north edge, coast's longitude there])}, `hide` (more map labels to leave out), `skipStops`,
// `full.size` [w, h] and `full.panels` (the full route map as side-by-side maps, each with its own days, title and label sides).
// The config lists the route file, the labelled places, each day's title and label sides, and the notable stops.
const fs = require("fs");
const path = require("path");
const { execFileSync } = require("child_process");

const preview = process.argv[2];
const cfgPath = path.resolve(__dirname, process.argv[3]);
const cfg = JSON.parse(fs.readFileSync(cfgPath, "utf8"));
const DOC = process.argv[4] || process.env.CE_DOC || "/tmp/ce-doc";
const { pts, days } = cfg;
const stops = (cfg.stops ? JSON.parse(fs.readFileSync(path.resolve(path.dirname(cfgPath), cfg.stops), "utf8")) : [])
  .filter((x) => !(cfg.skipStops || []).includes(x.name));
const puppeteer = require(path.join(preview, "node_modules", "puppeteer-core"));
const CHROME = process.env.CHROME || "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
const EXTRA = process.platform === "darwin" ? [] : ["--no-sandbox"];

(async () => {
  const route = JSON.parse(fs.readFileSync(path.resolve(path.dirname(cfgPath), cfg.route), "utf8"));
  const lines = route.map((d) => d.coords.map((c) => [+c[0].toFixed(5), +c[1].toFixed(5)]));
  const lifts = route.map((d) => (d.lift ? d.lift.coords : null));  // cable car rides, drawn as a thin black line
  const tpl = fs.readFileSync(path.join(__dirname, "day_template_own.html"), "utf8");
  const style = JSON.parse(fs.readFileSync(path.join(preview, `style-${cfg.area}.json`), "utf8"));
  const browser = await puppeteer.launch({
    executablePath: CHROME, headless: true,
    args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist", ...EXTRA],
  });
  // Day 0 is the full route map (map.jpg): every day in solid red, every place labelled.
  const SEA = (style.layers.find((l) => l.type === "fill" && l["source-layer"] === "water") || { paint: {} }).paint["fill-color"] || "#c9dde4";
  const panels = cfg.full.panels || [cfg.full];
  const fulls = panels.map((f, i) => [0, f.title, f.sub, f.names || pts.map((p) => p[0]), f.dirs || {}, f.stopDirs || {},
    { name: cfg.full.panels ? `map-${i + 1}` : "map", size: f.size || [1200, 800], days: f.days }]);
  for (const [n, title, sub, names, dirs, sdirs, full] of [...fulls, ...days]) {
    const idx = n ? route.findIndex((d) => (d.day || 0) === n) : -1;  // some trips start walking on Day 2
    const within = (d) => !full || !full.days || full.days.includes(d);
    const fit = { ...(cfg.fit || {}), hide: cfg.hide || [], seaColor: SEA, lines: full && full.days ? route.map((d, i) => i).filter((i) => within(route[i].day)) : null };
    const html = tpl.replace("__STYLE__", `/style-${cfg.area}.json`).replace("__LINES__", JSON.stringify(lines)).replace("__PTS__", JSON.stringify(pts))
      .replace("__DAY__", String(n ? idx + 1 : 0)).replace("__FIT__", JSON.stringify(fit)).replace("__TITLE__", title).replace("__SUB__", n ? sub + " · red dashed line = today's trail" : sub)
      .replace("__NAMES__", JSON.stringify(names)).replace("__DIRS__", JSON.stringify(dirs))
      .replace("__LIFTS__", JSON.stringify(lifts.filter((l, i) => l && (!n || i === idx)))).replace("__SDIRS__", JSON.stringify(sdirs || {})).replace("__STOPS__", JSON.stringify(stops.filter((x) => n ? x.day === n : within(x.day))));
    fs.writeFileSync(path.join(preview, `daymap-${n || full.name}.html`), html);
    const page = await browser.newPage();
    await page.setViewport(n ? { width: 1050, height: 615, deviceScaleFactor: 2 } : { width: full.size[0], height: full.size[1], deviceScaleFactor: 2 });
    page.on("pageerror", (e) => console.error("page error:", e.message));
    await page.goto(`http://127.0.0.1:8765/daymap-${n || full.name}.html`, { waitUntil: "load" });
    await page.waitForFunction(() => document.title === "ready", { timeout: 120000 });
    const name = n ? `daymap-${n}` : full.name;
    const png = path.join(DOC, `${name}.png`);
    await page.screenshot({ path: png });
    if (process.platform === "darwin") {
      execFileSync("sips", ["-s", "format", "jpeg", "-s", "formatOptions", "82", png, "--out", path.join(DOC, `${name}.jpg`)], { stdio: "ignore" });
    } else {  // no sips outside macOS (e.g. a cloud session): convert with Pillow
      execFileSync("python3", ["-I", "-c", "import sys; from PIL import Image; Image.open(sys.argv[1]).convert('RGB').save(sys.argv[2], quality=82)", png, path.join(DOC, `${name}.jpg`)]);
    }
    fs.unlinkSync(png);
    await page.close();
    console.log("day", n, "done");
  }
  await browser.close();
  if (cfg.full.panels) {  // join the panels, with a white gap between them
    execFileSync("python3", ["-I", "-c", `import sys
from PIL import Image
ims = [Image.open(p) for p in sys.argv[2:]]
gap = 24
out = Image.new("RGB", (sum(i.width for i in ims) + gap * (len(ims) - 1), max(i.height for i in ims)), "white")
x = 0
for i in ims:
    out.paste(i, (x, 0)); x += i.width + gap
out.save(sys.argv[1], quality=85)`, path.join(DOC, "map.jpg"), ...fulls.map((f) => path.join(DOC, `${f[6].name}.jpg`))]);
  }
})().catch((e) => { console.error(e); process.exit(1); });
