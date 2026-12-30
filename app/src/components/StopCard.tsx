import Feather from "@expo/vector-icons/Feather";
import { Pressable, StyleSheet, Text, View } from "react-native";
import { type Stop, stopIcon } from "../lib/stops";
import { useStore } from "../lib/store";
import { colors, fonts } from "../lib/theme";
import { convertText, fmtKm } from "../lib/units";

// A notable stop (lunch, swim, sight), shown over the map when its marker is tapped.
export function StopCard({ s, onClose }: { s: Stop; onClose: () => void }) {
  const { units } = useStore();
  return (
    <View style={st.card}>
      <View style={st.head}>
        <View style={st.icon}>
          <Feather name={stopIcon[s.kind]} size={15} color="#fff" />
        </View>
        <View style={{ flex: 1 }}>
          <Text style={st.eyebrow}>DAY {s.day} · NOTABLE STOP · {s.km ? `APPROX. ${fmtKm(s.km, units).toUpperCase()}` : "AT THE START"}</Text>
          <Text style={st.title}>{s.name}</Text>
        </View>
        <Pressable onPress={onClose} hitSlop={12} accessibilityLabel="Close">
          <Feather name="x" size={22} color={colors.ink} />
        </Pressable>
      </View>
      <Text style={st.text}>{convertText(s.text, units)}</Text>
    </View>
  );
}

const st = StyleSheet.create({
  card: {
    position: "absolute", left: 10, right: 72, bottom: 12, backgroundColor: colors.paper, borderRadius: 10, padding: 14,
    shadowColor: "#000", shadowOpacity: 0.25, shadowRadius: 8, shadowOffset: { width: 0, height: 3 }, elevation: 6,
  },
  head: { flexDirection: "row", alignItems: "flex-start", gap: 10 },
  icon: { width: 28, height: 28, borderRadius: 14, backgroundColor: colors.red, alignItems: "center", justifyContent: "center", borderWidth: 2, borderColor: "#fff" },
  eyebrow: { fontFamily: fonts.heading, fontSize: 11, letterSpacing: 1, color: colors.red },
  title: { fontFamily: fonts.heading, fontSize: 17, color: colors.ink, textTransform: "uppercase", marginTop: 1 },
  text: { fontFamily: fonts.body, fontSize: 15, lineHeight: 21, color: colors.ink, marginTop: 8 },
});
