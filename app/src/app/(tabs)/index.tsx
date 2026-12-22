import { router } from "expo-router";
import { useState } from "react";
import Feather from "@expo/vector-icons/Feather";
import { Image, Pressable, ScrollView, StyleSheet, Text, TextInput, View } from "react-native";
import { Button, Card, H2, H3, P, Rows, Tag } from "../../components/ui";
import { dateRange, formatDate, tripStatus } from "../../lib/bookings";
import { catalog, tripContent, tripPhoto } from "../../lib/content";
import { useStore } from "../../lib/store";
import { colors, fonts } from "../../lib/theme";
import type { Booking } from "../../lib/types";

const STATUS_LABEL = { current: "On trip now", upcoming: "Upcoming", past: "Past trip" } as const;

function TripCard({ b, active, onOpen }: { b: Booking; active: boolean; onOpen: () => void }) {
  const status = tripStatus(b);
  const photo = tripPhoto(b.trip);
  return (
    <Pressable onPress={onOpen}>
      <Card style={[st.trip, active && st.tripActive]}>
        {photo ? <Image source={photo} style={st.photo} /> : null}
        <View style={{ padding: 14 }}>
          <Tag color={status === "past" ? colors.muted : colors.red}>{STATUS_LABEL[status]}</Tag>
          <H3 style={{ fontSize: 18 }}>{b.tripName}</H3>
          <Text style={st.meta}>
            {dateRange(b)} · {b.groupSize} {b.groupSize === 1 ? "person" : "people"}
          </Text>
          {b.sample ? <Text style={st.sample}>Sample booking for testing</Text> : null}
          {active ? <Text style={st.showing}>Showing on Map, Trip Sheet and Packing</Text> : null}
        </View>
      </Card>
    </Pressable>
  );
}

export default function MyTrips() {
  const { bookings, activeBooking, addCode, setActive, removeCode, ready } = useStore();
  const [code, setCode] = useState("");
  const [error, setError] = useState("");
  const [open, setOpen] = useState<string | null>(null);

  if (!ready) return null;

  const add = () => {
    if (!code.trim()) return;
    const b = addCode(code);
    if (b) {
      setCode("");
      setError("");
    } else setError("We couldn't find that code. Check it against your booking email, or contact us.");
  };

  const current = bookings.filter((b) => tripStatus(b) !== "past").sort((a, b) => a.start.localeCompare(b.start));
  const past = bookings.filter((b) => tripStatus(b) === "past").sort((a, b) => b.start.localeCompare(a.start));
  const detail = bookings.find((b) => b.code === open);

  return (
    <ScrollView contentContainerStyle={st.page}>
      {bookings.length === 0 ? (
        <View style={{ marginBottom: 8 }}>
          <Tag>Welcome</Tag>
          <H2 style={{ fontSize: 24, marginTop: 0 }}>Your trips, maps and trip sheets, all offline</H2>
          <P>Enter the trip code from your booking email to load your trip.</P>
        </View>
      ) : null}

      {activeBooking && !detail ? <Overview b={activeBooking} onDetails={() => setOpen(activeBooking.code)} /> : null}

      {detail ? <TripDetail b={detail} onClose={() => setOpen(null)} onRemove={() => { removeCode(detail.code); setOpen(null); }} /> : null}

      {bookings.length > 1 ? <H2>All your trips</H2> : null}
      {bookings.length > 1 && current.map((b) => (
        <TripCard key={b.code} b={b} active={b.code === activeBooking?.code} onOpen={() => { setActive(b.code); setOpen(b.code); }} />
      ))}

      {bookings.length > 1 && past.length ? <H3 style={{ marginTop: 6, color: colors.muted }}>Past trips</H3> : null}
      {bookings.length > 1 && past.map((b) => (
        <TripCard key={b.code} b={b} active={b.code === activeBooking?.code} onOpen={() => { setActive(b.code); setOpen(b.code); }} />
      ))}

      <Card>
        <H3>Add a trip</H3>
        <TextInput
          value={code}
          onChangeText={setCode}
          placeholder="Trip code, e.g. VA-DEMO"
          placeholderTextColor={colors.muted}
          autoCapitalize="characters"
          autoCorrect={false}
          onSubmitEditing={add}
          style={st.input}
        />
        {error ? <Text style={st.error}>{error}</Text> : null}
        <Button title="Add trip" onPress={add} />
        <Text style={st.hint}>Testing codes: VA-DEMO (Via Alpina), VT-DEMO (Vajolet Towers), PE-DEMO (Picos de Europa), FT-DEMO (Fishermen's Trail), JA-DEMO (Julian Alps) and VA-PAST (past trip).</Text>
      </Card>
    </ScrollView>
  );
}

function daysUntil(iso: string) {
  const [y, m, d] = iso.split("-").map(Number);
  const start = new Date(y, m - 1, d).getTime();
  const now = new Date();
  const today = new Date(now.getFullYear(), now.getMonth(), now.getDate()).getTime();
  return Math.round((start - today) / 86400000);
}

// The friendly summary at the top of My Trips: what they booked, when, and where to go next.
function Overview({ b, onDetails }: { b: Booking; onDetails: () => void }) {
  const { checked } = useStore();
  const status = tripStatus(b);
  const info = catalog.find((c) => c.slug === b.trip);
  const trip = tripContent(b.trip);
  const glance = Object.fromEntries(trip?.glance ?? []);
  const nights = b.huts.length;
  const total = trip ? trip.packing.reduce((n, g) => n + g.items.length, 0) : 0;
  const packed = Object.values(checked[b.code] ?? {}).filter(Boolean).length;
  const n = daysUntil(b.start);
  const heading =
    status === "current" ? "You're on your trip" : status === "past" ? "Your last adventure" : n === 1 ? "Your adventure starts tomorrow" : `Your adventure starts in ${n} days`;

  return (
    <View style={st.hero}>
      {tripPhoto(b.trip) ? <Image source={tripPhoto(b.trip)} style={st.heroImg} /> : null}
      <View style={st.heroShade} />
      <View style={st.heroText}>
        <Text style={st.heroKicker}>[ {heading.toUpperCase()} ]</Text>
        <Text style={st.heroTitle}>{b.tripName}</Text>
        {trip?.subtitle || info?.subtitle ? <Text style={st.heroSub}>{trip?.subtitle || info?.subtitle}</Text> : null}
      </View>
      <View style={st.heroBody}>
        <View style={st.facts}>
          <Fact label="Dates" value={dateRange(b)} />
          <Fact label="Travellers" value={`${b.groupSize} ${b.groupSize === 1 ? "person" : "people"}`} />
          {glance["Duration"] ? <Fact label="Length" value={glance["Duration"]} /> : null}
          {nights ? (b.inns ? <Fact label="Rooms booked" value={`${nights} of ${nights} nights, breakfast included`} /> : <Fact label="Huts booked" value={`${nights} of ${nights} nights, half board`} />) : null}
        </View>
        {trip?.days.length ? (
          <Text style={st.route}>{[trip.days[0].stops[0], ...trip.days.map((d) => d.stops[d.stops.length - 1])].join("  →  ")}</Text>
        ) : null}
        <View style={st.quick}>
          <Quick icon="map" label="Route map" onPress={() => router.navigate("/map")} />
          <Quick icon="book-open" label="Trip sheet" onPress={() => router.navigate("/sheet")} />
          <Quick icon="check-square" label={total ? `Packing ${packed}/${total}` : "Packing"} onPress={() => router.navigate("/packing")} />
        </View>
        <Button title={b.inns ? "Booking details & room codes" : "Booking details & hut codes"} variant="outline" onPress={onDetails} />
      </View>
    </View>
  );
}

function Fact({ label, value }: { label: string; value: string }) {
  return (
    <View style={st.fact}>
      <Text style={st.factLabel}>{label}</Text>
      <Text style={st.factValue}>{value}</Text>
    </View>
  );
}

function Quick({ icon, label, onPress }: { icon: keyof typeof Feather.glyphMap; label: string; onPress: () => void }) {
  return (
    <Pressable onPress={onPress} style={({ pressed }) => [st.quickBtn, pressed && { opacity: 0.7 }]}>
      <Feather name={icon} size={22} color={colors.red} />
      <Text style={st.quickText}>{label}</Text>
    </Pressable>
  );
}

function TripDetail({ b, onClose, onRemove }: { b: Booking; onClose: () => void; onRemove: () => void }) {
  return (
    <Card style={{ borderColor: colors.ink }}>
      <Tag>Your booking</Tag>
      <H2 style={{ marginTop: 0 }}>{b.tripName}</H2>
      <Rows
        rows={[
          ["Guest", b.guest],
          ["Dates", `${formatDate(b.start)} – ${formatDate(b.end)}`],
          ["Group size", `${b.groupSize}`],
          ["Trip code", b.code],
        ]}
      />
      {b.huts.length ? <H3 style={{ marginTop: 14 }}>{b.inns ? "Guesthouse reservations" : "Hut reservations"}</H3> : null}
      {b.huts.map((h) => (
        <View key={h.hut} style={st.hut}>
          <Text style={st.hutName}>{h.hut}</Text>
          <Text style={st.hutNight}>Night of {formatDate(h.night, { weekday: "short", day: "numeric", month: "short" })}</Text>
          <Rows rows={[["Reservation code", h.code], ...h.details]} />
        </View>
      ))}
      {b.notes ? <P style={{ marginTop: 10, color: colors.muted }}>{b.notes}</P> : null}
      <View style={{ flexDirection: "row", gap: 10, marginTop: 8 }}>
        <Button title="Close" variant="outline" onPress={onClose} style={{ flex: 1 }} />
        <Button title="Remove" variant="outline" onPress={onRemove} style={{ flex: 1 }} />
      </View>
    </Card>
  );
}

const st = StyleSheet.create({
  page: { padding: 16, paddingBottom: 40 },
  hero: { backgroundColor: colors.paper, borderRadius: 6, overflow: "hidden", marginBottom: 18, borderWidth: 1, borderColor: colors.line },
  heroImg: { width: "100%", height: 200, position: "absolute", top: 0, left: 0 },
  heroShade: { position: "absolute", top: 0, left: 0, right: 0, height: 200, backgroundColor: "rgba(20,22,24,0.38)" },
  heroText: { height: 200, justifyContent: "flex-end", padding: 16 },
  heroKicker: { fontFamily: fonts.heading, color: "#fff", fontSize: 12, letterSpacing: 1.5, marginBottom: 4 },
  heroTitle: { fontFamily: fonts.headingBold, color: "#fff", fontSize: 26, textTransform: "uppercase", letterSpacing: 0.5 },
  heroSub: { fontFamily: fonts.bodyMedium, color: "#fff", fontSize: 14 },
  heroBody: { padding: 16 },
  facts: { flexDirection: "row", flexWrap: "wrap", marginBottom: 6 },
  fact: { width: "50%", paddingVertical: 6, paddingRight: 8 },
  factLabel: { fontFamily: fonts.bodyBold, fontSize: 11, color: colors.muted, textTransform: "uppercase", letterSpacing: 0.8 },
  factValue: { fontFamily: fonts.bodyMedium, fontSize: 15, color: colors.ink, marginTop: 2 },
  route: { fontFamily: fonts.body, fontSize: 13, color: colors.ink, lineHeight: 19, marginBottom: 12 },
  quick: { flexDirection: "row", gap: 8, marginBottom: 12 },
  quickBtn: { flex: 1, alignItems: "center", gap: 6, paddingVertical: 12, borderRadius: 4, backgroundColor: colors.mist },
  quickText: { fontFamily: fonts.bodyMedium, fontSize: 12, color: colors.ink },
  trip: { padding: 0, overflow: "hidden" },
  tripActive: { borderColor: colors.red, borderWidth: 1.5 },
  photo: { width: "100%", height: 130, backgroundColor: colors.line },
  meta: { fontFamily: fonts.body, fontSize: 14, color: colors.ink },
  sample: { fontFamily: fonts.bodyMedium, fontSize: 12, color: colors.muted, marginTop: 6 },
  showing: { fontFamily: fonts.bodyMedium, fontSize: 12, color: colors.green, marginTop: 6 },
  input: {
    borderWidth: 1, borderColor: colors.line, borderRadius: 3, padding: 12, marginBottom: 10,
    fontFamily: fonts.bodyMedium, fontSize: 16, color: colors.ink, letterSpacing: 1,
  },
  error: { fontFamily: fonts.body, color: colors.red, marginBottom: 10 },
  hint: { fontFamily: fonts.body, fontSize: 12, color: colors.muted, marginTop: 10 },
  hut: { borderTopWidth: 1, borderTopColor: colors.line, paddingTop: 10, marginTop: 6 },
  hutName: { fontFamily: fonts.heading, fontSize: 16, color: colors.ink, textTransform: "uppercase" },
  hutNight: { fontFamily: fonts.body, fontSize: 13, color: colors.muted },
});
