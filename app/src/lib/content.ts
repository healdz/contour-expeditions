import catalogJson from "../data/catalog.json";
import vajolet from "../data/trips/dolomites-hut-to-hut.json";
import vajoletLoop from "../data/trips/vajolet-loop.json";
import picosGrand from "../data/trips/picos-de-europa-grand.json";
import picosLakes from "../data/trips/picos-de-europa-lakes.json";
import picosVindio from "../data/trips/picos-de-europa-vindio.json";
import ftAlentejo from "../data/trips/portugal-fishermens-trail-alentejo.json";
import ftAlgarve from "../data/trips/portugal-fishermens-trail-algarve.json";
import ftFull from "../data/trips/portugal-fishermens-trail-full.json";
import jaSummit from "../data/trips/slovenia-julian-alps-summit.json";
import viaAlpina from "../data/trips/swiss-via-alpina.json";
import { useStore } from "./store";
import type { CatalogTrip, TripContent } from "./types";
import { inUnits } from "./units";

// Trip content is generated from the website and trip sheet by tools/app-data/export.py,
// and bundled in the app so it works with no signal.
export const catalog = catalogJson as unknown as CatalogTrip[];

const contents: Record<string, TripContent> = {
  "swiss-via-alpina": viaAlpina as unknown as TripContent,
  "dolomites-hut-to-hut": vajolet as unknown as TripContent,
  "vajolet-loop": vajoletLoop as unknown as TripContent,
  "picos-de-europa-lakes": picosLakes as unknown as TripContent,
  "picos-de-europa-vindio": picosVindio as unknown as TripContent,
  "picos-de-europa-grand": picosGrand as unknown as TripContent,
  "portugal-fishermens-trail-alentejo": ftAlentejo as unknown as TripContent,
  "portugal-fishermens-trail-algarve": ftAlgarve as unknown as TripContent,
  "portugal-fishermens-trail-full": ftFull as unknown as TripContent,
  "slovenia-julian-alps-summit": jaSummit as unknown as TripContent,
};

export function tripContent(slug: string): TripContent | undefined {
  return contents[slug];
}

// The same content in the guest's units. Screens that show text use these; tripContent() and catalog are always metric.
export function useTripContent(slug: string | undefined): TripContent | undefined {
  const { units } = useStore();
  const trip = slug ? tripContent(slug) : undefined;
  return trip && inUnits(trip, units);
}
export function useCatalog(): CatalogTrip[] {
  return inUnits(catalog, useStore().units);
}

// Trip photos bundled in the app, so a booked trip's photo shows with no signal.
const localPhotos: Record<string, number> = {
  "swiss-via-alpina": require("../../assets/trips/swiss-via-alpina.jpg"),
  "dolomites-hut-to-hut": require("../../assets/trips/dolomites-hut-to-hut.jpg"),
  "vajolet-loop": require("../../assets/trips/dolomites-hut-to-hut.jpg"),
  // Placeholder drawing until there are real Picos photos.
  "picos-de-europa-lakes": require("../../assets/trips/picos-de-europa.jpg"),
  "picos-de-europa-vindio": require("../../assets/trips/picos-de-europa.jpg"),
  "picos-de-europa-grand": require("../../assets/trips/picos-de-europa.jpg"),
  // Placeholder drawing until there are Fishermen's Trail photos.
  "portugal-fishermens-trail-alentejo": require("../../assets/trips/portugal-fishermens-trail.jpg"),
  "portugal-fishermens-trail-algarve": require("../../assets/trips/portugal-fishermens-trail.jpg"),
  "portugal-fishermens-trail-full": require("../../assets/trips/portugal-fishermens-trail.jpg"),
  "slovenia-julian-alps-summit": require("../../assets/trips/slovenia-julian-alps.jpg"),
};

export function tripPhoto(slug: string): { uri: string } | number | undefined {
  if (localPhotos[slug]) return localPhotos[slug];
  const img = catalog.find((c) => c.slug === slug)?.image;
  return img ? { uri: img } : undefined;
}
