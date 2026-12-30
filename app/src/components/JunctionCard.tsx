import Feather from "@expo/vector-icons/Feather";
import { Pressable, StyleSheet, Text, View } from "react-native";
import type { Junction } from "../lib/junctions";
import { useStore } from "../lib/store";
import { colors, fonts } from "../lib/theme";
import { convertText, fmtKm, fmtM } from "../lib/units";

// Directions for one trail junction, shown over the map when its numbered marker is tapped.
export function JunctionCard({ j, color, onClose }: { j: Junction; color: string; onClose: () => void }) {
  const { units } = useStore();
  return (
    <View style={st.card}>
      <View style={st.head}>
        <View style={[st.num, { backgroundColor: color }]}>
          <Text style={st.numText}>{j.n}</Text>
        </View>
        <View style={{ flex: 1 }}>
          <Text style={st.eyebrow}>
            DAY {j.day} · JUNCTION {j.n} · {fmtKm(j.km, units).toUpperCase()} · {fmtM(j.ele, units).toUpperCase()}
          </Text>
          <Text style={st.title}>{convertText(j.title, units)}</Text>
        </View>
        <Pressable onPress={onClose} hitSlop={12} accessibilityLabel="Close directions">
          <Feather name="x" size={22} color={colors.ink} />
        </Pressable>
      </View>
      <Text style={st.text}>{convertText(j.text, units)}</Text>
      {j.draft ? <Text style={st.draft}>Draft directions from map data, to be checked on the trail.</Text> : null}
    </View>
  );
}

const st = StyleSheet.create({
  card: {
    position: "absolute", left: 10, right: 72, bottom: 12, backgroundColor: colors.paper, borderRadius: 10, padding: 14,
    shadowColor: "#000", shadowOpacity: 0.25, shadowRadius: 8, shadowOffset: { width: 0, height: 3 }, elevation: 6,
  },
  head: { flexDirection: "row", alignItems: "flex-start", gap: 10 },
  num: { width: 28, height: 28, borderRadius: 14, alignItems: "center", justifyContent: "center", borderWidth: 2, borderColor: "#fff" },
  numText: { fontFamily: fonts.bodyBold, color: "#fff", fontSize: 13 },
  eyebrow: { fontFamily: fonts.heading, fontSize: 11, letterSpacing: 1, color: colors.red },
  title: { fontFamily: fonts.heading, fontSize: 17, color: colors.ink, textTransform: "uppercase", marginTop: 1 },
  text: { fontFamily: fonts.body, fontSize: 15, lineHeight: 21, color: colors.ink, marginTop: 8 },
  draft: { fontFamily: fonts.body, fontSize: 12, fontStyle: "italic", color: colors.muted, marginTop: 6 },
});
