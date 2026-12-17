export type Pair = [string, string];
export type Section = { heading: string; paragraphs: string[] };
export type RoutePoint = [number, number, number]; // lat, lon, elevation (m)

export type TripDay = {
  n: number;
  title: string;
  stats: Pair[];
  sections: Section[];
  stops: string[];
  route: RoutePoint[];
};

export type TripPoint = { lat: number; lon: number; ele: number; name: string; desc: string };

export type TripContent = {
  slug: string;
  name: string;
  subtitle: string;
  glance: Pair[];
  overview: string[][];
  days: TripDay[];
  points: TripPoint[];
  before: Pair[];
  after: Pair[];
  getting: Section[];
  packing: { heading: string; note?: string; items: string[] }[];
  safety: Pair[];
  contact: Pair[];
  disclaimer: string;
  emergency: { rescue: string; europe: string; support: string; line24: string };
  map?: TripMap;
};

// Offline topo map: tiles downloaded to the phone when the trip is added (see lib/offlineMap.ts).
export type TripMap = { id: string; template: string; attribution: string; tiles: [number, number, number][] };

export type DateRow = [string, string, string]; // label, price, status (available / limited / waitlist...)

export type TripInfo = {
  duration?: string;
  difficulty?: number;
  max_elev?: string;
  start_end?: string;
  accommodation?: string;
  activities?: string;
  group?: string;
  price?: string;
  deposit?: string;
  itinerary?: [string, string, string][]; // title, stats, description
  included?: string[];
  excluded?: string[];
  fitness?: string;
  dates?: DateRow[];
};

export type TripVariant = TripInfo & { key: string; value: string; label: string; name: string; blurb: string };

export type CatalogTrip = {
  slug: string;
  type: "guided" | "unguided";
  name: string;
  subtitle: string;
  price: string;
  duration: string;
  difficulty?: number;
  summary: string;
  image: string | null;
  url: string;
  overview: string;
  why: [string, string][];
  hero: string | null;
  gallery: { url: string; alt: string }[];
  info: TripInfo;
  variants: TripVariant[];
  book: string;
};

export type HutBooking = {
  hut: string;
  night: string; // ISO date of the night
  code: string; // reservation code
  details: Pair[]; // check-in, dinner, payment at the hut, notes...
};

export type Booking = {
  code: string; // the trip code the guest enters
  trip: string; // content slug
  tripName: string;
  guest: string;
  groupSize: number;
  start: string; // ISO date
  end: string;
  huts: HutBooking[];
  notes?: string;
  sample?: boolean;
};
