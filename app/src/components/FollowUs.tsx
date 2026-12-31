import Feather from "@expo/vector-icons/Feather";
import { Linking, Pressable, StyleSheet, Text } from "react-native";
import { colors, fonts } from "../lib/theme";

// Our Instagram account. Opens the Instagram app when the phone has it, otherwise the browser. The website's list is SOCIAL_LINKS in build.py.
const INSTAGRAM = "https://www.instagram.com/contourexpeditions/";

export function FollowUs() {
  return (
    <Pressable style={st.row} accessibilityRole="link" onPress={() => Linking.openURL(INSTAGRAM).catch(() => {})}>
      <Feather name="instagram" size={20} color={colors.red} />
      <Text style={st.text}>Follow us on Instagram</Text>
    </Pressable>
  );
}

const st = StyleSheet.create({
  row: { flexDirection: "row", alignItems: "center", justifyContent: "center", gap: 8, minHeight: 44, marginTop: 14 },
  text: { fontFamily: fonts.bodyMedium, fontSize: 15, color: colors.ink },
});
