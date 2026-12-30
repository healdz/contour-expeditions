import { useRef, useState } from "react";
import type { ScrollViewInstance } from "react-native";
import { Pressable, ScrollView, StyleSheet, Text, View } from "react-native";
import Feather from "@expo/vector-icons/Feather";
import { NoContent, NoTrip } from "../../components/NoTrip";
import { Card, Chips, H2, H3, P, Rows, Tag } from "../../components/ui";
import { useTripContent } from "../../lib/content";
import { useStore } from "../../lib/store";
import { colors, dayColors, fonts } from "../../lib/theme";
import type { TripContent } from "../../lib/types";

// The trip sheet, split into the same sections as the PDF (owner's order, 2026-12-17). Each day of the Summary's
// itinerary overview opens that day on the Day by day tab (owner, 2026-12-22).
const SECTIONS = [
  { key: "summary", label: "Summary" },
  { key: "days", label: "Day by day" },
  { key: "before", label: "Before & after" },
  { key: "getting", label: "Getting there" },
  { key: "safety", label: "Safety & huts" },
];

export default function TripSheet() {
  const { activeBooking } = useStore();
  const [section, setSection] = useState("summary");
  const scroll = useRef<ScrollViewInstance>(null);
  const [goTo, setGoTo] = useState<string | null>(null);
  const trip = useTripContent(activeBooking?.trip);
  if (!activeBooking) return <NoTrip what="trip sheet" />;
  if (!trip) return <NoContent name={activeBooking.tripName} />;

  const pick = (k: string) => {
    setSection(k);
    scroll.current?.scrollTo({ y: 0, animated: false });
  };
  // From the Summary: open the Day by day tab at that day. The scroll happens once the day card has been laid out.
  const openDay = (n: string) => {
    setSection("days");
    setGoTo(n);
  };
  const onDayLayout = (n: string, y: number) => {
    if (goTo === n) {
      scroll.current?.scrollTo({ y: Math.max(0, y - 8), animated: false });
      setGoTo(null);
    }
  };

  return (
    <View style={{ flex: 1 }}>
      <View style={st.chips}>
        <ScrollView horizontal showsHorizontalScrollIndicator={false}>
          <Chips options={SECTIONS.map((o) => (o.key === "getting" && trip.gettingLabel ? { ...o, label: trip.gettingLabel } : o.key === "safety" && trip.safetyLabel ? { ...o, label: trip.safetyLabel } : o))} value={section} onChange={pick} />
        </ScrollView>
      </View>
      <ScrollView ref={scroll} contentContainerStyle={st.page}>
        {section === "summary" && <Summary trip={trip} onDay={openDay} />}
        {section === "days" && <Days trip={trip} onLayoutDay={onDayLayout} />}
        {section === "before" && <BeforeAfter trip={trip} />}
        {section === "getting" && trip.getting.map((g) => (
          <Card key={g.heading}>
            <H3>{g.heading}</H3>
            {g.paragraphs.map((p, i) => <P key={i}>{p}</P>)}
          </Card>
        ))}
        {section === "safety" && <Safety trip={trip} />}
        <Text style={st.disclaimer}>{trip.disclaimer}</Text>
      </ScrollView>
    </View>
  );
}

function Summary({ trip, onDay }: { trip: TripContent; onDay: (n: string) => void }) {
  return (
    <>
      <Tag>Trip summary</Tag>
      <H2 style={{ marginTop: 0, fontSize: 24 }}>{trip.name}</H2>
      <Card>
        <H3>At a glance</H3>
        <Rows rows={trip.glance} />
      </Card>
      <Card>
        <H3>Itinerary overview</H3>
        <Text style={st.ovHint}>Tap a day for the full day-by-day guide.</Text>
        {trip.overview.map(([n, route, dist, updown, time, night], i) => {
          const di = trip.days.findIndex((d) => `${d.n}` === n);
          const meta = [dist, updown, time.replace("\n", " ")].filter((x) => x && x !== "—").join(" · ");
          const body = (
            <>
              <View style={[st.dayDot, { backgroundColor: n ? (di >= 0 ? dayColors[di % dayColors.length] : colors.muted) : colors.ink }]}>
                <Text style={st.dayDotText}>{n || "Σ"}</Text>
              </View>
              <View style={{ flex: 1 }}>
                <Text style={st.ovRoute}>{route}</Text>
                {meta ? <Text style={st.ovMeta}>{meta}</Text> : null}
                {night && night !== "—" ? <Text style={st.ovMeta}>{n ? "Overnight: " : ""}{night.replace("\n", ", ")}</Text> : null}
              </View>
            </>
          );
          // Rows with a walking day open it; airport transfers and the totals row are plain.
          return di >= 0 ? (
            <Pressable key={n} onPress={() => onDay(n)} style={({ pressed }) => [st.ov, i > 0 && st.ovLine, pressed && { opacity: 0.6 }]}>
              {body}
              <Feather name="chevron-right" size={20} color={colors.muted} style={{ alignSelf: "center" }} />
            </Pressable>
          ) : (
            <View key={n || `total-${i}`} style={[st.ov, i > 0 && st.ovLine]}>{body}</View>
          );
        })}
      </Card>
    </>
  );
}

function Days({ trip, onLayoutDay }: { trip: TripContent; onLayoutDay: (n: string, y: number) => void }) {
  return (
    <>
      {trip.days.map((d, i) => (
        <View key={d.n} onLayout={(e) => onLayoutDay(`${d.n}`, e.nativeEvent.layout.y)}>
          <Card style={{ borderLeftWidth: 4, borderLeftColor: dayColors[i % dayColors.length] }}>
            <Tag color={dayColors[i % dayColors.length]}>{`Day ${d.n}`}</Tag>
            <H2 style={{ marginTop: 0 }}>{d.title}</H2>
            <Rows rows={d.stats} />
            {d.sections.map((sec) => (
              <View key={sec.heading} style={{ marginTop: 12 }}>
                <H3>{sec.heading}</H3>
                {sec.paragraphs.map((p, j) => <P key={j}>{p}</P>)}
              </View>
            ))}
          </Card>
        </View>
      ))}
    </>
  );
}

function BeforeAfter({ trip }: { trip: TripContent }) {
  return (
    <>
      <H2>Before your trek</H2>
      {trip.before.map(([h, t]) => (
        <Card key={h}>
          <H3>{h}</H3>
          <P>{t}</P>
        </Card>
      ))}
      <H2>After your trek</H2>
      {trip.after.map(([h, t]) => (
        <Card key={h}>
          <H3>{h}</H3>
          <P>{t}</P>
        </Card>
      ))}
    </>
  );
}

function Safety({ trip }: { trip: TripContent }) {
  return (
    <>
      {trip.safety.map(([h, t]) => (
        <Card key={h}>
          <H3>{h}</H3>
          <P>{t}</P>
        </Card>
      ))}
      <Card>
        <H3>Contact</H3>
        <Rows rows={trip.contact} />
      </Card>
    </>
  );
}

const st = StyleSheet.create({
  chips: { paddingHorizontal: 12, paddingTop: 10, backgroundColor: colors.paper, borderBottomWidth: 1, borderBottomColor: colors.line },
  page: { padding: 16, paddingBottom: 40 },
  ov: { flexDirection: "row", gap: 12, paddingVertical: 10 },
  ovLine: { borderTopWidth: 1, borderTopColor: colors.line },
  dayDot: { width: 28, height: 28, borderRadius: 14, alignItems: "center", justifyContent: "center" },
  dayDotText: { fontFamily: fonts.headingBold, color: "#fff", fontSize: 14 },
  ovRoute: { fontFamily: fonts.bodyBold, fontSize: 14, color: colors.ink, marginBottom: 2 },
  ovHint: { fontFamily: fonts.body, fontSize: 12, color: colors.muted, marginTop: -4, marginBottom: 4 },
  ovMeta: { fontFamily: fonts.body, fontSize: 13, color: colors.muted },
  disclaimer: { fontFamily: fonts.body, fontSize: 12, color: colors.muted, marginTop: 8 },
});
