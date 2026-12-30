import { Pressable, StyleSheet, Text } from "react-native";
import { useStore } from "../lib/store";
import { colors, fonts } from "../lib/theme";

// Miles or kilometres, for the whole app. In the header of every screen (owner, 2026-12-30), so it's one tap away on the trail.
export function UnitSwitch() {
  const { units, setUnits } = useStore();
  const imperial = units === "imperial";
  return (
    <Pressable
      onPress={() => setUnits(imperial ? "metric" : "imperial")}
      hitSlop={10}
      style={st.wrap}
      accessibilityRole="switch"
      accessibilityState={{ checked: imperial }}
      accessibilityLabel="Show miles and feet"
    >
      <Text style={[st.side, imperial && st.on]}>MI</Text>
      <Text style={[st.side, !imperial && st.on]}>KM</Text>
    </Pressable>
  );
}

const st = StyleSheet.create({
  wrap: { flexDirection: "row", borderWidth: 1, borderColor: colors.ink, borderRadius: 16, overflow: "hidden", backgroundColor: colors.paper },
  side: { fontFamily: fonts.heading, fontSize: 13, letterSpacing: 0.8, color: colors.ink, paddingVertical: 5, width: 40, textAlign: "center" },
  on: { backgroundColor: colors.ink, color: "#fff" },
});
