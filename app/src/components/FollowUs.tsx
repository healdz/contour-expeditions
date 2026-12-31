import Feather from "@expo/vector-icons/Feather";
import { Linking, Pressable, StyleSheet, Text, View } from "react-native";
import { colors, fonts } from "../lib/theme";

// Our own accounts. Each opens its app when the phone has it, otherwise the browser. The website's list is SOCIAL_LINKS in build.py.
const ACCOUNTS = [
  { name: "Instagram", icon: "instagram", url: "https://www.instagram.com/contourexpeditions/" },
  { name: "Facebook", icon: "facebook", url: "https://www.facebook.com/profile.php?id=61598448144455" },
  { name: "LinkedIn", icon: "linkedin", url: "https://www.linkedin.com/company/contourexpeditions/" },
] as const;

export function FollowUs() {
  return (
    <View style={st.box}>
      <Text style={st.text}>Follow us</Text>
      {ACCOUNTS.map((a) => (
        <Pressable key={a.name} style={st.link} accessibilityRole="link" accessibilityLabel={`Follow us on ${a.name}`}
          onPress={() => Linking.openURL(a.url).catch(() => {})}>
          <Feather name={a.icon} size={20} color={colors.red} />
          <Text style={st.text}>{a.name}</Text>
        </Pressable>
      ))}
    </View>
  );
}

const st = StyleSheet.create({
  box: { flexDirection: "row", flexWrap: "wrap", alignItems: "center", justifyContent: "center", columnGap: 18, marginTop: 14 },
  link: { flexDirection: "row", alignItems: "center", gap: 8, minHeight: 44 },
  text: { fontFamily: fonts.bodyMedium, fontSize: 15, color: colors.ink },
});
