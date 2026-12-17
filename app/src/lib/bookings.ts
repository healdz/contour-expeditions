import type { Booking } from "./types";

// Bookings the app knows about, looked up by trip code.
// For now Claude adds each guest's booking here when Zane sends the details;
// later this moves online (see "Automating bookings" on the to-do list).
// Codes are matched without caring about case or spaces.
export const BOOKINGS: Booking[] = [
  {
    code: "VA-DEMO",
    trip: "swiss-via-alpina",
    tripName: "Swiss Alps: Via Alpina",
    guest: "Sample Guest",
    groupSize: 2,
    start: "2027-07-14",
    end: "2027-07-17",
    sample: true,
    huts: [
      {
        hut: "Rotstockhütte",
        night: "2027-07-14",
        code: "SAMPLE-ROT-1234",
        details: [
          ["Check-in", "From approx. 2 pm"],
          ["Dinner", "Approx. 6:30 pm (half board: dinner and breakfast)"],
          ["Pay at the hut", "Drinks and extras, cash or card"],
        ],
      },
      {
        hut: "Gspaltenhornhütte",
        night: "2027-07-15",
        code: "SAMPLE-GSP-5678",
        details: [
          ["Check-in", "From approx. 2 pm"],
          ["Dinner", "Approx. 6:30 pm (half board: dinner and breakfast)"],
          ["Pay at the hut", "Drinks and extras; bring some Swiss francs in cash"],
        ],
      },
      {
        hut: "Blüemlisalphütte",
        night: "2027-07-16",
        code: "SAMPLE-BLU-9012",
        details: [
          ["Check-in", "From approx. 2 pm"],
          ["Dinner", "Approx. 6:30 pm (half board: dinner and breakfast)"],
          ["Pay at the hut", "Drinks and extras, cash or card"],
        ],
      },
    ],
    notes: "This is a sample booking for testing the app. Hut codes and times are placeholders.",
  },
  {
    code: "VA-PAST",
    trip: "swiss-via-alpina",
    tripName: "Swiss Alps: Via Alpina",
    guest: "Sample Guest",
    groupSize: 2,
    start: "2026-08-03",
    end: "2026-08-06",
    sample: true,
    huts: [],
    notes: "A sample past trip, to show how repeat guests see their history.",
  },
];

export const normalizeCode = (s: string) => s.toUpperCase().replace(/\s+/g, "");

export function findBooking(code: string): Booking | undefined {
  const c = normalizeCode(code);
  return BOOKINGS.find((b) => normalizeCode(b.code) === c);
}

export type TripStatus = "current" | "upcoming" | "past";

// YYYY-MM-DD in the phone's own time zone (toISOString would give the UTC date, a day off in Europe after midnight).
export const localISO = (d: Date) =>
  `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;

export function tripStatus(b: Booking, today = new Date()): TripStatus {
  const d = localISO(today);
  if (d > b.end) return "past";
  if (d >= b.start) return "current";
  return "upcoming";
}

export function formatDate(iso: string, opts: Intl.DateTimeFormatOptions = { day: "numeric", month: "short", year: "numeric" }) {
  const [y, m, d] = iso.split("-").map(Number);
  return new Date(y, m - 1, d).toLocaleDateString("en-US", opts);
}

export function dateRange(b: Booking) {
  return `${formatDate(b.start, { day: "numeric", month: "short" })} – ${formatDate(b.end)}`;
}
