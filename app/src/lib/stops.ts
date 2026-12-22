// Notable stops along each trip (lunch spots, swims, sights), chosen by the owner. Shown on the map and in the
// day overview, and on the trip sheet.
export type Stop = { day: number; kind: "food" | "swim" | "sight"; name: string; lat: number; lon: number; km: number; text: string };

const STOPS: Record<string, Stop[]> = {
  "swiss-via-alpina": require("../data/stops/swiss-via-alpina.json"),
  "dolomites-hut-to-hut": require("../data/stops/dolomites-hut-to-hut.json"),
  "vajolet-loop": require("../data/stops/vajolet-loop.json"),
  "picos-de-europa-lakes": require("../data/stops/picos-de-europa-lakes.json"),
  "picos-de-europa-vindio": require("../data/stops/picos-de-europa-vindio.json"),
  "picos-de-europa-grand": require("../data/stops/picos-de-europa-grand.json"),
  "portugal-fishermens-trail-alentejo": require("../data/stops/portugal-fishermens-trail-alentejo.json"),
  "portugal-fishermens-trail-algarve": require("../data/stops/portugal-fishermens-trail-algarve.json"),
  "portugal-fishermens-trail-full": require("../data/stops/portugal-fishermens-trail-full.json"),
  "slovenia-julian-alps-summit": require("../data/stops/slovenia-julian-alps-summit.json"),
};

export const stopsFor = (slug: string): Stop[] => STOPS[slug] ?? [];
export const stopIcon = { food: "coffee", swim: "droplet", sight: "camera" } as const;
