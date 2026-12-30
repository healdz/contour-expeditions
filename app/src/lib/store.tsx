import AsyncStorage from "@react-native-async-storage/async-storage";
import React, { createContext, useContext, useEffect, useMemo, useState } from "react";
import { BOOKINGS, findBooking, normalizeCode, tripStatus } from "./bookings";
import type { Booking } from "./types";
import { defaultUnits, type Units } from "./units";

// Everything the guest does in the app is saved on the phone, so it all works offline.
type Saved = {
  codes: string[]; // trip codes the guest has added
  active?: string; // the trip the Map / Trip Sheet / Packing tabs show
  checked: Record<string, Record<string, boolean>>; // per trip code: packing item -> ticked
  custom: Record<string, string[]>; // per trip code: guest's own packing items
  units?: Units; // miles or kilometres, once the guest has picked
};

const KEY = "contour-app-v1";
const empty: Saved = { codes: [], checked: {}, custom: {} };

type Store = Saved & {
  units: Units;
  setUnits: (u: Units) => void;
  ready: boolean;
  bookings: Booking[];
  activeBooking?: Booking;
  addCode: (code: string) => Booking | undefined;
  removeCode: (code: string) => void;
  setActive: (code: string) => void;
  toggleItem: (item: string) => void;
  addItem: (item: string) => void;
  removeItem: (item: string) => void;
  resetPacking: () => void;
};

const Ctx = createContext<Store | null>(null);

export function StoreProvider({ children }: { children: React.ReactNode }) {
  const [saved, setSaved] = useState<Saved>(empty);
  const [ready, setReady] = useState(false);

  useEffect(() => {
    AsyncStorage.getItem(KEY)
      .then((raw) => raw && setSaved({ ...empty, ...JSON.parse(raw) }))
      .catch(() => {})
      .finally(() => setReady(true));
  }, []);

  const update = (fn: (s: Saved) => Saved) =>
    setSaved((prev) => {
      const next = fn(prev);
      AsyncStorage.setItem(KEY, JSON.stringify(next)).catch(() => {});
      return next;
    });

  const bookings = useMemo(
    () => saved.codes.map((c) => findBooking(c)).filter((b): b is Booking => !!b),
    [saved.codes],
  );

  // The active trip: the one the guest picked, else the current or next upcoming trip, else the latest.
  const activeBooking = useMemo(() => {
    const picked = saved.active && bookings.find((b) => normalizeCode(b.code) === normalizeCode(saved.active!));
    if (picked) return picked;
    const order = { current: 0, upcoming: 1, past: 2 } as const;
    return [...bookings].sort((a, b) => order[tripStatus(a)] - order[tripStatus(b)] || a.start.localeCompare(b.start))[0];
  }, [bookings, saved.active]);

  const key = activeBooking?.code ?? "";

  const store: Store = {
    ...saved,
    units: saved.units ?? defaultUnits(),
    setUnits: (units) => update((s) => ({ ...s, units })),
    ready,
    bookings,
    activeBooking,
    addCode: (code) => {
      const b = findBooking(code);
      if (b) update((s) => ({ ...s, codes: s.codes.includes(b.code) ? s.codes : [...s.codes, b.code], active: b.code }));
      return b;
    },
    removeCode: (code) => update((s) => ({ ...s, codes: s.codes.filter((c) => c !== code), active: s.active === code ? undefined : s.active })),
    setActive: (code) => update((s) => ({ ...s, active: code })),
    toggleItem: (item) =>
      update((s) => ({ ...s, checked: { ...s.checked, [key]: { ...s.checked[key], [item]: !s.checked[key]?.[item] } } })),
    addItem: (item) => update((s) => ({ ...s, custom: { ...s.custom, [key]: [...(s.custom[key] ?? []), item] } })),
    removeItem: (item) =>
      update((s) => ({ ...s, custom: { ...s.custom, [key]: (s.custom[key] ?? []).filter((i) => i !== item) } })),
    resetPacking: () => update((s) => ({ ...s, checked: { ...s.checked, [key]: {} } })),
  };

  return <Ctx.Provider value={store}>{children}</Ctx.Provider>;
}

export function useStore() {
  const s = useContext(Ctx);
  if (!s) throw new Error("useStore outside StoreProvider");
  return s;
}

export const ALL_CODES_FOR_TESTING = BOOKINGS.map((b) => b.code);
