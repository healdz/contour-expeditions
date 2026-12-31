import { router } from "expo-router";
import { useState } from "react";
import Feather from "@expo/vector-icons/Feather";
import { Alert, Image, Linking, Pressable, ScrollView, StyleSheet, Text, TextInput, View } from "react-native";
import { Button, Card, H2, H3, P, Rows, Tag } from "../../components/ui";
import { FollowUs } from "../../components/FollowUs";
import { dateRange, formatDate, tripStatus } from "../../lib/bookings";
import { tripPhoto, useCatalog, useTripContent } from "../../lib/content";
import { areaFor, downloadMap, hasMap, mapMB, useMapState } from "../../lib/offlineMap";
import { useStore } from "../../lib/store";
import { colors, fonts } from "../../lib/theme";
import type { Booking } from "../../lib/types";

// The 30-second tour of the app, on our own website (upright version, made for phones). Needs a signal.
const TOUR_VIDEO = "https://contour-expeditions.com/assets/video/contour-app-vertical.mp4";

const SUPPORT_EMAIL = "support@contour-expeditions.com";
// Opens a new email to us. On a phone with no email app set up, show the address instead.
const emailSupport = () =>
  Linking.openURL(`mailto:${SUPPORT_EMAIL}`).catch(() => Alert.alert("Email us", `Write to us at ${SUPPORT_EMAIL}`));

const STATUS_LABEL = { current: "On trip now", upcoming: "Upcoming", past: "Past trip" } as const;

// My Trips (owner, 2026-12-22): the code box at the top, then one card per trip. Tapping a trip opens it in place
// (dates, itinerary, shortcuts and booking codes) and makes it the trip shown on Map, Trip Sheet and Packing.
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
      setOpen(b.code);
      // Fetch the trip's offline map straight away (owner, 2026-12-25: each guest downloads only their own trip's map).
      if (hasMap(b.trip)) downloadMap(areaFor(b.trip));
    } else setError("We couldn't find that code. Check it against your trip confirmation email, or contact us.");
  };

  const current = bookings.filter((b) => tripStatus(b) !== "past").sort((a, b) => a.start.localeCompare(b.start));
  const past = bookings.filter((b) => tripStatus(b) === "past").sort((a, b) => b.start.localeCompare(a.start));
  const toggle = (b: Booking) => {
    setActive(b.code);
    setOpen(open === b.code ? null : b.code);
  };
  const card = (b: Booking) => (
    <TripCard key={b.code} b={b} active={b.code === activeBooking?.code} open={open === b.code} onToggle={() => toggle(b)}
      onRemove={() => { removeCode(b.code); setOpen(null); }} />
  );

  return (
    <ScrollView contentContainerStyle={st.page} keyboardShouldPersistTaps="handled">
      <Card>
        <H3>{bookings.length ? "Add a trip" : "Enter your trip code"}</H3>
        <View style={st.codeRow}>
          <TextInput
            value={code}
            onChangeText={setCode}
            placeholder="Trip code, e.g. VA-DEMO"
            placeholderTextColor={colors.muted}
            autoCapitalize="characters"
            autoCorrect={false}
            onSubmitEditing={add}
            returnKeyType="done"
            style={st.input}
          />
          <Button title="Add" onPress={add} style={{ paddingHorizontal: 22, justifyContent: "center" }} />
        </View>
        {error ? <Text style={st.error}>{error}</Text> : null}
        <Text style={st.hint}>Testing codes: VA-DEMO (Via Alpina), VT-DEMO (Vajolet Towers), PE-DEMO (Picos de Europa), FT-DEMO (Fishermen's Trail), JA-DEMO (Julian Alps) and VA-PAST (past trip).</Text>
        <Text style={st.codeHelp}>Your trip code can be found in your trip confirmation email.</Text>
        <Pressable onPress={() => router.navigate("/explore")} style={({ pressed }) => [st.browse, pressed && { opacity: 0.6 }]}>
          <Text style={st.browseText}>
            Haven't booked a trip yet? <Text style={st.browseLink}>Browse our trips</Text>
          </Text>
          <Feather name="arrow-right" size={16} color={colors.red} />
        </Pressable>
        <Pressable onPress={() => Linking.openURL(TOUR_VIDEO)} accessibilityRole="link" style={({ pressed }) => [st.browse, pressed && { opacity: 0.6 }]}>
          <Text style={st.browseText}>
            New to the app? <Text style={st.browseLink}>Watch this video to get started</Text>
          </Text>
          <Feather name="play-circle" size={16} color={colors.red} />
        </Pressable>
      </Card>

      {bookings.length === 0 ? (
        <View style={{ marginTop: 8 }}>
          <Tag>Welcome</Tag>
          <H2 style={{ fontSize: 24, marginTop: 0 }}>Your trips, maps and trip sheets, all offline</H2>
          <P>Once you add your trip code, your trip appears here.</P>
        </View>
      ) : null}

      {current.length ? <H2>Your trips</H2> : null}
      {current.map(card)}
      {past.length ? <H2 style={{ color: colors.muted }}>Past trips</H2> : null}
      {past.map(card)}

      <Button title="Need help? Please reach out" variant="outline" onPress={emailSupport} style={{ marginTop: 20 }} />
      <FollowUs />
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

function TripCard({ b, active, open, onToggle, onRemove }: { b: Booking; active: boolean; open: boolean; onToggle: () => void; onRemove: () => void }) {
  const status = tripStatus(b);
  const photo = tripPhoto(b.trip);
  const info = useCatalog().find((c) => c.slug === b.trip);
  const trip = useTripContent(b.trip);
  const n = daysUntil(b.start);
  const kicker =
    status === "current" ? "On your trip now" : status === "past" ? "Past trip" : n === 1 ? "Starts tomorrow" : `Starts in ${n} days`;
  return (
    <View style={[st.trip, active && st.tripActive]}>
      <Pressable onPress={onToggle} style={({ pressed }) => pressed && { opacity: 0.85 }}>
        <View style={st.heroText}>
          {photo ? <Image source={photo} style={st.heroImg} /> : null}
          <View style={st.heroShade} />
          <Text style={st.heroKicker}>[ {kicker.toUpperCase()} ]</Text>
          <Text style={st.heroTitle}>{b.tripName}</Text>
          {trip?.subtitle || info?.subtitle ? <Text style={st.heroSub}>{trip?.subtitle || info?.subtitle}</Text> : null}
        </View>
        <View style={st.bar}>
          <View style={{ flex: 1 }}>
            <Text style={st.meta}>{dateRange(b)} · {b.groupSize} {b.groupSize === 1 ? "person" : "people"}</Text>
            {b.sample ? <Text style={st.sample}>Sample booking for testing</Text> : null}
          </View>
          <Text style={st.barLink}>{open ? "Hide" : "Itinerary"}</Text>
          <Feather name={open ? "chevron-up" : "chevron-down"} size={22} color={colors.red} />
        </View>
      </Pressable>
      {open ? <TripBody b={b} onRemove={onRemove} /> : null}
    </View>
  );
}

// What drops down under a trip: key facts, the itinerary, shortcuts, and the booking and hut codes.
function TripBody({ b, onRemove }: { b: Booking; onRemove: () => void }) {
  const { checked } = useStore();
  const [details, setDetails] = useState(false);
  const trip = useTripContent(b.trip);
  const glance = Object.fromEntries(trip?.glance ?? []);
  const nights = b.huts.length;
  const total = trip ? trip.packing.reduce((n, g) => n + g.items.length, 0) : 0;
  const packed = Object.values(checked[b.code] ?? {}).filter(Boolean).length;

  return (
    <View style={st.body}>
      <View style={st.facts}>
        {glance["Duration"] ? <Fact label="Length" value={glance["Duration"]} /> : null}
        {nights ? (b.inns ? <Fact label="Rooms booked" value={`${nights} of ${nights} nights, breakfast included`} /> : <Fact label="Huts booked" value={`${nights} of ${nights} nights, half board`} />) : null}
      </View>
      {trip?.overview.length ? (
        <View style={{ marginBottom: 12 }}>
          <Text style={st.factLabel}>Itinerary</Text>
          {trip.overview.filter(([n]) => n).map(([n, route, , , , night], i) => (
            <View key={n} style={[st.ov, i > 0 && st.ovLine]}>
              <Text style={st.ovDay}>Day {n}</Text>
              <View style={{ flex: 1 }}>
                <Text style={st.ovRoute}>{route}</Text>
                {night && night !== "—" ? <Text style={st.ovMeta}>Overnight: {night.replace("\n", ", ")}</Text> : null}
              </View>
            </View>
          ))}
        </View>
      ) : null}
      {hasMap(b.trip) ? <MapStatus area={areaFor(b.trip)} /> : null}
      <View style={st.quick}>
        <Quick icon="map" label="Route map" onPress={() => router.navigate("/map")} />
        <Quick icon="book-open" label="Trip sheet" onPress={() => router.navigate("/sheet")} />
        <Quick icon="check-square" label={total ? `Packing ${packed}/${total}` : "Packing"} onPress={() => router.navigate("/packing")} />
      </View>
      <Button title={details ? "Hide booking details" : b.inns ? "Booking details & room codes" : "Booking details & hut codes"} variant="outline" onPress={() => setDetails(!details)} />
      {details ? <TripDetail b={b} onRemove={onRemove} /> : null}
    </View>
  );
}

// The offline map's download, under the trip's itinerary.
function MapStatus({ area }: { area: string }) {
  const map = useMapState(area);
  if (map.state === "checking") return null;
  const busy = map.state === "downloading";
  return (
    <Pressable
      disabled={busy || map.state === "ready"}
      onPress={() => downloadMap(area)}
      style={({ pressed }) => [st.mapRow, pressed && { opacity: 0.7 }]}
    >
      <Feather name={map.state === "ready" ? "check-circle" : map.state === "error" ? "alert-circle" : "download"} size={18} color={map.state === "ready" ? colors.green : colors.red} />
      <View style={{ flex: 1 }}>
        <Text style={st.mapRowText}>
          {map.state === "ready"
            ? "Offline map downloaded"
            : busy
              ? `Downloading your offline map… ${Math.round(map.pct ?? 0)}%`
              : map.state === "error"
                ? "Map download didn't finish. Tap to try again"
                : `Download your offline map (approx. ${mapMB(area)} MB)`}
        </Text>
        {busy ? (
          <View style={st.mapBar}>
            <View style={[st.mapBarFill, { width: `${Math.max(3, map.pct ?? 0)}%` }]} />
          </View>
        ) : null}
      </View>
    </Pressable>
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

function TripDetail({ b, onRemove }: { b: Booking; onRemove: () => void }) {
  return (
    <View style={{ marginTop: 14 }}>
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
      <Button title="Remove this trip from the app" variant="outline" onPress={onRemove} style={{ marginTop: 8 }} />
    </View>
  );
}

const st = StyleSheet.create({
  page: { padding: 16, paddingBottom: 40 },
  heroImg: { width: "100%", height: 170, position: "absolute", top: 0, left: 0, backgroundColor: colors.line },
  heroShade: { position: "absolute", top: 0, left: 0, right: 0, height: 170, backgroundColor: "rgba(20,22,24,0.38)" },
  heroText: { height: 170, justifyContent: "flex-end", padding: 16 },
  heroKicker: { fontFamily: fonts.heading, color: "#fff", fontSize: 12, letterSpacing: 1.5, marginBottom: 4 },
  heroTitle: { fontFamily: fonts.headingBold, color: "#fff", fontSize: 26, textTransform: "uppercase", letterSpacing: 0.5 },
  heroSub: { fontFamily: fonts.bodyMedium, color: "#fff", fontSize: 14 },
  bar: { flexDirection: "row", alignItems: "center", gap: 6, paddingHorizontal: 14, paddingVertical: 12 },
  barLink: { fontFamily: fonts.bodyBold, fontSize: 13, color: colors.red },
  body: { paddingHorizontal: 14, paddingBottom: 16, borderTopWidth: 1, borderTopColor: colors.line, paddingTop: 10 },
  codeRow: { flexDirection: "row", gap: 8, alignItems: "stretch" },
  ov: { flexDirection: "row", gap: 10, paddingVertical: 7 },
  ovLine: { borderTopWidth: 1, borderTopColor: colors.line },
  ovDay: { fontFamily: fonts.heading, fontSize: 13, color: colors.red, width: 48, textTransform: "uppercase", paddingTop: 1 },
  ovRoute: { fontFamily: fonts.bodyMedium, fontSize: 14, color: colors.ink },
  ovMeta: { fontFamily: fonts.body, fontSize: 12, color: colors.muted },
  facts: { flexDirection: "row", flexWrap: "wrap", marginBottom: 6 },
  fact: { width: "50%", paddingVertical: 6, paddingRight: 8 },
  factLabel: { fontFamily: fonts.bodyBold, fontSize: 11, color: colors.muted, textTransform: "uppercase", letterSpacing: 0.8 },
  factValue: { fontFamily: fonts.bodyMedium, fontSize: 15, color: colors.ink, marginTop: 2 },
  mapRow: { flexDirection: "row", alignItems: "center", gap: 10, padding: 12, borderRadius: 4, backgroundColor: colors.mist, marginBottom: 10 },
  mapRowText: { fontFamily: fonts.bodyMedium, fontSize: 14, color: colors.ink },
  mapBar: { height: 6, borderRadius: 3, backgroundColor: colors.line, overflow: "hidden", marginTop: 6 },
  mapBarFill: { height: 6, backgroundColor: colors.red },
  quick: { flexDirection: "row", gap: 8, marginBottom: 12 },
  quickBtn: { flex: 1, alignItems: "center", gap: 6, paddingVertical: 12, borderRadius: 4, backgroundColor: colors.mist },
  quickText: { fontFamily: fonts.bodyMedium, fontSize: 12, color: colors.ink },
  trip: { backgroundColor: colors.paper, borderRadius: 6, overflow: "hidden", marginBottom: 14, borderWidth: 1, borderColor: colors.line },
  tripActive: { borderColor: colors.red, borderWidth: 1.5 },
  meta: { fontFamily: fonts.body, fontSize: 14, color: colors.ink },
  sample: { fontFamily: fonts.bodyMedium, fontSize: 12, color: colors.muted, marginTop: 6 },
  input: {
    flex: 1, minWidth: 0, borderWidth: 1, borderColor: colors.line, borderRadius: 3, padding: 12,
    fontFamily: fonts.bodyMedium, fontSize: 16, color: colors.ink, letterSpacing: 1,
  },
  error: { fontFamily: fonts.body, color: colors.red, marginTop: 10 },
  codeHelp: { fontFamily: fonts.body, fontSize: 14, color: colors.ink, marginTop: 12 },
  browse: { flexDirection: "row", alignItems: "center", gap: 6, marginTop: 12, paddingTop: 12, borderTopWidth: 1, borderTopColor: colors.line },
  browseText: { fontFamily: fonts.body, fontSize: 14, color: colors.ink, flexShrink: 1 },
  browseLink: { fontFamily: fonts.bodyBold, color: colors.red },
  hint: { fontFamily: fonts.body, fontSize: 12, color: colors.muted, marginTop: 10 },
  hut: { borderTopWidth: 1, borderTopColor: colors.line, paddingTop: 10, marginTop: 6 },
  hutName: { fontFamily: fonts.heading, fontSize: 16, color: colors.ink, textTransform: "uppercase" },
  hutNight: { fontFamily: fonts.body, fontSize: 13, color: colors.muted },
});
