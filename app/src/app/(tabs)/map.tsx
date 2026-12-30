import Feather from "@expo/vector-icons/Feather";
import { Camera, type CameraRef, GeoJSONSource, Layer, Map, type MapRef, Marker, UserLocation } from "@maplibre/maplibre-react-native";
import * as Location from "expo-location";
import { useEffect, useMemo, useRef, useState } from "react";
import { Pressable, ScrollView, StyleSheet, Text, View, useWindowDimensions } from "react-native";
import { DayOverview } from "../../components/DayOverview";
import { JunctionCard } from "../../components/JunctionCard";
import { StopCard } from "../../components/StopCard";
import { type Stop, stopIcon, stopsFor } from "../../lib/stops";
import { type Junction, junctionsFor } from "../../lib/junctions";
import { ElevationProfile } from "../../components/ElevationProfile";
import { Emergency } from "../../components/Emergency";
import { NoContent, NoTrip } from "../../components/NoTrip";
import { Chips } from "../../components/ui";
import { useTripContent } from "../../lib/content";
import { progressOn } from "../../lib/geo";
import { areaFor, downloadMap, hasMap, mapMB, mapStyle, tripBounds, useMapState } from "../../lib/offlineMap";
import { useStore } from "../../lib/store";
import { colors, dayColors, fonts } from "../../lib/theme";
import { fmtClimb, fmtFar, fmtM, scaleBar } from "../../lib/units";
import type { TripContent } from "../../lib/types";

// The route map: our own topo map with the route on top, pinch to zoom and drag to move.
// The map is downloaded to the phone when the trip code is added (lib/offlineMap.ts), and GPS works with no signal,
// so the map, route and blue location dot all work in airplane mode.
export default function MapScreen() {
  const { activeBooking } = useStore();
  const trip = useTripContent(activeBooking?.trip);
  if (!activeBooking) return <NoTrip what="route map" />;
  if (!trip || !hasMap(trip.slug)) return <NoContent name={activeBooking.tripName} />;
  return <MapGate key={trip.slug} trip={trip} start={activeBooking.start} />;
}

// Until the trip's map is on the phone, offer the download (it starts by itself when the code is added).
function MapGate({ trip, start }: { trip: TripContent; start: string }) {
  const { units } = useStore();
  const area = areaFor(trip.slug);
  const map = useMapState(area);
  if (map.state === "ready") return <TripMap trip={trip} start={start} />;
  if (map.state === "checking") return <View style={{ flex: 1, backgroundColor: colors.mist }} />;
  return (
    <View style={st.gate}>
      <Feather name={map.state === "error" ? "wifi-off" : "map"} size={36} color={colors.red} />
      <Text style={st.gateTitle}>{map.state === "downloading" ? "Downloading your trip map" : "Download your trip map"}</Text>
      <Text style={st.gateText}>
        The topo map covers the whole route and {units === "metric" ? "24 km" : "15 miles"} around it, and works with no signal once it's on your phone.
        {" "}Approx. {mapMB(area)} MB, best on wifi before you leave home.
      </Text>
      {map.state === "downloading" ? (
        <View style={{ alignSelf: "stretch" }}>
          <View style={st.bar}>
            <View style={[st.barFill, { width: `${Math.max(3, map.pct ?? 0)}%` }]} />
          </View>
          <Text style={st.gateSmall}>{Math.round(map.pct ?? 0)}% · you can keep using the app meanwhile</Text>
        </View>
      ) : (
        <>
          {map.state === "error" ? <Text style={st.gateError}>The download didn't finish. Check your connection and try again.</Text> : null}
          <Pressable style={st.gateBtn} onPress={() => downloadMap(area)}>
            <Feather name="download" size={16} color="#fff" />
            <Text style={st.gateBtnText}>{map.state === "error" ? "TRY AGAIN" : "DOWNLOAD MAP"}</Text>
          </Pressable>
        </>
      )}
    </View>
  );
}

function boundsOfDays(trip: TripContent, days: number[] | null): [number, number, number, number] {
  let w = 180, s = 90, e = -180, n = -90;
  for (const d of trip.days) {
    if (days && !days.includes(d.n)) continue;
    for (const [lat, lon] of [...(d.lift?.coords ?? []), ...d.route]) {
      w = Math.min(w, lon); e = Math.max(e, lon); s = Math.min(s, lat); n = Math.max(n, lat);
    }
  }
  return [w, s, e, n];
}

function TripMap({ trip, start }: { trip: TripContent; start: string }) {
  const { units } = useStore();
  const camera = useRef<CameraRef>(null);
  const map = useRef<MapRef>(null);
  const zoomBy = async (dz: number) => {
    const z = (await map.current?.getZoom()) ?? 12;
    setFollow(false);
    camera.current?.zoomTo(Math.max(8, Math.min(17, z + dz)), { duration: 250 });
  };
  const [focus, setFocus] = useState("all");
  const [profileDay, setProfileDay] = useState<number | null>(null);
  const [scrubAt, setScrubAt] = useState<[number, number] | null>(null);
  const [overview, setOverview] = useState(false);
  const [junction, setJunction] = useState<Junction | null>(null);
  const [stop, setStop] = useState<Stop | null>(null);
  const stops = useMemo(() => stopsFor(trip.slug), [trip.slug]);
  const junctions = useMemo(() => junctionsFor(trip.slug), [trip.slug]);
  const { height: screenH } = useWindowDimensions();
  const [follow, setFollow] = useState(false);
  const [here, setHere] = useState<{ lat: number; lon: number; acc: number } | null>(null);
  const [locMsg, setLocMsg] = useState("");
  const [sos, setSos] = useState(false);

  useEffect(() => {
    let sub: Location.LocationSubscription | undefined;
    (async () => {
      const { status } = await Location.requestForegroundPermissionsAsync();
      if (status !== "granted") {
        setLocMsg("Turn on location for this app in Settings to see where you are.");
        return;
      }
      sub = await Location.watchPositionAsync({ accuracy: Location.Accuracy.High, distanceInterval: 10 }, (p) =>
        setHere({ lat: p.coords.latitude, lon: p.coords.longitude, acc: p.coords.accuracy ?? 30 }),
      );
    })().catch(() => setLocMsg("Location isn't available on this device."));
    return () => sub?.remove();
  }, []);

  const style = useMemo(() => mapStyle(trip.slug, units), [trip.slug, units]);
  // Where the map is now. Changing units swaps the map's height labels, which means drawing the map again: it opens at the same spot.
  const [view, setView] = useState<{ center: [number, number]; zoom: number } | null>(null);
  const scale = view ? scaleBar((40075016.7 * Math.cos((view.center[1] * Math.PI) / 180)) / (512 * 2 ** view.zoom), 100, units) : null;

  // On a loop trip, part of a day can retrace an earlier one: shift each line to the right of the walking direction
  // so both colours show side by side.
  const loop = trip.loop || trip.days.some((d) => d.lift?.after);
  const routeData = useMemo<GeoJSON.FeatureCollection>(
    () => ({
      type: "FeatureCollection",
      features: trip.days.map((d, i) => ({
        type: "Feature",
        properties: { day: d.n, color: dayColors[i % dayColors.length], offset: loop ? 2.5 : 0 },
        geometry: { type: "LineString", coordinates: d.route.map(([lat, lon]) => [lon, lat]) },
      })),
    }),
    [trip],
  );

  // Cable car rides at the start or end of a day (dashed black, so nobody takes them for a trail).
  const liftData = useMemo<GeoJSON.FeatureCollection>(
    () => ({
      type: "FeatureCollection",
      features: trip.days.flatMap((d) =>
        d.lift
          ? [{ type: "Feature" as const, properties: { day: d.n }, geometry: { type: "LineString" as const, coordinates: d.lift.coords.map(([lat, lon]) => [lon, lat]) } }]
          : [],
      ),
    }),
    [trip],
  );

  const fit = (k: string) =>
    camera.current?.fitBounds(boundsOfDays(trip, k === "all" ? null : [Number(k)]), {
      padding: { top: 50, bottom: 50, left: 40, right: 70 },
      duration: 600,
    });

  // Picking a day (a chip, or tapping its line on the map) zooms to it and opens its elevation profile.
  const pick = (k: string) => {
    setFollow(false);
    setFocus(k);
    setScrubAt(null);
    setOverview(false);
    setJunction(null);
    setStop(null);
    setProfileDay(k === "all" ? null : Number(k));
    setTimeout(() => fit(k), 80); // after the map has resized for the profile panel
  };

  const scrubData = useMemo<GeoJSON.FeatureCollection>(
    () => ({
      type: "FeatureCollection",
      features: scrubAt ? [{ type: "Feature", properties: {}, geometry: { type: "Point", coordinates: [scrubAt[1], scrubAt[0]] } }] : [],
    }),
    [scrubAt],
  );
  const junctionData = useMemo<GeoJSON.FeatureCollection>(
    () => ({
      type: "FeatureCollection",
      features: junctions.map((j) => ({
        type: "Feature",
        properties: { day: j.day, n: j.n, color: dayColors[Math.max(0, trip.days.findIndex((d) => d.n === j.day)) % dayColors.length] },
        geometry: { type: "Point", coordinates: [j.lon, j.lat] },
      })),
    }),
    [junctions, trip],
  );
  const junctionColor = junction ? dayColors[Math.max(0, trip.days.findIndex((d) => d.n === junction.day)) % dayColors.length] : colors.ink;
  const profile = profileDay ? trip.days.find((d) => d.n === profileDay) : undefined;
  const profileColor = dayColors[Math.max(0, trip.days.findIndex((d) => d.n === profileDay)) % dayColors.length];

  // Which day's route is the guest nearest to, and how much is left of it.
  let status: string | null = null;
  if (here) {
    // Where two days share a trail, go by today's date.
    const [y, m, dd] = start.split("-").map(Number);
    const today = Math.round((new Date().setHours(0, 0, 0, 0) - new Date(y, m - 1, dd).getTime()) / 864e5) + 1;
    const onToday = (x: { d: { n: number }; p: { offRouteM: number } }) => (x.d.n === today && x.p.offRouteM < 150 ? 1 : 0);
    const best = trip.days
      .map((d) => ({ d, p: progressOn(d.route, [here.lat, here.lon]) }))
      .sort((a, b) => onToday(b) - onToday(a) || a.p.offRouteM - b.p.offRouteM)[0];
    if (best.p.offRouteM > 2000) status = `You're ${fmtFar(best.p.offRouteM, units)} from the route.`;
    else
      status =
        `Day ${best.d.n}: ${fmtFar(best.p.leftM, units)} and approx. ${fmtClimb(best.p.upM, units)} to ${best.d.lift?.after ? best.d.lift.from : best.d.stops[best.d.stops.length - 1]}` +
        (best.p.offRouteM > 150 ? ` · ${fmtM(best.p.offRouteM, units)} off the route` : "");
  }

  const [w, s, e, n] = tripBounds(trip);

  return (
    <View style={{ flex: 1 }}>
      <View style={st.controls}>
        <ScrollView horizontal showsHorizontalScrollIndicator={false}>
          <Chips
            value={follow ? "" : focus}
            onChange={pick}
            options={[{ key: "all", label: "Whole route" }, ...trip.days.map((d) => ({ key: `${d.n}`, label: `Day ${d.n}` }))]}
          />
        </ScrollView>
      </View>

      <View style={{ flex: 1 }}>
        <Map
          key={units}
          ref={map}
          style={{ flex: 1 }}
          mapStyle={style}
          logo={false}
          attribution
          attributionPosition={{ bottom: 8, left: 8 }}
          compass
          compassPosition={{ top: 12, right: 12 }}
          onRegionDidChange={(ev) => setView({ center: ev.nativeEvent.center as [number, number], zoom: ev.nativeEvent.zoom })}
        >
          <Camera
            ref={camera}
            initialViewState={view ?? { bounds: boundsOfDays(trip, null), padding: { top: 50, bottom: 50, left: 40, right: 40 } }}
            minZoom={8}
            maxZoom={17}
            maxBounds={[w, s, e, n]}
            trackUserLocation={follow ? "heading" : undefined}
            onTrackUserLocationChange={(ev) => !ev.nativeEvent.trackUserLocation && setFollow(false)}
          />
          <GeoJSONSource id="lifts" data={liftData}>
            <Layer id="lift-casing" type="line" paint={{ "line-color": "#ffffff", "line-width": 7, "line-opacity": 0.9 }} />
            <Layer id="lift-line" type="line" paint={{ "line-color": colors.ink, "line-width": 3.5, "line-dasharray": [1, 1] }} />
          </GeoJSONSource>
          <GeoJSONSource
            id="route"
            data={routeData}
            hitbox={{ top: 22, bottom: 22, left: 22, right: 22 }}
            onPress={(e) => {
              const day = e.nativeEvent.features?.[0]?.properties?.day;
              if (day) pick(`${day}`);
            }}
          >
            <Layer id="route-casing" type="line" paint={{ "line-color": "#ffffff", "line-width": 8, "line-opacity": 0.9, "line-offset": ["get", "offset"] }} layout={{ "line-join": "round", "line-cap": "round" }} />
            <Layer
              id="route-line"
              type="line"
              paint={{
                "line-color": ["get", "color"],
                "line-width": 4.5,
                "line-offset": ["get", "offset"],
                "line-opacity": focus === "all" || follow ? 1 : ["case", ["==", ["get", "day"], Number(focus)], 1, 0.3],
              }}
              layout={{ "line-join": "round", "line-cap": "round" }}
            />
          </GeoJSONSource>
          {trip.points.map((p) => {
            const hut = /^(Night|Start|Finish)/.test(p.name);
            const label = p.name.replace(/^Night \d: /, "").replace(/^(Start|Finish|Start and finish): /, "");
            return (
              <Marker key={p.name} id={p.name} lngLat={[p.lon, p.lat]} anchor="left" offset={[-7, 0]}>
                <View style={st.pin}>
                  <View style={[st.dot, hut ? st.dotHut : st.dotPass]} />
                  <Text style={st.pinText}>{label}</Text>
                </View>
              </Marker>
            );
          })}
          {stops
            .filter((x) => focus === "all" || x.day === Number(focus))
            .map((x) => (
              <Marker key={x.name} id={x.name} lngLat={[x.lon, x.lat]} anchor="center">
                <Pressable
                  onPress={() => { setOverview(false); setJunction(null); setStop(x); }}
                  hitSlop={10}
                  accessibilityLabel={x.name}
                  style={st.stopPin}
                >
                  <Feather name={stopIcon[x.kind]} size={13} color="#fff" />
                </Pressable>
              </Marker>
            ))}
          <UserLocation accuracy heading />
          <GeoJSONSource
            id="junctions"
            data={junctionData}
            hitbox={{ top: 14, bottom: 14, left: 14, right: 14 }}
            onPress={(e) => {
              e.stopPropagation?.();
              const p = e.nativeEvent.features?.[0]?.properties;
              const j = p ? junctions.find((x) => x.day === p.day && x.n === p.n) : undefined;
              if (j) {
                setOverview(false);
                setStop(null);
                setJunction(j);
              }
            }}
          >
            <Layer
              id="junction-dot"
              type="circle"
              minzoom={focus === "all" ? 12 : 10}
              filter={focus === "all" ? ["literal", true] : ["==", ["get", "day"], Number(focus)]}
              paint={{
                "circle-radius": ["interpolate", ["linear"], ["zoom"], 11, 7, 15, 11],
                "circle-color": ["get", "color"],
                "circle-stroke-color": "#ffffff",
                "circle-stroke-width": 2.5,
              }}
            />
            <Layer
              id="junction-num"
              type="symbol"
              minzoom={focus === "all" ? 12 : 10}
              filter={focus === "all" ? ["literal", true] : ["==", ["get", "day"], Number(focus)]}
              layout={{
                "text-field": ["to-string", ["get", "n"]],
                "text-font": ["Inter SemiBold"],
                "text-size": ["interpolate", ["linear"], ["zoom"], 11, 9, 15, 12],
                "text-allow-overlap": true,
                "text-ignore-placement": true,
              }}
              paint={{ "text-color": "#ffffff" }}
            />
          </GeoJSONSource>
          <GeoJSONSource id="scrub" data={scrubData}>
            <Layer
              id="scrub-dot"
              type="circle"
              paint={{ "circle-radius": 11, "circle-color": profileColor, "circle-stroke-color": "#ffffff", "circle-stroke-width": 4 }}
            />
          </GeoJSONSource>
        </Map>

        {/* Our own scale bar: the map's built-in one follows the phone's settings, not the switch in the header. */}
        {scale ? (
          <View style={st.scale} pointerEvents="none">
            <Text style={st.scaleText}>{scale.label}</Text>
            <View style={{ width: scale.px, height: 4, backgroundColor: colors.ink, borderWidth: 1, borderColor: "#fff" }} />
          </View>
        ) : null}

        <View style={st.fabs}>
          <View style={st.zoom}>
            <Pressable style={st.zoomBtn} onPress={() => zoomBy(1)} accessibilityLabel="Zoom in">
              <Feather name="plus" size={20} color={colors.ink} />
            </Pressable>
            <View style={{ height: 1, backgroundColor: colors.line }} />
            <Pressable style={st.zoomBtn} onPress={() => zoomBy(-1)} accessibilityLabel="Zoom out">
              <Feather name="minus" size={20} color={colors.ink} />
            </Pressable>
          </View>
          <Pressable
            style={[st.fab, follow && { backgroundColor: "#2f6db5" }]}
            onPress={() => setFollow(!follow)}
            accessibilityLabel="Follow my location"
          >
            <Feather name="navigation" size={20} color={follow ? "#fff" : colors.ink} />
          </Pressable>
          <Pressable style={[st.fab, { backgroundColor: colors.red }]} onPress={() => setSos(true)} accessibilityLabel="Emergency numbers">
            <Text style={st.sosText}>SOS</Text>
          </Pressable>
        </View>
        {stop ? <StopCard s={stop} onClose={() => setStop(null)} /> : null}
        {junction ? <JunctionCard j={junction} color={junctionColor} onClose={() => setJunction(null)} /> : null}
        {profile && overview ? <DayOverview day={profile} color={profileColor} stops={stops.filter((x) => x.day === profile.n)} onClose={() => setOverview(false)} /> : null}
      </View>

      {profile ? (
        <View style={{ height: Math.round(screenH * 0.3) }}>
          <ElevationProfile
            day={profile}
            color={profileColor}
            points={trip.points}
            onScrub={setScrubAt}
            onClose={() => pick("all")}
            onTitlePress={() => setOverview(!overview)}
            overviewOpen={overview}
          />
        </View>
      ) : null}

      <View style={st.status}>
        <Text style={st.statusText}>{status ?? (locMsg || "Finding your location…")}</Text>
      </View>

      {sos ? <Emergency trip={trip.emergency} onClose={() => setSos(false)} here={here} /> : null}
    </View>
  );
}

const st = StyleSheet.create({
  controls: { paddingHorizontal: 12, paddingTop: 10, backgroundColor: colors.paper },
  pin: { flexDirection: "row", alignItems: "center", gap: 4 },
  stopPin: {
    width: 26, height: 26, borderRadius: 13, backgroundColor: colors.red, borderWidth: 2, borderColor: "#fff",
    alignItems: "center", justifyContent: "center",
  },
  dot: { width: 14, height: 14, borderRadius: 7, borderWidth: 2.5, borderColor: colors.ink },
  dotHut: { backgroundColor: colors.ink, borderColor: "#fff" },
  dotPass: { backgroundColor: "#fff" },
  pinText: {
    fontFamily: fonts.bodyBold, fontSize: 12, color: colors.ink, backgroundColor: "rgba(255,255,255,0.85)",
    paddingHorizontal: 4, paddingVertical: 1, borderRadius: 3, overflow: "hidden",
  },
  scale: { position: "absolute", left: 12, top: 12, alignItems: "flex-start" },
  scaleText: { fontFamily: fonts.bodyBold, fontSize: 11, color: colors.ink, backgroundColor: "rgba(255,255,255,0.85)", paddingHorizontal: 3, borderRadius: 2, marginBottom: 2 },
  fabs: { position: "absolute", right: 12, bottom: 34, gap: 10 },
  fab: {
    width: 48, height: 48, borderRadius: 24, backgroundColor: colors.paper, alignItems: "center", justifyContent: "center",
    shadowColor: "#000", shadowOpacity: 0.2, shadowRadius: 4, shadowOffset: { width: 0, height: 2 }, elevation: 3,
  },
  zoom: {
    width: 48, borderRadius: 24, backgroundColor: colors.paper, overflow: "hidden",
    shadowColor: "#000", shadowOpacity: 0.2, shadowRadius: 4, shadowOffset: { width: 0, height: 2 }, elevation: 3,
  },
  zoomBtn: { height: 46, alignItems: "center", justifyContent: "center" },
  sosText: { fontFamily: fonts.headingBold, color: "#fff", fontSize: 14, letterSpacing: 1 },
  gate: { flex: 1, alignItems: "center", justifyContent: "center", padding: 28, gap: 12, backgroundColor: colors.mist },
  gateTitle: { fontFamily: fonts.headingBold, fontSize: 22, color: colors.ink, textTransform: "uppercase", textAlign: "center" },
  gateText: { fontFamily: fonts.body, fontSize: 15, lineHeight: 22, color: colors.ink, textAlign: "center" },
  gateSmall: { fontFamily: fonts.body, fontSize: 13, color: colors.muted, textAlign: "center", marginTop: 8 },
  gateError: { fontFamily: fonts.bodyMedium, fontSize: 14, color: colors.red, textAlign: "center" },
  gateBtn: { flexDirection: "row", alignItems: "center", gap: 8, backgroundColor: colors.ink, paddingVertical: 13, paddingHorizontal: 22, borderRadius: 3, marginTop: 4 },
  gateBtnText: { fontFamily: fonts.heading, fontSize: 14, letterSpacing: 1.2, color: "#fff" },
  bar: { height: 10, borderRadius: 5, backgroundColor: colors.line, overflow: "hidden", marginTop: 6 },
  barFill: { height: 10, backgroundColor: colors.red },
  status: { padding: 12, backgroundColor: colors.ink },
  statusText: { fontFamily: fonts.bodyMedium, color: "#fff", fontSize: 13 },
});
