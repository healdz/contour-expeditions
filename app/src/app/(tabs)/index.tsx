import Feather from "@expo/vector-icons/Feather";
import { router } from "expo-router";
import { useEffect, useState } from "react";
import { Image, Pressable, ScrollView, StyleSheet, Text, TextInput, View } from "react-native";
import { Button, Card, H2, H3, P, Rows, Tag } from "../../components/ui";
import { dateRange, formatDate, localISO, tripStatus } from "../../lib/bookings";
import { catalog, tripContent } from "../../lib/content";
import { downloadMap, useMapStatus } from "../../lib/offlineMap";
import { useStore } from "../../lib/store";
import { colors, fonts } from "../../lib/theme";
import type { Booking } from "../../lib/types";

const STATUS_LABEL = { current: "On trip now", upcoming: "Upcoming", past: "Past trip" } as const;

function TripCard({ b, active, onOpen }: { b: Booking; active: boolean; onOpen: () => void }) {
  const status = tripStatus(b);
  const photo = catalog.find((c) => c.slug === b.trip)?.image;
  return (
    <Pressable onPress={onOpen}>
      <Card style={[st.trip, active && st.tripActive]}>
        {photo ? <Image source={{ uri: photo }} style={st.photo} /> : null}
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

      {activeBooking ? <Overview b={activeBooking} onDetails={() => setOpen(open === activeBooking.code ? null : activeBooking.code)} /> : null}

      {detail ? <TripDetail b={detail} onClose={() => setOpen(null)} onRemove={() => { removeCode(detail.code); setOpen(null); }} /> : null}

      {bookings.length ? <H2 style={{ marginTop: 18 }}>All your trips</H2> : null}
      {current.map((b) => (
        <TripCard key={b.code} b={b} active={b.code === activeBooking?.code} onOpen={() => { setActive(b.code); setOpen(b.code); }} />
      ))}

      {past.length ? <H3 style={{ marginTop: 6, color: colors.muted }}>Past trips</H3> : null}
      {past.map((b) => (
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
        <Text style={st.hint}>Testing codes: VA-DEMO (upcoming) and VA-PAST (past trip).</Text>
      </Card>
    </ScrollView>
  );
}

const DAY = 86400000;
const isoDay = (iso: string) => {
  const [y, m, d] = iso.split("-").map(Number);
  return new Date(y, m - 1, d);
};
const addDays = (iso: string, n: number) => {
  const d = isoDay(iso);
  d.setDate(d.getDate() + n);
  return localISO(d);
};
const shortDay = (iso: string) => formatDate(iso, { weekday: "short", day: "numeric", month: "short" });

// The friendly summary at the top of My Trips: what the guest booked, in plain words.
function Overview({ b, onDetails }: { b: Booking; onDetails: () => void }) {
  const { checked, custom } = useStore();
  const trip = tripContent(b.trip);
  const photo = catalog.find((c) => c.slug === b.trip)?.hero ?? catalog.find((c) => c.slug === b.trip)?.image;
  const status = tripStatus(b);
  const offline = useMapStatus(trip?.map);

  // Save the offline map as soon as the trip is added, while the guest still has signal.
  useEffect(() => {
    if (trip?.map && offline?.state === "idle") downloadMap(trip.map);
  }, [trip?.map, offline?.state]);

  const today = new Date();
  today.setHours(0, 0, 0, 0);
  const nDays = Math.round((isoDay(b.end).getTime() - isoDay(b.start).getTime()) / DAY) + 1;
  const toGo = Math.round((isoDay(b.start).getTime() - today.getTime()) / DAY);
  const dayNow = Math.round((today.getTime() - isoDay(b.start).getTime()) / DAY) + 1;
  const headline =
    status === "upcoming" ? (toGo === 1 ? "Tomorrow!" : `${toGo} days to go`) : status === "current" ? `Day ${dayNow} of ${nDays}` : "Welcome back";
  const sub =
    status === "upcoming"
      ? "Everything for your trip is below, and it all works offline."
      : status === "current"
        ? "Have a great day on the trail. Your map works without signal."
        : "We hope you had an amazing trip. Where to next?";

  const halfBoard = /half board/i.test(trip?.glance.find(([k]) => k === "Accommodation")?.[1] ?? "");
  const ticks = checked[b.code] ?? {};
  const packTotal = (trip?.packing.reduce((n, g) => n + g.items.length, 0) ?? 0) + (custom[b.code]?.length ?? 0);
  const packDone = Object.values(ticks).filter(Boolean).length;

  const booked: string[] = [
    b.huts.length ? `${b.huts.length} nights in mountain huts, beds booked for ${b.groupSize} ${b.groupSize === 1 ? "person" : "people"}` : "",
    halfBoard ? "Dinner and breakfast at every hut" : "",
    trip ? "Route map, day-by-day trip sheet and packing list" : "",
    "24/7 support line while you're on the trail",
  ].filter(Boolean);

  return (
    <View style={{ marginBottom: 6 }}>
      <View style={ov.hero}>
        {photo ? <Image source={{ uri: photo }} style={StyleSheet.absoluteFill} /> : null}
        <View style={ov.shade} />
        <View style={ov.heroText}>
          <Tag color="#fff">{STATUS_LABEL[status]}</Tag>
          <Text style={ov.title}>{b.tripName}</Text>
          <Text style={ov.dates}>
            {formatDate(b.start, { weekday: "short", day: "numeric", month: "short" })} – {formatDate(b.end, { weekday: "short", day: "numeric", month: "short", year: "numeric" })}
          </Text>
        </View>
      </View>

      <Card style={ov.card}>
        <Text style={ov.headline}>{headline}</Text>
        <Text style={ov.sub}>{sub}</Text>
        <View style={ov.facts}>
          <Fact icon="calendar" text={`${nDays} days · ${nDays - 1} nights`} />
          <Fact icon="users" text={`${b.groupSize} ${b.groupSize === 1 ? "person" : "people"}`} />
          {halfBoard ? <Fact icon="coffee" text="Half board" /> : null}
        </View>

        <H3 style={{ marginTop: 14 }}>What's booked for you</H3>
        {booked.map((x) => (
          <View key={x} style={ov.bookedRow}>
            <Feather name="check-circle" size={16} color={colors.green} style={{ marginTop: 2 }} />
            <Text style={ov.bookedText}>{x}</Text>
          </View>
        ))}
        {trip?.map ? (
          <View style={ov.bookedRow}>
            <Feather name={offline?.state === "ready" ? "check-circle" : "download"} size={16} color={offline?.state === "ready" ? colors.green : colors.muted} style={{ marginTop: 2 }} />
            <Text style={ov.bookedText}>
              {offline?.state === "ready"
                ? "Offline map saved on this phone"
                : offline?.state === "downloading"
                  ? `Saving the offline map… ${Math.round(((offline?.done ?? 0) / Math.max(1, offline?.total ?? 1)) * 100)}%`
                  : "Offline map not saved yet: connect to Wi-Fi and open the Map tab"}
            </Text>
          </View>
        ) : null}
      </Card>

      {trip ? (
        <Card>
          <H3>Your trip, day by day</H3>
          {trip.days.map((d, i) => {
            const hut = b.huts[i]?.hut ?? (i < trip.days.length - 1 ? d.stops[d.stops.length - 1] : null);
            const stats = d.stats.filter(([k]) => k === "Distance" || k === "Ascent").map(([, v]) => v).join(" · ");
            return (
              <View key={d.n} style={[ov.day, i > 0 && ov.dayLine]}>
                <View style={ov.dayBadge}>
                  <Text style={ov.dayBadgeSmall}>DAY</Text>
                  <Text style={ov.dayBadgeNum}>{d.n}</Text>
                </View>
                <View style={{ flex: 1 }}>
                  <Text style={ov.dayDate}>{shortDay(addDays(b.start, i))}</Text>
                  <Text style={ov.dayTitle}>{d.title}</Text>
                  {stats ? <Text style={ov.dayStats}>{stats}</Text> : null}
                  <Text style={ov.dayNight}>
                    <Feather name={hut ? "moon" : "flag"} size={12} color={colors.green} /> {hut ? `Night at ${hut}` : "Trip ends: train home"}
                  </Text>
                </View>
              </View>
            );
          })}
        </Card>
      ) : null}

      <View style={ov.actions}>
        <Action icon="map" label="Map" onPress={() => router.navigate("/map")} />
        <Action icon="book-open" label="Trip sheet" onPress={() => router.navigate("/sheet")} />
        <Action icon="check-square" label={packTotal ? `Packing ${packDone}/${packTotal}` : "Packing"} onPress={() => router.navigate("/packing")} />
      </View>
      <Button title="Booking details and hut codes" variant="outline" onPress={onDetails} />
    </View>
  );
}

function Fact({ icon, text }: { icon: keyof typeof Feather.glyphMap; text: string }) {
  return (
    <View style={ov.fact}>
      <Feather name={icon} size={14} color={colors.ink} />
      <Text style={ov.factText}>{text}</Text>
    </View>
  );
}

function Action({ icon, label, onPress }: { icon: keyof typeof Feather.glyphMap; label: string; onPress: () => void }) {
  return (
    <Pressable onPress={onPress} style={({ pressed }) => [ov.action, pressed && { opacity: 0.7 }]}>
      <Feather name={icon} size={22} color={colors.red} />
      <Text style={ov.actionText}>{label}</Text>
    </Pressable>
  );
}

const ov = StyleSheet.create({
  hero: { height: 190, borderRadius: 4, overflow: "hidden", backgroundColor: colors.ink, justifyContent: "flex-end" },
  shade: { ...StyleSheet.absoluteFill, backgroundColor: "rgba(20,22,24,0.38)" },
  heroText: { padding: 16 },
  title: { fontFamily: fonts.headingBold, fontSize: 26, color: "#fff", textTransform: "uppercase", letterSpacing: 0.5 },
  dates: { fontFamily: fonts.bodyMedium, fontSize: 15, color: "#fff", marginTop: 2 },
  card: { marginTop: -1, borderTopLeftRadius: 0, borderTopRightRadius: 0 },
  headline: { fontFamily: fonts.headingBold, fontSize: 24, color: colors.red, textTransform: "uppercase" },
  sub: { fontFamily: fonts.body, fontSize: 15, color: colors.ink, marginTop: 2, lineHeight: 21 },
  facts: { flexDirection: "row", flexWrap: "wrap", gap: 8, marginTop: 12 },
  fact: { flexDirection: "row", alignItems: "center", gap: 6, backgroundColor: colors.mist, paddingVertical: 6, paddingHorizontal: 10, borderRadius: 14 },
  factText: { fontFamily: fonts.bodyMedium, fontSize: 13, color: colors.ink },
  bookedRow: { flexDirection: "row", gap: 10, paddingVertical: 4 },
  bookedText: { fontFamily: fonts.body, fontSize: 15, color: colors.ink, flex: 1, lineHeight: 21 },
  day: { flexDirection: "row", gap: 12, paddingVertical: 10 },
  dayLine: { borderTopWidth: 1, borderTopColor: colors.line },
  dayBadge: { width: 46, height: 46, borderRadius: 4, backgroundColor: colors.ink, alignItems: "center", justifyContent: "center" },
  dayBadgeSmall: { fontFamily: fonts.heading, fontSize: 9, color: "#fff", letterSpacing: 1 },
  dayBadgeNum: { fontFamily: fonts.headingBold, fontSize: 20, color: "#fff", lineHeight: 22 },
  dayDate: { fontFamily: fonts.bodyMedium, fontSize: 12, color: colors.muted, textTransform: "uppercase", letterSpacing: 0.5 },
  dayTitle: { fontFamily: fonts.bodyBold, fontSize: 15, color: colors.ink },
  dayStats: { fontFamily: fonts.body, fontSize: 13, color: colors.red, marginTop: 1 },
  dayNight: { fontFamily: fonts.body, fontSize: 13, color: colors.green, marginTop: 3 },
  actions: { flexDirection: "row", gap: 10, marginBottom: 12 },
  action: { flex: 1, alignItems: "center", gap: 6, paddingVertical: 14, backgroundColor: colors.paper, borderWidth: 1, borderColor: colors.line, borderRadius: 4 },
  actionText: { fontFamily: fonts.bodyMedium, fontSize: 13, color: colors.ink },
});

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
      {b.huts.length ? <H3 style={{ marginTop: 14 }}>Hut reservations</H3> : null}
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
