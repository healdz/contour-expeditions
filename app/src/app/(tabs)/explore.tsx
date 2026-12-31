import { router } from "expo-router";
import { Image, Linking, Pressable, ScrollView, StyleSheet, Text, View } from "react-native";
import { Button, Card, H2, H3, P, Tag } from "../../components/ui";
import { FollowUs } from "../../components/FollowUs";
import { useCatalog } from "../../lib/content";
import { colors, fonts } from "../../lib/theme";
import type { CatalogTrip } from "../../lib/types";

// Other trips to book. Each opens an in-app trip page; booking itself opens the website.
export default function Explore() {
  const catalog = useCatalog();
  const unguided = catalog.filter((t) => t.type === "unguided");
  const guided = catalog.filter((t) => t.type === "guided");
  return (
    <ScrollView contentContainerStyle={st.page}>
      <P>Your next adventure. Tap a trip for the full details; booking opens on our website.</P>
      <H2>Self-guided adventures</H2>
      {unguided.map((t) => <TripCard key={t.slug} t={t} />)}
      <H2>Guided expeditions</H2>
      {guided.map((t) => <TripCard key={t.slug} t={t} />)}
      <Card style={{ backgroundColor: colors.ink, borderColor: colors.ink }}>
        <H3 style={{ color: "#fff" }}>Don't see your dream trip?</H3>
        <P style={{ color: "#fff" }}>Work with us to create your own customized adventure.</P>
        <Button title="Customize your adventure" variant="danger" onPress={() => Linking.openURL("https://contour-expeditions.com/customize")} />
      </Card>
      <FollowUs />
    </ScrollView>
  );
}

function TripCard({ t }: { t: CatalogTrip }) {
  return (
    <Pressable onPress={() => router.push(`/trip/${t.slug}`)}>
      <Card style={st.card}>
        {t.image ? <Image source={{ uri: t.image }} style={st.photo} /> : <View style={[st.photo, st.noPhoto]} />}
        <View style={{ padding: 14 }}>
          <Tag color={t.type === "guided" ? colors.green : colors.red}>{t.type}</Tag>
          <H3 style={{ fontSize: 18 }}>{t.name}</H3>
          <Text style={st.sub}>{t.subtitle}</Text>
          <Text style={st.meta}>
            {t.duration ? `${t.duration} · ` : ""}From {t.price} pp
          </Text>
          <Text style={st.link}>See the trip →</Text>
        </View>
      </Card>
    </Pressable>
  );
}

const st = StyleSheet.create({
  page: { padding: 16, paddingBottom: 40 },
  card: { padding: 0, overflow: "hidden" },
  photo: { width: "100%", height: 150, backgroundColor: colors.line },
  noPhoto: { backgroundColor: colors.mist },
  sub: { fontFamily: fonts.body, fontSize: 14, color: colors.muted, marginBottom: 6 },
  meta: { fontFamily: fonts.bodyMedium, fontSize: 14, color: colors.ink },
  link: { fontFamily: fonts.heading, fontSize: 13, color: colors.red, marginTop: 8, letterSpacing: 1, textTransform: "uppercase" },
});
