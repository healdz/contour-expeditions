import Feather from "@expo/vector-icons/Feather";
import { Tabs } from "expo-router/js-tabs";
import { Text, View } from "react-native";
import { UnitSwitch } from "../../components/UnitSwitch";
import { Logo } from "../../components/ui";
import { colors, fonts } from "../../lib/theme";

function HeaderTitle({ title }: { title: string }) {
  return (
    <View style={{ flexDirection: "row", alignItems: "center", gap: 10 }}>
      <Logo size={28} />
      <Text style={{ fontFamily: fonts.headingBold, fontSize: 18, letterSpacing: 1, color: colors.ink }}>{title.toUpperCase()}</Text>
    </View>
  );
}

const TABS: { name: string; title: string; icon: keyof typeof Feather.glyphMap }[] = [
  { name: "index", title: "My Trips", icon: "briefcase" },
  { name: "map", title: "Map", icon: "map" },
  { name: "sheet", title: "Trip Sheet", icon: "book-open" },
  { name: "packing", title: "Packing", icon: "check-square" },
  { name: "explore", title: "Explore", icon: "compass" },
];

export default function TabLayout() {
  return (
    <Tabs
      screenOptions={{
        tabBarActiveTintColor: colors.red,
        tabBarInactiveTintColor: colors.muted,
        tabBarLabelStyle: { fontFamily: fonts.bodyMedium, fontSize: 11 },
        headerTitleAlign: "left",
        headerRight: () => <UnitSwitch />,
        headerRightContainerStyle: { paddingRight: 16 },
        headerShadowVisible: false,
        headerStyle: { backgroundColor: colors.paper, borderBottomWidth: 1, borderBottomColor: colors.line },
        sceneStyle: { backgroundColor: colors.mist },
      }}
    >
      {TABS.map((t) => (
        <Tabs.Screen
          key={t.name}
          name={t.name}
          options={{
            title: t.title,
            headerTitle: () => <HeaderTitle title={t.title} />,
            tabBarIcon: ({ color, size }) => <Feather name={t.icon} size={size - 2} color={color as string} />,
          }}
        />
      ))}
    </Tabs>
  );
}
