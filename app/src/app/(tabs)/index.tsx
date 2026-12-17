import { useState } from "react";
import { Image, Pressable, ScrollView, StyleSheet, Text, TextInput, View } from "react-native";
import { Button, Card, H2, H3, P, Rows, Tag } from "../../components/ui";
import { dateRange, formatDate, tripStatus } from "../../lib/bookings";
import { catalog } from "../../lib/content";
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

      {detail ? <TripDetail b={detail} onClose={() => setOpen(null)} onRemove={() => { removeCode(detail.code); setOpen(null); }} /> : null}

      {current.length ? <H2>Current and upcoming</H2> : null}
      {current.map((b) => (
        <TripCard key={b.code} b={b} active={b.code === activeBooking?.code} onOpen={() => { setActive(b.code); setOpen(b.code); }} />
      ))}

      {past.length ? <H2>Past trips</H2> : null}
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
