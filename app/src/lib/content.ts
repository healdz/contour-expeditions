import catalogJson from "../data/catalog.json";
import viaAlpina from "../data/trips/swiss-via-alpina.json";
import type { CatalogTrip, TripContent } from "./types";

// Trip content is generated from the website and trip sheet by tools/app-data/export.py,
// and bundled in the app so it works with no signal.
export const catalog = catalogJson as CatalogTrip[];

const contents: Record<string, TripContent> = {
  "swiss-via-alpina": viaAlpina as unknown as TripContent,
};

export function tripContent(slug: string): TripContent | undefined {
  return contents[slug];
}
