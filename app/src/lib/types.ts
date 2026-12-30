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
  lift?: { name: string; from: string; to: string; coords: RoutePoint[]; after?: boolean }; // a cable car ride before the walk (after: at the end of the day)
};

export type TripPoint = { lat: number; lon: number; ele: number; name: string; desc: string };

export type TripContent = {
  slug: string;
  name: string;
  subtitle: string;
  glance: Pair[];
  overview: string[][];
  days: TripDay[];
  loop?: boolean; // starts and ends at the same place, so days can share a trail
  points: TripPoint[];
  before: Pair[];
  after: Pair[];
  getting: Section[];
  gettingLabel?: string; // tab name for "getting", when it isn't "Getting there" (inn-to-inn trips with transfers)
  packing: { heading: string; items: string[] }[];
  safety: Pair[];
  safetyLabel?: string; // tab name for "safety", when it isn't "Safety & huts"
  contact: Pair[];
  disclaimer: string;
  emergency: { rescue: string; rescueName?: string; europe: string; support: string; line24: string };
};

export type ItineraryDay = { title: string; meta: string; text: string };

export type CatalogVariant = {
  key: string;
  label: string;
  name: string;
  blurb: string;
  duration: string;
  price: string;
  difficulty?: number;
  max_elev: string;
  accommodation: string;
  fitness: string;
  faqs: Pair[];
  itinerary: ItineraryDay[];
  included: string[];
  excluded: string[];
  book: string;
};

export type CatalogTrip = {
  slug: string;
  type: "guided" | "unguided";
  name: string;
  subtitle: string;
  price: string;
  price_confirmed: boolean;
  duration: string;
  difficulty?: number;
  summary: string;
  overview: string;
  why: Pair[];
  facts: Pair[];
  fitness: string;
  itinerary: ItineraryDay[];
  included: string[];
  excluded: string[];
  variants: CatalogVariant[];
  faqs: Pair[];
  image: string | null;
  hero: string | null;
  gallery: { url: string; alt: string }[];
  url: string;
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
  inns?: boolean; // guesthouses with breakfast rather than mountain huts (the huts list holds the guesthouses)
};
