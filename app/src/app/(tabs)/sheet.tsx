import { useRef, useState } from "react";
import type { ScrollViewInstance } from "react-native";
import { ScrollView, StyleSheet, Text, View } from "react-native";
import { NoContent, NoTrip } from "../../components/NoTrip";
import { Card, Chips, H2, H3, P, Rows, Tag } from "../../components/ui";
import { tripContent } from "../../lib/content";
import { useStore } from "../../lib/store";
import { colors, dayColors, fonts } from "../../lib/theme";
import type { TripContent, TripDay } from "../../lib/types";

// The trip sheet, split into the same sections as the PDF (owner's order, 2026-12-17). Since 2026-12-22 (owner) the
// day-by-day itinerary is inside the Summary, under each day of the overview, instead of a tab of its own.
const SECTIONS = [
  { key: "summary", label: "Summary" },
  { key: "before", label: "Before & after" },
  { key: "getting", label: "Getting there" },
  { key: "safety", label: "Safety & huts" },
];

export default function TripSheet() {
  const { activeBooking } = useStore();
  const [section, setSection] = useState("summary");
  const scroll = useRef<ScrollViewInstance>(null);
  if (!activeBooking) return <NoTrip what="trip sheet" />;
  const trip = tripContent(activeBooking.trip);
  if (!trip) return <NoContent name={activeBooking.tripName} />;

  const pick = (k: string) => {
    setSection(k);
    scroll.current?.scrollTo({ y: 0, animated: false });
  };

  return (
    <View style={{ flex: 1 }}>
      <View style={st.chips}>
        <ScrollView horizontal showsHorizontalScrollIndicator={false}>
          <Chips options={SECTIONS.map((o) => (o.key === "getting" && trip.gettingLabel ? { ...o, label: trip.gettingLabel } : o.key === "safety" && trip.safetyLabel ? { ...o, label: trip.safetyLabel } : o))} value={section} onChange={pick} large />
        </ScrollView>
      </View>
      <ScrollView ref={scroll} contentContainerStyle={st.page}>
        {section === "summary" && <Summary trip={trip} />}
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

function Summary({ trip }: { trip: TripContent }) {
  return (
    <>
      <Tag>Trip summary</Tag>
      <H2 style={{ marginTop: 0, fontSize: 24 }}>{trip.name}</H2>
      <Card>
        <H3>At a glance</H3>
        <Rows rows={trip.glance} />
      </Card>
      <H2>Day by day</H2>
      {trip.overview.map(([n, route, dist, updown, time, night], i) => {
        const day = trip.days.find((d) => `${d.n}` === n);
        const color = dayColors[Math.max(0, trip.days.findIndex((d) => `${d.n}` === n)) % dayColors.length];
        if (day) return <DayCard key={n} d={day} color={color} />;
        // Rows without a walking day: an airport transfer, or the totals.
        return (
          <Card key={n || `total-${i}`} style={n ? undefined : { backgroundColor: colors.mist }}>
            {n ? <Tag>{`Day ${n}`}</Tag> : <Tag>Total</Tag>}
            <Text style={st.ovRoute}>{route}</Text>
            <Text style={st.ovMeta}>{[dist, updown, time.replace("\n", " ")].filter((x) => x && x !== "—").join(" · ")}</Text>
            {night && night !== "—" ? <Text style={st.ovMeta}>{n ? "Overnight: " : ""}{night.replace("\n", ", ")}</Text> : null}
          </Card>
        );
      })}
    </>
  );
}

function DayCard({ d, color }: { d: TripDay; color: string }) {
  return (
    <Card style={{ borderLeftWidth: 4, borderLeftColor: color }}>
      <Tag color={color}>{`Day ${d.n}`}</Tag>
      <H2 style={{ marginTop: 0 }}>{d.title}</H2>
      <Rows rows={d.stats} />
      {d.sections.map((sec) => (
        <View key={sec.heading} style={{ marginTop: 12 }}>
          <H3>{sec.heading}</H3>
          {sec.paragraphs.map((p, j) => <P key={j}>{p}</P>)}
        </View>
      ))}
    </Card>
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
  ovMeta: { fontFamily: fonts.body, fontSize: 13, color: colors.muted },
  disclaimer: { fontFamily: fonts.body, fontSize: 12, color: colors.muted, marginTop: 8 },
});
