import React from "react";
import { Pressable, StyleProp, StyleSheet, Text, TextStyle, View, ViewStyle } from "react-native";
import Svg, { ClipPath, Defs, G, Path } from "react-native-svg";
import { colors, fonts } from "../lib/theme";

const RIDGE =
  "c3-2.5 5.5-5.5 8-7 1.6 1 2.6 2.4 3.8 3.2 2.2-3.7 4.2-7.2 6.7-9.2 2.6 2.3 4.6 5 6.6 7.3 1.2-.9 2.3-1.6 3.4-1.9 1.7 1.4 3.4 3 5.5 4.6";
const HEX = "M20 3.2 34.6 11.6v16.8L20 36.8 5.4 28.4V11.6z";

// The Contour Expeditions logo, the same drawing as the website header: a light grey sky over
// stacked ridgelines 2.2 apart, every third one bold, the middle bold one red.
const LINES = Array.from({ length: 13 }, (_, k) => k);
export function Logo({ size = 32, color = colors.ink }: { size?: number; color?: string }) {
  return (
    <Svg width={size} height={size} viewBox="0 0 40 40">
      <Defs>
        <ClipPath id="hex">
          <Path d={HEX} />
        </ClipPath>
      </Defs>
      <G fill="none" strokeLinecap="round" strokeLinejoin="round">
        <G clipPath="url(#hex)">
          <Path d={`M-1 0V23.5H3${RIDGE}H41V0Z`} fill="#eef0f1" stroke="none" />
          {LINES.filter((k) => k % 3 !== 0 || k > 6).map((k) => (
            <Path key={k} d={`M3 ${23.5 + 2.2 * k}${RIDGE}`} stroke="#8a9196" strokeWidth={0.3} />
          ))}
          {[0, 3, 6].map((k) => (
            <Path
              key={k}
              d={`M3 ${23.5 + 2.2 * k}${RIDGE}`}
              stroke={k === 3 ? colors.red : color}
              strokeWidth={k === 3 ? 1 : 0.9}
            />
          ))}
        </G>
        <Path d={HEX} stroke={color} strokeWidth={1.8} />
      </G>
    </Svg>
  );
}

// Bracketed label, like "[ UNGUIDED ]" on the website.
export function Tag({ children, color = colors.red }: { children: string; color?: string }) {
  return <Text style={[s.tag, { color }]}>[ {children.toUpperCase()} ]</Text>;
}

export function H1({ children, style }: { children: React.ReactNode; style?: TextStyle }) {
  return <Text style={[s.h1, style]}>{children}</Text>;
}
export function H2({ children, style }: { children: React.ReactNode; style?: TextStyle }) {
  return <Text style={[s.h2, style]}>{children}</Text>;
}
export function H3({ children, style }: { children: React.ReactNode; style?: TextStyle }) {
  return <Text style={[s.h3, style]}>{children}</Text>;
}
export function P({ children, style }: { children: React.ReactNode; style?: TextStyle }) {
  return <Text style={[s.p, style]}>{children}</Text>;
}

export function Card({ children, style }: { children: React.ReactNode; style?: StyleProp<ViewStyle> }) {
  return <View style={[s.card, style]}>{children}</View>;
}

export function Button({
  title,
  onPress,
  variant = "primary",
  style,
}: {
  title: string;
  onPress: () => void;
  variant?: "primary" | "outline" | "danger";
  style?: ViewStyle;
}) {
  const bg = variant === "primary" ? colors.ink : variant === "danger" ? colors.red : "transparent";
  const fg = variant === "outline" ? colors.ink : "#fff";
  return (
    <Pressable
      onPress={onPress}
      style={({ pressed }) => [s.btn, { backgroundColor: bg, opacity: pressed ? 0.75 : 1 }, variant === "outline" && s.btnOutline, style]}
    >
      <Text style={[s.btnText, { color: fg }]}>{title.toUpperCase()}</Text>
    </Pressable>
  );
}

export function Rows({ rows }: { rows: [string, string][] }) {
  return (
    <View>
      {rows.map(([k, v], i) => (
        <View key={k + i} style={[s.row, i > 0 && s.rowLine]}>
          <Text style={s.rowKey}>{k}</Text>
          <Text style={s.rowVal}>{v}</Text>
        </View>
      ))}
    </View>
  );
}

export function Chips({ options, value, onChange, large }: { options: { key: string; label: string }[]; value: string; onChange: (k: string) => void; large?: boolean }) {
  return (
    <View style={[s.chips, large && s.chipsLarge]}>
      {options.map((o) => {
        const on = o.key === value;
        return (
          <Pressable key={o.key} onPress={() => onChange(o.key)} style={[s.chip, large && s.chipLarge, on && s.chipOn]}>
            <Text style={[s.chipText, large && s.chipTextLarge, on && s.chipTextOn]}>{o.label}</Text>
          </Pressable>
        );
      })}
    </View>
  );
}

export const s = StyleSheet.create({
  tag: { fontFamily: fonts.heading, fontSize: 12, letterSpacing: 1.5, marginBottom: 4 },
  h1: { fontFamily: fonts.headingBold, fontSize: 28, color: colors.ink, textTransform: "uppercase", letterSpacing: 0.5 },
  h2: { fontFamily: fonts.heading, fontSize: 20, color: colors.ink, textTransform: "uppercase", letterSpacing: 0.5, marginTop: 8, marginBottom: 8 },
  h3: { fontFamily: fonts.heading, fontSize: 16, color: colors.ink, textTransform: "uppercase", letterSpacing: 0.5, marginBottom: 6 },
  p: { fontFamily: fonts.body, fontSize: 15, lineHeight: 22, color: colors.ink, marginBottom: 8 },
  card: { backgroundColor: colors.paper, borderWidth: 1, borderColor: colors.line, borderRadius: 4, padding: 16, marginBottom: 14 },
  btn: { paddingVertical: 12, paddingHorizontal: 18, borderRadius: 3, alignItems: "center" },
  btnOutline: { borderWidth: 1.5, borderColor: colors.ink },
  btnText: { fontFamily: fonts.heading, fontSize: 14, letterSpacing: 1.2 },
  row: { flexDirection: "row", paddingVertical: 8, gap: 12 },
  rowLine: { borderTopWidth: 1, borderTopColor: colors.line },
  rowKey: { fontFamily: fonts.bodyBold, fontSize: 13, color: colors.muted, width: 120 },
  rowVal: { fontFamily: fonts.body, fontSize: 14, color: colors.ink, flex: 1, lineHeight: 20 },
  chips: { flexDirection: "row", flexWrap: "wrap", gap: 8, marginBottom: 12 },
  chip: { borderWidth: 1, borderColor: colors.line, borderRadius: 20, paddingVertical: 6, paddingHorizontal: 12, backgroundColor: colors.paper },
  chipOn: { backgroundColor: colors.ink, borderColor: colors.ink },
  chipText: { fontFamily: fonts.bodyMedium, fontSize: 13, color: colors.ink },
  chipTextOn: { color: "#fff" },
  // Bigger tabs (trip sheet sections, owner 2026-12-22: easier to see).
  chipsLarge: { flexWrap: "nowrap", gap: 10 },
  chipLarge: { paddingVertical: 10, paddingHorizontal: 18, borderRadius: 24, borderWidth: 1.5 },
  chipTextLarge: { fontFamily: fonts.heading, fontSize: 16, letterSpacing: 0.8, textTransform: "uppercase" },
});
