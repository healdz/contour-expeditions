import Feather from "@expo/vector-icons/Feather";
import { useMemo, useState } from "react";
import { type LayoutChangeEvent, Pressable, StyleSheet, Text, View } from "react-native";
import Svg, { Circle, Line, Path, Text as SvgText } from "react-native-svg";
import { distanceM } from "../lib/geo";
import { colors, fonts } from "../lib/theme";
import type { TripDay, TripPoint } from "../lib/types";

const PAD = { left: 38, right: 12, top: 26, bottom: 22 };

// A day's elevation profile. Drag a finger along it: the readout shows distance and height, and onScrub
// reports the matching point on the route so the map can show it.
export function ElevationProfile({
  day,
  color,
  points,
  onScrub,
  onClose,
  onTitlePress,
  overviewOpen,
}: {
  day: TripDay;
  color: string;
  points: TripPoint[];
  onScrub: (p: [number, number] | null) => void;
  onClose: () => void;
  onTitlePress: () => void;
  overviewOpen: boolean;
}) {
  const [size, setSize] = useState({ w: 0, h: 0 });
  const [at, setAt] = useState<number | null>(null);

  // Distance along the route (m) for every route point.
  const dist = useMemo(() => {
    const out = [0];
    for (let i = 1; i < day.route.length; i++)
      out.push(out[i - 1] + distanceM([day.route[i - 1][0], day.route[i - 1][1]], [day.route[i][0], day.route[i][1]]));
    return out;
  }, [day]);
  const total = dist[dist.length - 1] || 1;
  const eles = day.route.map((p) => p[2]);
  const lo = Math.floor((Math.min(...eles) - 50) / 100) * 100;
  const hi = Math.ceil((Math.max(...eles) + 50) / 100) * 100;

  // Huts and passes within approx. 300 m of this day's route, placed at their distance along it.
  const marks = useMemo(
    () =>
      points
        .map((p) => {
          let best = 0, bestD = Infinity;
          day.route.forEach((r, i) => {
            const d = distanceM([p.lat, p.lon], [r[0], r[1]]);
            if (d < bestD) { bestD = d; best = i; }
          });
          return { name: p.name.replace(/^Night \d: /, "").replace(/^(Start|Finish|Start and finish): /, ""), i: best, d: bestD };
        })
        .filter((m) => m.d < 300)
        .sort((a, b) => a.i - b.i)
        // Two places almost at the same spot (e.g. a hut on a pass) would print over each other: keep the first.
        .filter((m, k, all) => k === 0 || Math.abs(dist[m.i] - dist[all[k - 1].i]) > total * 0.08),
    [day, points, dist, total],
  );

  const plotW = Math.max(1, size.w - PAD.left - PAD.right);
  const plotH = Math.max(1, size.h - PAD.top - PAD.bottom);
  const x = (m: number) => PAD.left + (m / total) * plotW;
  const y = (e: number) => PAD.top + (1 - (e - lo) / (hi - lo)) * plotH;

  const line = day.route.map((p, i) => `${i ? "L" : "M"}${x(dist[i]).toFixed(1)} ${y(p[2]).toFixed(1)}`).join(" ");
  const area = `${line} L${x(total)} ${PAD.top + plotH} L${x(0)} ${PAD.top + plotH} Z`;
  const step = hi - lo > 1200 ? 500 : hi - lo > 500 ? 200 : 100;
  const grid: number[] = [];
  for (let e = Math.ceil(lo / step) * step; e <= hi; e += step) grid.push(e);
  const kmStep = total > 15000 ? 5 : total > 6000 ? 2 : 1;
  const kms: number[] = [];
  for (let k = kmStep; k * 1000 < total * 0.93; k += kmStep) kms.push(k);

  const scrub = (px: number) => {
    const m = Math.max(0, Math.min(total, ((px - PAD.left) / plotW) * total));
    let i = 0;
    while (i < dist.length - 1 && dist[i + 1] < m) i++;
    setAt(i);
    onScrub([day.route[i][0], day.route[i][1]]);
  };

  let climbed = 0;
  if (at !== null) for (let i = 1; i <= at; i++) climbed += Math.max(0, day.route[i][2] - day.route[i - 1][2]);

  return (
    <View style={st.wrap}>
      <View style={st.head}>
        <Pressable style={{ flex: 1 }} onPress={onTitlePress} accessibilityRole="button"
          accessibilityLabel={overviewOpen ? "Hide the day's overview" : "Show the day's overview"}>
          <View style={st.titleRow}>
            <Text style={st.title} numberOfLines={1}>Day {day.n}: {day.title}</Text>
            <Feather name={overviewOpen ? "chevron-down" : "chevron-up"} size={18} color={colors.red} />
          </View>
          <Text style={st.read}>
            {at === null
              ? `${(total / 1000).toFixed(1)} km · drag along the profile to see where you'd be`
              : `${(dist[at] / 1000).toFixed(1)} km · ${Math.round(day.route[at][2]).toLocaleString("en-US")} m · +${Math.round(climbed / 10) * 10} m climbed so far`}
          </Text>
        </Pressable>
        <Pressable onPress={onClose} hitSlop={12} accessibilityLabel="Close elevation profile">
          <Feather name="x" size={22} color={colors.ink} />
        </Pressable>
      </View>
      <View
        style={{ flex: 1 }}
        onLayout={(e: LayoutChangeEvent) => setSize({ w: e.nativeEvent.layout.width, h: e.nativeEvent.layout.height })}
        onStartShouldSetResponder={() => true}
        onMoveShouldSetResponder={() => true}
        onResponderTerminationRequest={() => false}
        onResponderGrant={(e) => scrub(e.nativeEvent.locationX)}
        onResponderMove={(e) => scrub(e.nativeEvent.locationX)}
      >
        {size.w ? (
          <Svg width={size.w} height={size.h}>
            {grid.map((e) => (
              <Line key={e} x1={PAD.left} x2={PAD.left + plotW} y1={y(e)} y2={y(e)} stroke={colors.line} strokeWidth={1} />
            ))}
            {grid.map((e) => (
              <SvgText key={`t${e}`} x={PAD.left - 5} y={y(e) + 4} fontSize={10} fill={colors.muted} textAnchor="end" fontFamily={fonts.body}>
                {e.toLocaleString("en-US")}
              </SvgText>
            ))}
            {kms.map((k) => (
              <SvgText key={`k${k}`} x={x(k * 1000)} y={size.h - 6} fontSize={10} fill={colors.muted} textAnchor="middle" fontFamily={fonts.body}>
                {k} km
              </SvgText>
            ))}
            <Path d={area} fill={color} opacity={0.16} />
            <Path d={line} stroke={color} strokeWidth={2.5} fill="none" strokeLinejoin="round" />
            {marks.map((m) => (
              <SvgText key={m.name} x={x(dist[m.i])} y={Math.max(11, y(day.route[m.i][2]) - 8)}
                fontSize={10} fill={colors.ink} fontFamily={fonts.bodyBold}
                textAnchor={dist[m.i] < total * 0.15 ? "start" : dist[m.i] > total * 0.85 ? "end" : "middle"}>
                {m.name}
              </SvgText>
            ))}
            {marks.map((m) => (
              <Circle key={`c${m.name}`} cx={x(dist[m.i])} cy={y(day.route[m.i][2])} r={3.5} fill={colors.ink} stroke="#fff" strokeWidth={1.5} />
            ))}
            {at !== null ? (
              <>
                <Line x1={x(dist[at])} x2={x(dist[at])} y1={PAD.top - 6} y2={PAD.top + plotH} stroke={colors.ink} strokeWidth={1} />
                <Circle cx={x(dist[at])} cy={y(day.route[at][2])} r={7} fill={color} stroke="#fff" strokeWidth={2.5} />
              </>
            ) : null}
          </Svg>
        ) : null}
      </View>
    </View>
  );
}

const st = StyleSheet.create({
  wrap: { flex: 1, backgroundColor: colors.paper, borderTopWidth: 1, borderTopColor: colors.line, paddingTop: 10 },
  head: { flexDirection: "row", alignItems: "flex-start", gap: 10, paddingHorizontal: 14 },
  titleRow: { flexDirection: "row", alignItems: "center", gap: 4 },
  title: { fontFamily: fonts.heading, fontSize: 15, color: colors.ink, textTransform: "uppercase", flexShrink: 1 },
  read: { fontFamily: fonts.bodyMedium, fontSize: 13, color: colors.red, marginTop: 1 },
});
