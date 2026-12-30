import Feather from "@expo/vector-icons/Feather";
import { Pressable, ScrollView, StyleSheet, Text, View } from "react-native";
import { useStore } from "../lib/store";
import { colors, fonts } from "../lib/theme";
import { type Stop, stopIcon } from "../lib/stops";
import type { TripDay } from "../lib/types";
import { convertText, fmtKm } from "../lib/units";

// The day's written overview (same text as the trip sheet), shown over the map above the elevation profile.
export function DayOverview({ day, color, stops = [], onClose }: { day: TripDay; color: string; stops?: Stop[]; onClose: () => void }) {
  const { units } = useStore();
  return (
    <View style={st.card}>
      <View style={[st.bar, { backgroundColor: color }]} />
      <View style={st.head}>
        <View style={{ flex: 1 }}>
          <Text style={st.eyebrow}>[ DAY {day.n} OVERVIEW ]</Text>
          <Text style={st.title}>{day.title}</Text>
        </View>
        <Pressable onPress={onClose} hitSlop={12} accessibilityLabel="Close the day's overview">
          <Feather name="x" size={22} color={colors.ink} />
        </Pressable>
      </View>
      <ScrollView contentContainerStyle={{ paddingHorizontal: 16, paddingBottom: 16 }}>
        <View style={st.stats}>
          {day.stats.map(([k, v]) => (
            <View key={k} style={st.stat}>
              <Text style={st.statK}>{k}</Text>
              <Text style={st.statV}>{v}</Text>
            </View>
          ))}
        </View>
        {stops.length ? (
          <View style={{ marginTop: 12 }}>
            <Text style={st.h}>Notable stops</Text>
            {stops.map((x) => (
              <View key={x.name} style={st.stop}>
                <Feather name={stopIcon[x.kind]} size={15} color={colors.red} style={{ marginTop: 3 }} />
                <Text style={[st.p, { flex: 1 }]}>
                  <Text style={{ fontFamily: fonts.bodyBold }}>{x.name}</Text> (approx. {fmtKm(x.km, units)}). {convertText(x.text, units)}
                </Text>
              </View>
            ))}
          </View>
        ) : null}
        {day.sections.map((s) => (
          <View key={s.heading} style={{ marginTop: 12 }}>
            <Text style={st.h}>{s.heading}</Text>
            {s.paragraphs.map((p, i) => (
              <Text key={i} style={st.p}>{p}</Text>
            ))}
          </View>
        ))}
      </ScrollView>
    </View>
  );
}

const st = StyleSheet.create({
  card: {
    position: "absolute", top: 10, left: 10, right: 10, bottom: 10, backgroundColor: colors.paper, borderRadius: 10,
    overflow: "hidden", shadowColor: "#000", shadowOpacity: 0.25, shadowRadius: 8, shadowOffset: { width: 0, height: 3 }, elevation: 6,
  },
  bar: { height: 4 },
  head: { flexDirection: "row", alignItems: "flex-start", gap: 10, padding: 16, paddingBottom: 8 },
  eyebrow: { fontFamily: fonts.heading, fontSize: 12, letterSpacing: 1.5, color: colors.red },
  title: { fontFamily: fonts.heading, fontSize: 20, color: colors.ink, textTransform: "uppercase", marginTop: 2 },
  stats: { flexDirection: "row", flexWrap: "wrap", gap: 8 },
  stat: { backgroundColor: "#f4f2ed", borderWidth: 1, borderColor: colors.line, borderRadius: 6, paddingVertical: 6, paddingHorizontal: 10 },
  statK: { fontFamily: fonts.bodyMedium, fontSize: 11, color: colors.muted, textTransform: "uppercase", letterSpacing: 0.5 },
  statV: { fontFamily: fonts.bodyBold, fontSize: 14, color: colors.ink },
  stop: { flexDirection: "row", gap: 8 },
  h: { fontFamily: fonts.heading, fontSize: 15, color: colors.ink, textTransform: "uppercase", marginBottom: 4 },
  p: { fontFamily: fonts.body, fontSize: 15, lineHeight: 22, color: colors.ink, marginBottom: 8 },
});
