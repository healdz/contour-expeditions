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
    // Test code for the 4-day Vajolet Towers loop from Vigo di Fassa (owner, 2026-12-21). Rifugio codes and times are placeholders.
    code: "VT-DEMO",
    trip: "vajolet-loop",
    tripName: "Dolomites: Vajolet Towers",
    guest: "Sample Guest",
    groupSize: 2,
    start: "2027-08-10",
    end: "2027-08-13",
    sample: true,
    huts: [
      {
        hut: "Rifugio Roda di Vael",
        night: "2027-08-10",
        code: "SAMPLE-RDV-8642",
        details: [
          ["Check-in", "From approx. 2 pm"],
          ["Dinner", "Approx. 7 pm (half board: dinner and breakfast)"],
          ["Pay at the rifugio", "Drinks and extras; bring some euros in cash"],
        ],
      },
      {
        hut: "Rifugio Vajolet",
        night: "2027-08-11",
        code: "SAMPLE-VAJ-2468",
        details: [
          ["Check-in", "From approx. 2 pm"],
          ["Dinner", "Approx. 7 pm (half board: dinner and breakfast)"],
          ["Pay at the rifugio", "Drinks, showers and extras; bring some euros in cash"],
        ],
      },
      {
        hut: "Rifugio Antermoia",
        night: "2027-08-12",
        code: "SAMPLE-ANT-1357",
        details: [
          ["Check-in", "From approx. 2 pm"],
          ["Dinner", "Approx. 7 pm (half board: dinner and breakfast)"],
          ["Pay at the rifugio", "Drinks and extras; bring some euros in cash"],
        ],
      },
    ],
    notes: "This is a sample booking for testing the app. Rifugio codes and times are placeholders.",
  },
  {
    // Test code for the Anillo de Picos, Lakes Loop. Refuge codes and times are placeholders. The other two loops are
    // also in the app: use trip "picos-de-europa-vindio" or "picos-de-europa-grand" for a real booking.
    code: "PE-DEMO",
    trip: "picos-de-europa-lakes",
    tripName: "Anillo de Picos: Lakes Loop",
    guest: "Sample Guest",
    groupSize: 2,
    start: "2027-07-06",
    end: "2027-07-08",
    sample: true,
    huts: [
      {
        hut: "Refugio de Vegarredonda",
        night: "2027-07-06",
        code: "SAMPLE-VRD-3579",
        details: [
          ["Check-in", "From approx. 2 pm"],
          ["Dinner", "Approx. 8 pm (half board: dinner and breakfast)"],
          ["Pay at the refuge", "Drinks, packed lunches and extras; bring some euros in cash"],
        ],
      },
      {
        hut: "Refugio de Vega de Ario",
        night: "2027-07-07",
        code: "SAMPLE-ARI-9753",
        details: [
          ["Check-in", "From approx. 2 pm"],
          ["Dinner", "Approx. 8 pm (half board: dinner and breakfast)"],
          ["Pay at the refuge", "Drinks, packed lunches and extras; bring some euros in cash"],
        ],
      },
    ],
    notes: "This is a sample booking for testing the app. Refuge codes and times are placeholders.",
  },
  {
    // Test code for the Fishermen's Trail, Alentejo Coast. Guesthouse names, codes and times are placeholders. The other two
    // walks are also in the app: use trip "portugal-fishermens-trail-algarve" or "portugal-fishermens-trail-full".
    code: "FT-DEMO",
    trip: "portugal-fishermens-trail-alentejo",
    tripName: "Fishermen's Trail: Alentejo Coast",
    guest: "Sample Guest",
    groupSize: 2,
    start: "2027-04-12",
    end: "2027-04-16",
    sample: true,
    inns: true,
    huts: [
      {
        hut: "Guesthouse in Vila Nova de Milfontes",
        night: "2027-04-12",
        code: "SAMPLE-MIL-2468",
        details: [
          ["Check-in", "From approx. 3 pm; your bag is waiting at reception"],
          ["Breakfast", "Included, usually from approx. 8 am"],
          ["Bags", "Leave your bag at reception by 9 am, labelled for your next guesthouse"],
        ],
      },
      {
        hut: "Guesthouse in Almograve",
        night: "2027-04-13",
        code: "SAMPLE-ALM-1357",
        details: [
          ["Check-in", "From approx. 3 pm; your bag is waiting at reception"],
          ["Breakfast", "Included, usually from approx. 8 am"],
          ["Bags", "Leave your bag at reception by 9 am, labelled for your next guesthouse"],
        ],
      },
      {
        hut: "Guesthouse in Zambujeira do Mar",
        night: "2027-04-14",
        code: "SAMPLE-ZAM-8642",
        details: [
          ["Check-in", "From approx. 3 pm; your bag is waiting at reception"],
          ["Breakfast", "Included, usually from approx. 8 am"],
          ["Bags", "Leave your bag at reception by 9 am, labelled for your next guesthouse"],
        ],
      },
      {
        hut: "Guesthouse in Odeceixe",
        night: "2027-04-15",
        code: "SAMPLE-ODX-7531",
        details: [
          ["Check-in", "From approx. 3 pm; your bag is waiting at reception"],
          ["Breakfast", "Included, usually from approx. 8 am"],
          ["Bags", "Leave your bag at reception by 9 am, labelled for your next guesthouse"],
        ],
      },
    ],
    notes: "This is a sample booking for testing the app. Guesthouses, codes and transfer times are placeholders. Airport pickup on Day 1 and drop-off on Day 5 are included.",
  },
  {
    // Test code for the Julian Alps, Triglav Summit trek (6 days). Hut codes and times are placeholders.
    code: "JA-DEMO",
    trip: "slovenia-julian-alps-summit",
    tripName: "Julian Alps: Triglav Summit",
    guest: "Sample Guest",
    groupSize: 2,
    start: "2027-07-19",
    end: "2027-07-24",
    sample: true,
    huts: [
      {
        hut: "Vodnikov dom na Velem polju",
        night: "2027-07-19",
        code: "SAMPLE-VOD-1122",
        details: [
          ["Check-in", "From approx. 2 pm"],
          ["Dinner", "Approx. 6:30 pm (half board: dinner and breakfast)"],
          ["Pay at the hut", "Drinks, lunches and extras; bring euros in cash"],
        ],
      },
      {
        hut: "Dom Planika pod Triglavom",
        night: "2027-07-20",
        code: "SAMPLE-PLA-3344",
        details: [
          ["Check-in", "From approx. 2 pm"],
          ["Dinner", "Approx. 6:30 pm (half board: dinner and breakfast)"],
          ["Pay at the hut", "Drinks, lunches and extras; bring euros in cash"],
        ],
      },
      {
        hut: "Tržaška koča na Doliču",
        night: "2027-07-21",
        code: "SAMPLE-DOL-5566",
        details: [
          ["Check-in", "From approx. 2 pm"],
          ["Dinner", "Approx. 6:30 pm (half board: dinner and breakfast)"],
          ["Pay at the hut", "Drinks, lunches and extras; bring euros in cash"],
        ],
      },
      {
        hut: "Koča pri Triglavskih jezerih",
        night: "2027-07-22",
        code: "SAMPLE-TJE-7788",
        details: [
          ["Check-in", "From approx. 2 pm"],
          ["Dinner", "Approx. 6:30 pm (half board: dinner and breakfast)"],
          ["Pay at the hut", "Drinks, lunches and extras; bring euros in cash"],
        ],
      },
      {
        hut: "Dom na Komni",
        night: "2027-07-23",
        code: "SAMPLE-KOM-9900",
        details: [
          ["Check-in", "From approx. 2 pm"],
          ["Dinner", "Approx. 6:30 pm (half board: dinner and breakfast)"],
          ["Pay at the hut", "Drinks, lunches and extras; bring euros in cash"],
        ],
      },
    ],
    notes: "This is a sample booking for testing the app. Hut codes and times are placeholders. The summit day needs via ferrata kit (harness, lanyard, helmet).",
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

export function tripStatus(b: Booking, today = new Date()): TripStatus {
  const d = today.toISOString().slice(0, 10);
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
