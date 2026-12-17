import Feather from "@expo/vector-icons/Feather";
import { Stack, useLocalSearchParams } from "expo-router";
import { useState } from "react";
import { Image, Linking, ScrollView, StyleSheet, Text, View } from "react-native";
import { Button, Card, Chips, H1, H2, H3, P, Rows, Tag } from "../../components/ui";
import { catalog } from "../../lib/content";
import { colors, fonts } from "../../lib/theme";
import type { TripInfo } from "../../lib/types";

const SITE = "https://contour-expeditions.com";

// A trip's page inside the app, with the same content as its page on the website.
// Booking opens the website's reservation form for the trip.
export default function TripPage() {
  const { slug } = useLocalSearchParams<{ slug: string }>();
  const t = catalog.find((c) => c.slug === slug);
  const [variantKey, setVariantKey] = useState(t?.variants[0]?.key ?? "");
  if (!t) return null;

  const variant = t.variants.find((v) => v.key === variantKey);
  const info: TripInfo = { ...t.info, ...variant };
  const book = () => Linking.openURL(`${SITE}/reserve?trip=${encodeURIComponent(variant?.value ?? t.slug)}`);
  const hero = t.hero ?? t.image;

  const facts: [string, string][] = [
    ["Duration", info.duration],
    ["Difficulty", info.difficulty ? `${info.difficulty} of 5` : undefined],
    ["Highest point", info.max_elev],
    ["Start / finish", info.start_end],
    ["Accommodation", info.accommodation],
    ["Activities", info.activities],
    ["Group", info.group],
  ].filter((r): r is [string, string] => !!r[1]);

  return (
    <>
      <Stack.Screen options={{ headerShown: true, title: t.name, headerBackTitle: "Explore", headerTintColor: colors.ink, headerTitleStyle: { fontFamily: fonts.heading } }} />
      <ScrollView contentContainerStyle={{ paddingBottom: 40 }} style={{ backgroundColor: colors.mist }}>
        {hero ? <Image source={{ uri: hero }} style={st.hero} /> : <View style={[st.hero, { backgroundColor: colors.line }]} />}
        <View style={st.page}>
          <Tag color={t.type === "guided" ? colors.green : colors.red}>{t.type}</Tag>
          <H1>{t.name}</H1>
          <Text style={st.sub}>{t.subtitle}</Text>

          {t.variants.length ? (
            <View style={{ marginTop: 14 }}>
              <Text style={st.label}>Choose your route</Text>
              <Chips value={variantKey} onChange={setVariantKey} options={t.variants.map((v) => ({ key: v.key, label: v.label }))} />
              {variant?.blurb ? <P>{variant.blurb}</P> : null}
            </View>
          ) : null}

          <Card style={st.priceCard}>
            <View style={{ flex: 1 }}>
              <Text style={st.priceSmall}>From</Text>
              <Text style={st.price}>{info.price ?? t.price}</Text>
              <Text style={st.priceSmall}>per person{info.deposit ? ` · ${info.deposit} deposit` : ""}</Text>
            </View>
            <Button title="Book" variant="danger" onPress={book} style={{ paddingHorizontal: 28 }} />
          </Card>

          <Card>
            <Rows rows={facts} />
          </Card>

          {t.overview ? (
            <>
              <H2>Overview</H2>
              <P>{t.overview}</P>
            </>
          ) : null}

          {t.why.length ? (
            <Card>
              <H3>Why this trip</H3>
              {t.why.map(([title, text]) => (
                <View key={title} style={st.why}>
                  <Text style={st.whyTitle}>{title}</Text>
                  <Text style={st.body}>{text}</Text>
                </View>
              ))}
            </Card>
          ) : null}

          {info.itinerary?.length ? (
            <>
              <H2>Itinerary</H2>
              {info.itinerary.map(([title, stats, text], i) => (
                <View key={title + i} style={st.day}>
                  <View style={st.dayNum}>
                    <Text style={st.dayNumText}>{i + 1}</Text>
                  </View>
                  <View style={{ flex: 1 }}>
                    <Text style={st.dayTitle}>{title}</Text>
                    {stats ? <Text style={st.dayStats}>{stats}</Text> : null}
                    <Text style={st.body}>{text}</Text>
                  </View>
                </View>
              ))}
            </>
          ) : null}

          {info.included?.length ? (
            <Card>
              <H3>What's included</H3>
              {info.included.map((x) => <Bullet key={x} icon="check" color={colors.green} text={x} />)}
              {info.excluded?.length ? <H3 style={{ marginTop: 12 }}>Not included</H3> : null}
              {info.excluded?.map((x) => <Bullet key={x} icon="x" color={colors.muted} text={x} />)}
            </Card>
          ) : null}

          {info.fitness ? (
            <Card>
              <H3>Is it right for me?</H3>
              <Text style={st.body}>{info.fitness}</Text>
            </Card>
          ) : null}

          {info.dates?.length ? (
            <Card>
              <H3>Dates and prices</H3>
              {info.dates.map(([label, price, state], i) => (
                <View key={label + i} style={[st.dateRow, i > 0 && st.dateLine]}>
                  <Text style={[st.body, { flex: 1 }]}>{label}</Text>
                  <View style={{ alignItems: "flex-end" }}>
                    <Text style={st.datePrice}>{price}</Text>
                    <Text style={[st.dateState, { color: state === "available" ? colors.green : colors.muted }]}>{state}</Text>
                  </View>
                </View>
              ))}
            </Card>
          ) : null}
        </View>

        {t.gallery.length ? (
          <>
            <H2 style={{ marginHorizontal: 16 }}>Photos</H2>
            <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ paddingHorizontal: 16, gap: 10 }}>
              {t.gallery.map((g) => (
                <Image key={g.url} source={{ uri: g.url }} style={st.photo} accessibilityLabel={g.alt} />
              ))}
            </ScrollView>
          </>
        ) : null}

        <View style={[st.page, { paddingTop: 20 }]}>
          <Button title="Book this trip" variant="danger" onPress={book} />
          <Text style={st.note}>Booking opens our website, where you can pick dates and reserve.</Text>
          <Button title="Ask us a question" variant="outline" onPress={() => Linking.openURL(`${SITE}/contact`)} style={{ marginTop: 12 }} />
        </View>
      </ScrollView>
    </>
  );
}

function Bullet({ icon, color, text }: { icon: "check" | "x"; color: string; text: string }) {
  return (
    <View style={st.bullet}>
      <Feather name={icon} size={16} color={color} style={{ marginTop: 2 }} />
      <Text style={[st.body, { flex: 1 }]}>{text}</Text>
    </View>
  );
}

const st = StyleSheet.create({
  hero: { width: "100%", height: 230 },
  page: { padding: 16 },
  sub: { fontFamily: fonts.body, fontSize: 16, color: colors.muted, marginTop: 2 },
  label: { fontFamily: fonts.heading, fontSize: 13, letterSpacing: 1, color: colors.muted, textTransform: "uppercase", marginBottom: 8 },
  priceCard: { flexDirection: "row", alignItems: "center", marginTop: 16, gap: 12 },
  price: { fontFamily: fonts.headingBold, fontSize: 28, color: colors.ink },
  priceSmall: { fontFamily: fonts.body, fontSize: 13, color: colors.muted },
  body: { fontFamily: fonts.body, fontSize: 15, lineHeight: 22, color: colors.ink },
  why: { paddingVertical: 8, borderTopWidth: 1, borderTopColor: colors.line },
  whyTitle: { fontFamily: fonts.bodyBold, fontSize: 15, color: colors.ink, marginBottom: 2 },
  day: { flexDirection: "row", gap: 12, marginBottom: 16 },
  dayNum: { width: 30, height: 30, borderRadius: 15, backgroundColor: colors.ink, alignItems: "center", justifyContent: "center" },
  dayNumText: { fontFamily: fonts.headingBold, color: "#fff", fontSize: 14 },
  dayTitle: { fontFamily: fonts.heading, fontSize: 16, color: colors.ink, textTransform: "uppercase" },
  dayStats: { fontFamily: fonts.bodyMedium, fontSize: 13, color: colors.red, marginVertical: 3 },
  bullet: { flexDirection: "row", gap: 10, paddingVertical: 5 },
  dateRow: { flexDirection: "row", gap: 12, paddingVertical: 10 },
  dateLine: { borderTopWidth: 1, borderTopColor: colors.line },
  datePrice: { fontFamily: fonts.bodyBold, fontSize: 14, color: colors.ink },
  dateState: { fontFamily: fonts.bodyMedium, fontSize: 12, textTransform: "capitalize" },
  photo: { width: 260, height: 180, borderRadius: 4, backgroundColor: colors.line },
  note: { fontFamily: fonts.body, fontSize: 13, color: colors.muted, textAlign: "center", marginTop: 8 },
});
