// Trail junctions along each trip's route, with directions (made by tools/map-builder/junctions.py from
// OpenStreetMap trails and signposts). `draft` is true until the owner has checked the directions on the ground.
export type Junction = {
  day: number;
  n: number;
  lat: number;
  lon: number;
  km: number;
  ele: number;
  title: string;
  text: string;
  signpost: string | null;
  draft: boolean;
};

const JUNCTIONS: Record<string, Junction[]> = {
  "swiss-via-alpina": require("../data/junctions/swiss-via-alpina.json"),
  "dolomites-hut-to-hut": require("../data/junctions/dolomites-hut-to-hut.json"),
  "vajolet-loop": require("../data/junctions/vajolet-loop.json"),
  "picos-de-europa-lakes": require("../data/junctions/picos-de-europa-lakes.json"),
  "picos-de-europa-vindio": require("../data/junctions/picos-de-europa-vindio.json"),
  "picos-de-europa-grand": require("../data/junctions/picos-de-europa-grand.json"),
  "portugal-fishermens-trail-alentejo": require("../data/junctions/portugal-fishermens-trail-alentejo.json"),
  "portugal-fishermens-trail-algarve": require("../data/junctions/portugal-fishermens-trail-algarve.json"),
  "portugal-fishermens-trail-full": require("../data/junctions/portugal-fishermens-trail-full.json"),
  "slovenia-julian-alps-summit": require("../data/junctions/slovenia-julian-alps-summit.json"),
};

export const junctionsFor = (slug: string): Junction[] => JUNCTIONS[slug] ?? [];
