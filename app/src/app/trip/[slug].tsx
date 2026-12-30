import Feather from "@expo/vector-icons/Feather";
import { Stack, router, useLocalSearchParams } from "expo-router";
import { useState } from "react";
import { Image, Linking, Pressable, ScrollView, StyleSheet, Text, View } from "react-native";
import { SafeAreaView } from "react-native-safe-area-context";
import { UnitSwitch } from "../../components/UnitSwitch";
import { Button, Card, Chips, H2, H3, P, Rows, Tag } from "../../components/ui";
import { useCatalog } from "../../lib/content";
import { colors, fonts } from "../../lib/theme";
import type { ItineraryDay } from "../../lib/types";

// An in-app trip page with the same information as the trip's page on the website.
// "Book this trip" opens the website's booking form for that trip (and version).
export default function TripPage() {
  const { slug } = useLocalSearchParams<{ slug: string }>();
  const t = useCatalog().find((c) => c.slug === slug);
  const [vk, setVk] = useState<string | undefined>(t?.variants[0]?.key);
  if (!t) return null;
  const v = t.variants.find((x) => x.key === vk);

  const facts: [string, string][] = v
    ? ([
        ["Duration", v.duration],
        ["Price", `From ${v.price} per person`],
        ["Accommodation", v.accommodation],
        ["Highest point", v.max_elev],
        ...t.facts.filter(([k]) => ["Group size", "Start / finish", "Activities"].includes(k)),
      ] as [string, string][]).filter(([, x]) => !!x)
    : [["Price", `From ${t.price} per person`], ...t.facts];
  const itinerary = v ? v.itinerary : t.itinerary;
  const included = v ? v.included : t.included;
  const excluded = v ? v.excluded : t.excluded;
  const fitness = v ? v.fitness : t.fitness;
  const faqs = v ? v.faqs : t.faqs;
  const book = v ? v.book : t.book;

  return (
    <View style={{ flex: 1, backgroundColor: colors.mist }}>
      <Stack.Screen options={{ headerShown: false }} />
      <ScrollView contentContainerStyle={{ paddingBottom: 110 }}>
        <View style={st.hero}>
          {t.hero ? <Image source={{ uri: t.hero }} style={StyleSheet.absoluteFill} /> : null}
          <View style={st.shade} />
          <SafeAreaView edges={["top"]} style={{ flex: 1 }}>
            <View style={st.top}>
              <Pressable onPress={() => router.back()} style={st.back} hitSlop={10}>
                <Feather name="chevron-left" size={26} color="#fff" />
              </Pressable>
              <UnitSwitch />
            </View>
            <View style={st.heroText}>
              <Text style={st.kicker}>[ {t.type.toUpperCase()} ]</Text>
              <Text style={st.title}>{t.name}</Text>
              <Text style={st.sub}>{t.subtitle}</Text>
            </View>
          </SafeAreaView>
        </View>

        <View style={{ padding: 16 }}>
          {!t.price_confirmed ? <Text style={st.note}>Prices and dates for this trip are still being confirmed.</Text> : null}

          {t.variants.length ? (
            <>
              <H2>Choose your version</H2>
              <Chips options={t.variants.map((x) => ({ key: x.key, label: x.label }))} value={vk ?? ""} onChange={setVk} />
              {v ? (
                <Card>
                  <H3>{v.name}</H3>
                  <P>{v.blurb}</P>
                </Card>
              ) : null}
            </>
          ) : null}

          <Card>
            <H3>At a glance</H3>
            <Rows rows={facts} />
          </Card>

          {t.overview ? (
            <>
              <H2>Overview</H2>
              <P>{t.overview}</P>
            </>
          ) : null}

          {t.why.length ? (
            <View style={{ marginTop: 6 }}>
              {t.why.map(([h, x]) => (
                <Card key={h}>
                  <H3>{h}</H3>
                  <P style={{ marginBottom: 0 }}>{x}</P>
                </Card>
              ))}
            </View>
          ) : null}

          {itinerary.length ? <Itinerary days={itinerary} /> : null}

          {included.length ? (
            <Card>
              <H3>What's included</H3>
              {included.map((x) => (
                <Bullet key={x} icon="check" color={colors.green} text={x} />
              ))}
              {excluded.length ? <H3 style={{ marginTop: 12 }}>Not included</H3> : null}
              {excluded.map((x) => (
                <Bullet key={x} icon="x" color={colors.muted} text={x} />
              ))}
            </Card>
          ) : null}

          {fitness ? (
            <Card>
              <H3>Fitness</H3>
              <P style={{ marginBottom: 0 }}>{fitness}</P>
            </Card>
          ) : null}

          {t.gallery.length ? (
            <>
              <H2>From the trail</H2>
              <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginHorizontal: -16 }} contentContainerStyle={{ paddingHorizontal: 16, gap: 10 }}>
                {t.gallery.map((g) => (
                  <Image key={g.url} source={{ uri: g.url }} style={st.gal} accessibilityLabel={g.alt} />
                ))}
              </ScrollView>
            </>
          ) : null}

          {faqs.length ? (
            <>
              <H2 style={{ marginTop: 18 }}>Questions</H2>
              {faqs.map(([q, a]) => (
                <Card key={q}>
                  <H3>{q}</H3>
                  <P style={{ marginBottom: 0 }}>{a}</P>
                </Card>
              ))}
            </>
          ) : null}
        </View>
      </ScrollView>

      <SafeAreaView edges={["bottom"]} style={st.bar}>
        <View style={{ flex: 1 }}>
          <Text style={st.barPrice}>From {v ? v.price : t.price}</Text>
          <Text style={st.barSub}>per person</Text>
        </View>
        <Button title="Book this trip" variant="danger" onPress={() => Linking.openURL(book)} style={{ flex: 1.4 }} />
      </SafeAreaView>
    </View>
  );
}

function Itinerary({ days }: { days: ItineraryDay[] }) {
  return (
    <>
      <H2 style={{ marginTop: 10 }}>Itinerary</H2>
      {days.map((d, i) => (
        <View key={i} style={st.day}>
          <View style={st.dayNum}>
            <Text style={st.dayNumText}>{i + 1}</Text>
          </View>
          <View style={{ flex: 1 }}>
            <Text style={st.dayTitle}>{d.title}</Text>
            {d.meta ? <Text style={st.dayMeta}>{d.meta}</Text> : null}
            <P style={{ fontSize: 14, lineHeight: 20 }}>{d.text}</P>
          </View>
        </View>
      ))}
    </>
  );
}

function Bullet({ icon, color, text }: { icon: "check" | "x"; color: string; text: string }) {
  return (
    <View style={{ flexDirection: "row", gap: 10, paddingVertical: 4 }}>
      <Feather name={icon} size={16} color={color} style={{ marginTop: 3 }} />
      <Text style={{ flex: 1, fontFamily: fonts.body, fontSize: 14, lineHeight: 20, color: colors.ink }}>{text}</Text>
    </View>
  );
}


const st = StyleSheet.create({
  hero: { height: 300, backgroundColor: colors.ink },
  shade: { ...StyleSheet.absoluteFill, backgroundColor: "rgba(20,22,24,0.35)" },
  top: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", paddingRight: 16 },
  back: { margin: 8, width: 40, height: 40, borderRadius: 20, backgroundColor: "rgba(0,0,0,0.35)", alignItems: "center", justifyContent: "center" },
  heroText: { flex: 1, justifyContent: "flex-end", padding: 16 },
  kicker: { fontFamily: fonts.heading, color: "#fff", fontSize: 12, letterSpacing: 1.5 },
  title: { fontFamily: fonts.headingBold, color: "#fff", fontSize: 30, textTransform: "uppercase", letterSpacing: 0.5 },
  sub: { fontFamily: fonts.bodyMedium, color: "#fff", fontSize: 15 },
  note: { fontFamily: fonts.bodyMedium, fontSize: 13, color: colors.red, marginBottom: 10 },
  day: { flexDirection: "row", gap: 12, marginBottom: 10 },
  dayNum: { width: 28, height: 28, borderRadius: 14, backgroundColor: colors.red, alignItems: "center", justifyContent: "center", marginTop: 2 },
  dayNumText: { fontFamily: fonts.headingBold, color: "#fff", fontSize: 13 },
  dayTitle: { fontFamily: fonts.heading, fontSize: 16, color: colors.ink, textTransform: "uppercase" },
  dayMeta: { fontFamily: fonts.bodyMedium, fontSize: 12, color: colors.muted, marginBottom: 4 },
  gal: { width: 240, height: 170, borderRadius: 4, backgroundColor: colors.line },
  bar: { position: "absolute", left: 0, right: 0, bottom: 0, flexDirection: "row", alignItems: "center", gap: 12, paddingHorizontal: 16, paddingTop: 12, paddingBottom: 12, backgroundColor: colors.paper, borderTopWidth: 1, borderTopColor: colors.line },
  barPrice: { fontFamily: fonts.headingBold, fontSize: 20, color: colors.ink },
  barSub: { fontFamily: fonts.body, fontSize: 12, color: colors.muted },
});
