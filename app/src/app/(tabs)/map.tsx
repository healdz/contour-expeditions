import Feather from "@expo/vector-icons/Feather";
import * as Location from "expo-location";
import { useEffect, useMemo, useRef, useState } from "react";
import { Linking, Pressable, ScrollView, StyleSheet, Text, View } from "react-native";
import MapView, { Marker, Polyline, UrlTile } from "react-native-maps";
import { NoContent, NoTrip } from "../../components/NoTrip";
import { Chips } from "../../components/ui";
import { tripContent } from "../../lib/content";
import { km, progressOn } from "../../lib/geo";
import { downloadMap, tileCachePath, useMapStatus } from "../../lib/offlineMap";
import { useStore } from "../../lib/store";
import { colors, dayColors, fonts } from "../../lib/theme";

const EDGE = { top: 50, right: 40, bottom: 50, left: 40 };

// Route map on swisstopo's topographic map. The map tiles are downloaded to the phone when the trip is
// added (lib/offlineMap.ts) and the phone's GPS works with no signal, so the map, the route and the blue
// "you are here" dot all work in airplane mode.
export default function MapScreen() {
  const { activeBooking } = useStore();
  const trip = activeBooking ? tripContent(activeBooking.trip) : undefined;
  const mapRef = useRef<MapView>(null);
  const [focus, setFocus] = useState("all");
  const [here, setHere] = useState<{ lat: number; lon: number; acc: number } | null>(null);
  const [locMsg, setLocMsg] = useState("");
  const [sos, setSos] = useState(false);
  const [follow, setFollow] = useState(false);
  const offline = useMapStatus(trip?.map);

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

  // Start (or resume) the offline map download if it isn't on the phone yet.
  useEffect(() => {
    if (trip?.map && offline?.state === "idle") downloadMap(trip.map);
  }, [trip?.map, offline?.state]);

  const coords = useMemo(() => {
    if (!trip) return [];
    const days = focus === "all" ? trip.days : trip.days.filter((d) => `${d.n}` === focus);
    return days.flatMap((d) => d.route.map((p) => ({ latitude: p[0], longitude: p[1] })));
  }, [trip, focus]);

  const fit = (animated = true) => {
    if (coords.length) mapRef.current?.fitToCoordinates(coords, { edgePadding: EDGE, animated });
  };
  useEffect(() => {
    if (!follow) fit();
  }, [coords]);

  if (!activeBooking) return <NoTrip what="route map" />;
  if (!trip) return <NoContent name={activeBooking.tripName} />;

  // Which day's route is the guest nearest to, and how much is left of it.
  let status: string | null = null;
  if (here) {
    const best = trip.days
      .map((d) => ({ d, p: progressOn(d.route, [here.lat, here.lon]) }))
      .sort((a, b) => a.p.offRouteM - b.p.offRouteM)[0];
    if (best.p.offRouteM > 2000) status = `You're ${km(best.p.offRouteM)} from the route.`;
    else
      status =
        `Day ${best.d.n}: ${km(best.p.leftM)} and approx. +${Math.round(best.p.upM / 10) * 10} m to ${best.d.stops[best.d.stops.length - 1]}` +
        (best.p.offRouteM > 150 ? ` · ${Math.round(best.p.offRouteM)} m off the route` : "");
  }

  const toggleFollow = () => {
    if (!here) return;
    const next = !follow;
    setFollow(next);
    if (next) mapRef.current?.animateCamera({ center: { latitude: here.lat, longitude: here.lon }, zoom: 15 }, { duration: 600 });
    else fit();
  };

  const banner =
    offline?.state === "downloading"
      ? `Saving the map for offline use… ${Math.round((offline.done / Math.max(1, offline.total)) * 100)}%`
      : offline?.state === "error"
        ? "Couldn't save the offline map. Connect to Wi-Fi and tap here to try again."
        : null;

  return (
    <View style={{ flex: 1 }}>
      <View style={st.controls}>
        <ScrollView horizontal showsHorizontalScrollIndicator={false}>
          <Chips
            value={follow ? "" : focus}
            onChange={(k) => { setFollow(false); setFocus(k); }}
            options={[{ key: "all", label: "Whole route" }, ...trip.days.map((d) => ({ key: `${d.n}`, label: `Day ${d.n}` }))]}
          />
        </ScrollView>
      </View>

      <View style={{ flex: 1 }}>
        <MapView
          ref={mapRef}
          style={StyleSheet.absoluteFill}
          mapType="standard"
          showsUserLocation
          followsUserLocation={follow}
          showsCompass
          showsScale
          showsPointsOfInterests={false}
          pitchEnabled={false}
          cameraZoomRange={{ maxCenterCoordinateDistance: 400000, minCenterCoordinateDistance: 400 }}
          onMapReady={() => fit(false)}
          onPanDrag={() => follow && setFollow(false)}
        >
          {trip.map ? (
            <UrlTile
              key={offline?.state === "ready" ? "offline" : "online"}
              urlTemplate={trip.map.template}
              tileCachePath={tileCachePath(trip.map)}
              tileCacheMaxAge={60 * 60 * 24 * 365}
              offlineMode={offline?.state === "ready"}
              maximumNativeZ={16}
              maximumZ={19}
              shouldReplaceMapContent={false}
            />
          ) : null}
          {trip.days.map((d, i) => {
            const dim = focus !== "all" && !follow && `${d.n}` !== focus;
            const line = d.route.map((p) => ({ latitude: p[0], longitude: p[1] }));
            const color = dayColors[i % dayColors.length];
            return [
              <Polyline key={`${d.n}-casing`} coordinates={line} strokeColor={dim ? "rgba(255,255,255,0.4)" : "#ffffff"} strokeWidth={7} lineCap="round" lineJoin="round" />,
              <Polyline key={`${d.n}-line`} coordinates={line} strokeColor={dim ? color + "55" : color} strokeWidth={4} lineCap="round" lineJoin="round" />,
            ];
          })}
          {trip.points.map((p) => {
            const hut = p.name.startsWith("Night") || p.name.startsWith("Start") || p.name.startsWith("Finish");
            const label = p.name.replace(/^Night \d: /, "").replace(/^(Start|Finish): /, "");
            return (
              <Marker
                key={p.name}
                coordinate={{ latitude: p.lat, longitude: p.lon }}
                title={label}
                description={p.desc}
                anchor={{ x: 0.5, y: 0.5 }}
                tracksViewChanges={false}
              >
                <View style={st.pin}>
                  <View style={[st.dot, hut ? st.dotHut : null]} />
                  <Text style={st.pinText} numberOfLines={1}>{label}</Text>
                </View>
              </Marker>
            );
          })}
        </MapView>

        {banner ? (
          <Pressable style={st.banner} onPress={() => offline?.state === "error" && trip.map && downloadMap(trip.map)}>
            <Feather name={offline?.state === "error" ? "wifi-off" : "download"} size={14} color="#fff" />
            <Text style={st.bannerText}>{banner}</Text>
          </Pressable>
        ) : null}

        {trip.map ? <Text style={st.credit}>{trip.map.attribution}</Text> : null}

        <View style={st.fabs}>
          <Pressable style={[st.fab, follow && { backgroundColor: "#2f6db5" }]} onPress={toggleFollow}>
            <Feather name="navigation" size={20} color={follow ? "#fff" : colors.ink} />
          </Pressable>
          <Pressable style={[st.fab, { backgroundColor: colors.red }]} onPress={() => setSos(true)}>
            <Text style={st.sosText}>SOS</Text>
          </Pressable>
        </View>
      </View>

      <View style={st.status}>
        <Text style={st.statusText}>{status ?? (locMsg || "Finding your location…")}</Text>
      </View>

      {sos ? <Emergency trip={trip.emergency} onClose={() => setSos(false)} here={here} /> : null}
    </View>
  );
}

function Emergency({ trip, onClose, here }: { trip: { rescue: string; europe: string; support: string; line24: string }; onClose: () => void; here: { lat: number; lon: number } | null }) {
  const call = (n: string) => Linking.openURL(`tel:${n.replace(/[^\d+]/g, "")}`);
  const rows: [string, string, string][] = [
    ["Rega air rescue (Switzerland)", trip.rescue, "Mountain emergencies: call first"],
    ["European emergency number", trip.europe, "Works on any phone network"],
    ["Contour 24/7 emergency line", trip.line24, "After calling rescue, or for urgent problems"],
    ["Contour support", trip.support, "Questions that aren't urgent"],
  ];
  return (
    <View style={st.sheetWrap}>
      <View style={st.sheet}>
        <Text style={st.sheetTitle}>EMERGENCY</Text>
        {here ? (
          <Text style={st.coords}>
            Your position: {here.lat.toFixed(5)}, {here.lon.toFixed(5)}
          </Text>
        ) : null}
        {rows.map(([name, num, note]) => (
          <Pressable key={name} style={st.callRow} onPress={() => call(num)}>
            <View style={{ flex: 1 }}>
              <Text style={st.callName}>{name}</Text>
              <Text style={st.callNote}>{note}</Text>
            </View>
            <Text style={st.callNum}>{num}</Text>
            <Feather name="phone" size={18} color={colors.red} />
          </Pressable>
        ))}
        <Pressable onPress={onClose} style={st.close}>
          <Text style={st.closeText}>CLOSE</Text>
        </Pressable>
      </View>
    </View>
  );
}

const st = StyleSheet.create({
  controls: { paddingHorizontal: 12, paddingTop: 10, backgroundColor: colors.paper },
  pin: { alignItems: "center" },
  dot: { width: 12, height: 12, borderRadius: 6, backgroundColor: "#fff", borderWidth: 2, borderColor: colors.ink },
  dotHut: { width: 14, height: 14, borderRadius: 7, backgroundColor: colors.ink, borderColor: "#fff" },
  pinText: {
    fontFamily: fonts.bodyBold, fontSize: 11, color: colors.ink, marginTop: 2, paddingHorizontal: 4, paddingVertical: 1,
    backgroundColor: "rgba(255,255,255,0.85)", borderRadius: 3, overflow: "hidden", maxWidth: 140,
  },
  banner: {
    position: "absolute", top: 10, left: 12, right: 12, flexDirection: "row", alignItems: "center", gap: 8,
    backgroundColor: "rgba(31,35,38,0.88)", paddingVertical: 8, paddingHorizontal: 12, borderRadius: 6,
  },
  bannerText: { fontFamily: fonts.bodyMedium, fontSize: 12, color: "#fff", flex: 1 },
  credit: {
    position: "absolute", left: 8, bottom: 6, fontFamily: fonts.body, fontSize: 10, color: colors.ink,
    backgroundColor: "rgba(255,255,255,0.75)", paddingHorizontal: 4, borderRadius: 2, overflow: "hidden",
  },
  fabs: { position: "absolute", right: 12, bottom: 24, gap: 10 },
  fab: {
    width: 48, height: 48, borderRadius: 24, backgroundColor: colors.paper, alignItems: "center", justifyContent: "center",
    shadowColor: "#000", shadowOpacity: 0.2, shadowRadius: 4, shadowOffset: { width: 0, height: 2 }, elevation: 3,
  },
  sosText: { fontFamily: fonts.headingBold, color: "#fff", fontSize: 14, letterSpacing: 1 },
  status: { padding: 12, backgroundColor: colors.ink },
  statusText: { fontFamily: fonts.bodyMedium, color: "#fff", fontSize: 13 },
  sheetWrap: { ...StyleSheet.absoluteFill, backgroundColor: "rgba(0,0,0,0.45)", justifyContent: "flex-end" },
  sheet: { backgroundColor: colors.paper, padding: 18, borderTopLeftRadius: 10, borderTopRightRadius: 10 },
  sheetTitle: { fontFamily: fonts.headingBold, fontSize: 22, color: colors.red, letterSpacing: 1, marginBottom: 6 },
  coords: { fontFamily: fonts.bodyMedium, fontSize: 13, color: colors.ink, marginBottom: 8 },
  callRow: { flexDirection: "row", alignItems: "center", gap: 10, paddingVertical: 12, borderTopWidth: 1, borderTopColor: colors.line },
  callName: { fontFamily: fonts.bodyBold, fontSize: 14, color: colors.ink },
  callNote: { fontFamily: fonts.body, fontSize: 12, color: colors.muted },
  callNum: { fontFamily: fonts.bodyBold, fontSize: 15, color: colors.ink },
  close: { marginTop: 10, padding: 12, alignItems: "center", borderWidth: 1.5, borderColor: colors.ink, borderRadius: 3 },
  closeText: { fontFamily: fonts.heading, fontSize: 14, letterSpacing: 1.2, color: colors.ink },
});
