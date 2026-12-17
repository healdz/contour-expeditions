import Feather from "@expo/vector-icons/Feather";
import * as Location from "expo-location";
import { useEffect, useMemo, useState } from "react";
import { Linking, LayoutChangeEvent, Pressable, ScrollView, StyleSheet, Text, View } from "react-native";
import Svg, { Circle, G, Path, Text as SvgText } from "react-native-svg";
import { NoContent, NoTrip } from "../../components/NoTrip";
import { Chips } from "../../components/ui";
import { tripContent } from "../../lib/content";
import { boundsOf, km, progressOn, projector } from "../../lib/geo";
import { useStore } from "../../lib/store";
import { colors, dayColors, fonts } from "../../lib/theme";

// Offline route map. Everything drawn here is bundled in the app, and the phone's GPS works with no signal,
// so the route and the blue "you are here" dot show in airplane mode too.
export default function MapScreen() {
  const { activeBooking } = useStore();
  const trip = activeBooking ? tripContent(activeBooking.trip) : undefined;
  const [size, setSize] = useState({ w: 0, h: 0 });
  const [focus, setFocus] = useState("all");
  const [here, setHere] = useState<{ lat: number; lon: number; acc: number } | null>(null);
  const [locMsg, setLocMsg] = useState("");
  const [sos, setSos] = useState(false);
  const [follow, setFollow] = useState(false);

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

  const view = useMemo(() => {
    if (!trip || !size.w) return null;
    const days = focus === "all" ? trip.days : trip.days.filter((d) => `${d.n}` === focus);
    let pts: [number, number][] = days.flatMap((d) => d.route.map((p) => [p[0], p[1]] as [number, number]));
    if (follow && here) {
      // Zoom to about 3 km around the guest.
      const d = 0.014;
      pts = [[here.lat - d, here.lon - d * 1.5], [here.lat + d, here.lon + d * 1.5]];
    }
    return projector(boundsOf(pts), size.w, size.h);
  }, [trip, size, focus, follow, here]);

  if (!activeBooking) return <NoTrip what="route map" />;
  if (!trip) return <NoContent name={activeBooking.tripName} />;

  const onLayout = (e: LayoutChangeEvent) => setSize({ w: e.nativeEvent.layout.width, h: e.nativeEvent.layout.height });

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

  const scaleBar = view ? niceScale(view.metresPerPx * 90) : null;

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

      <View style={st.mapBox} onLayout={onLayout}>
        {view ? (
          <Svg width={size.w} height={size.h}>
            {/* Faint contour-style backdrop, like the website. */}
            <G opacity={0.35}>
              {Array.from({ length: 14 }, (_, i) => (
                <Path
                  key={i}
                  d={`M0 ${(i + 1) * (size.h / 14)} q ${size.w / 4} -18 ${size.w / 2} 0 t ${size.w / 2} 0`}
                  stroke={colors.line}
                  strokeWidth={1}
                  fill="none"
                />
              ))}
            </G>
            {trip.days.map((d, i) => {
              const dim = focus !== "all" && !follow && `${d.n}` !== focus;
              const path = d.route.map((p, j) => `${j ? "L" : "M"}${view.toXY(p[0], p[1]).join(" ")}`).join(" ");
              return (
                <G key={d.n} opacity={dim ? 0.25 : 1}>
                  <Path d={path} stroke="#fff" strokeWidth={8} fill="none" strokeLinejoin="round" strokeLinecap="round" />
                  <Path d={path} stroke={dayColors[i % dayColors.length]} strokeWidth={4} fill="none" strokeLinejoin="round" strokeLinecap="round" />
                </G>
              );
            })}
            {trip.points.map((p) => {
              const [x, y] = view.toXY(p.lat, p.lon);
              if (x < -20 || y < -20 || x > size.w + 20 || y > size.h + 20) return null;
              const hut = p.name.startsWith("Night") || p.name.startsWith("Start") || p.name.startsWith("Finish");
              const label = p.name.replace(/^Night \d: /, "").replace(/^(Start|Finish): /, "");
              return (
                <G key={p.name}>
                  <Circle cx={x} cy={y} r={hut ? 6 : 4} fill={hut ? colors.ink : "#fff"} stroke={colors.ink} strokeWidth={2} />
                  <SvgText
                    x={x > size.w - 110 ? x - 9 : x + 9}
                    y={y + 4}
                    textAnchor={x > size.w - 110 ? "end" : "start"}
                    fontSize={12}
                    fontFamily={fonts.bodyBold}
                    fill={colors.ink}
                    stroke="#fff"
                    strokeWidth={0.5}
                  >
                    {label}
                  </SvgText>
                </G>
              );
            })}
            {here ? (() => {
              const [x, y] = view.toXY(here.lat, here.lon);
              const r = Math.max(10, here.acc / view.metresPerPx);
              return (
                <G>
                  <Circle cx={x} cy={y} r={r} fill="#2f6db5" opacity={0.15} />
                  <Circle cx={x} cy={y} r={8} fill="#2f6db5" stroke="#fff" strokeWidth={3} />
                </G>
              );
            })() : null}
          </Svg>
        ) : null}

        {scaleBar ? (
          <View style={st.scale}>
            <View style={{ width: scaleBar.m / (view?.metresPerPx || 1), height: 4, backgroundColor: colors.ink }} />
            <Text style={st.scaleText}>{scaleBar.label}</Text>
          </View>
        ) : null}

        <View style={st.fabs}>
          <Pressable style={[st.fab, follow && { backgroundColor: "#2f6db5" }]} onPress={() => here && setFollow(!follow)}>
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

function niceScale(m: number) {
  const steps = [100, 200, 500, 1000, 2000, 5000, 10000];
  const v = steps.reduce((a, b) => (Math.abs(b - m) < Math.abs(a - m) ? b : a));
  return { m: v, label: v >= 1000 ? `${v / 1000} km` : `${v} m` };
}


const st = StyleSheet.create({
  controls: { paddingHorizontal: 12, paddingTop: 10, backgroundColor: colors.paper },
  mapBox: { flex: 1, backgroundColor: "#fbfaf7" },
  scale: { position: "absolute", left: 12, bottom: 12, alignItems: "flex-start" },
  scaleText: { fontFamily: fonts.bodyMedium, fontSize: 11, color: colors.ink, marginTop: 2 },
  fabs: { position: "absolute", right: 12, bottom: 12, gap: 10 },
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
