import Feather from "@expo/vector-icons/Feather";
import { useState } from "react";
import { Pressable, ScrollView, StyleSheet, Text, TextInput, View } from "react-native";
import { NoContent, NoTrip } from "../../components/NoTrip";
import { Button, Card, H3, P } from "../../components/ui";
import { tripContent } from "../../lib/content";
import { useStore } from "../../lib/store";
import { convertText } from "../../lib/units";
import { colors, fonts } from "../../lib/theme";

// Packing checklist: the trip sheet's list plus the guest's own items. Ticks are saved on the phone.
export default function Packing() {
  const { activeBooking, checked, custom, toggleItem, addItem, removeItem, resetPacking, units } = useStore();
  const [text, setText] = useState("");
  if (!activeBooking) return <NoTrip what="packing list" />;
  const trip = tripContent(activeBooking.trip);
  if (!trip) return <NoContent name={activeBooking.tripName} />;

  const ticks = checked[activeBooking.code] ?? {};
  const mine = custom[activeBooking.code] ?? [];
  const groups = [...trip.packing, ...(mine.length ? [{ heading: "My own items", items: mine }] : [])];
  const all = groups.flatMap((g) => g.items.map((i) => `${g.heading}|${i}`));
  const done = all.filter((k) => ticks[k]).length;

  const add = () => {
    const t = text.trim();
    if (t && !mine.includes(t)) addItem(t);
    setText("");
  };

  return (
    <ScrollView contentContainerStyle={st.page}>
      <View style={st.progressWrap}>
        <Text style={st.progressText}>
          {done} of {all.length} packed
        </Text>
        <View style={st.bar}>
          <View style={[st.barFill, { width: `${all.length ? (done / all.length) * 100 : 0}%` }]} />
        </View>
      </View>

      {groups.map((g) => (
        <Card key={g.heading}>
          <H3>{g.heading}</H3>
          {g.items.map((item) => {
            const key = `${g.heading}|${item}`;
            const on = !!ticks[key];
            // Ticks are saved under the metric wording, so they stay put when the units change. The guest's own items are never reworded.
            const [name, ...rest] = (g.heading === "My own items" ? item : convertText(item, units)).split(" — ");
            return (
              <Pressable key={key} onPress={() => toggleItem(key)} style={st.item}>
                <View style={[st.box, on && st.boxOn]}>{on ? <Feather name="check" size={16} color="#fff" /> : null}</View>
                <View style={{ flex: 1 }}>
                  <Text style={[st.itemName, on && st.itemDone]}>{name}</Text>
                  {rest.length ? <Text style={st.itemNote}>{rest.join(" — ")}</Text> : null}
                </View>
                {g.heading === "My own items" ? (
                  <Pressable onPress={() => removeItem(item)} hitSlop={10}>
                    <Feather name="x" size={18} color={colors.muted} />
                  </Pressable>
                ) : null}
              </Pressable>
            );
          })}
        </Card>
      ))}

      <Card>
        <H3>Add your own item</H3>
        <TextInput
          value={text}
          onChangeText={setText}
          onSubmitEditing={add}
          placeholder="e.g. Phone charger"
          placeholderTextColor={colors.muted}
          style={st.input}
        />
        <Button title="Add item" onPress={add} />
      </Card>
      <P style={{ color: colors.muted, fontSize: 13 }}>Your ticks are saved on this phone.</P>
      <Button title="Untick everything" variant="outline" onPress={resetPacking} />
    </ScrollView>
  );
}

const st = StyleSheet.create({
  page: { padding: 16, paddingBottom: 40 },
  progressWrap: { marginBottom: 14 },
  progressText: { fontFamily: fonts.heading, fontSize: 16, color: colors.ink, textTransform: "uppercase", marginBottom: 6 },
  bar: { height: 8, backgroundColor: colors.line, borderRadius: 4, overflow: "hidden" },
  barFill: { height: 8, backgroundColor: colors.green },
  item: { flexDirection: "row", gap: 12, paddingVertical: 9, alignItems: "flex-start" },
  box: { width: 24, height: 24, borderRadius: 4, borderWidth: 2, borderColor: colors.ink, alignItems: "center", justifyContent: "center", marginTop: 1 },
  boxOn: { backgroundColor: colors.green, borderColor: colors.green },
  itemName: { fontFamily: fonts.bodyMedium, fontSize: 15, color: colors.ink },
  itemDone: { color: colors.muted, textDecorationLine: "line-through" },
  itemNote: { fontFamily: fonts.body, fontSize: 13, color: colors.muted, marginTop: 2, lineHeight: 18 },
  input: { borderWidth: 1, borderColor: colors.line, borderRadius: 3, padding: 12, marginBottom: 10, fontFamily: fonts.body, fontSize: 16, color: colors.ink },
});
