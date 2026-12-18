import Feather from "@expo/vector-icons/Feather";
import { Linking, Pressable, StyleSheet, Text, View } from "react-native";
import { colors, fonts } from "../lib/theme";
import type { TripContent } from "../lib/types";

// The SOS sheet on the map: rescue numbers first, then Contour's lines. Each row calls the number.
export function Emergency({ trip, onClose, here }: { trip: TripContent["emergency"]; onClose: () => void; here: { lat: number; lon: number } | null }) {
  const call = (n: string) => Linking.openURL(`tel:${n.replace(/[^\d+]/g, "")}`);
  const rows: [string, string, string][] = [
    ...(trip.rescue && trip.rescue !== trip.europe
      ? [[trip.rescueName ?? "Rega air rescue (Switzerland)", trip.rescue, "Mountain emergencies: call first"] as [string, string, string]]
      : []),
    ["European emergency number", trip.europe, trip.rescue === trip.europe ? "Mountain rescue and all emergencies: call first" : "Works on any phone network"],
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
