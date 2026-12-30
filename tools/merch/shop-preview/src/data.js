// Everything the shop shows. Prices are suggestions until Zane confirms them.
window.SHOP = {
  trips: [
    { id: "via-alpina", name: "Swiss Via Alpina", place: "Switzerland", page: "swiss-via-alpina", map: "Our four-day trek from Lauterbrunnen to Kandersteg, with the route in red.", photo: "swiss-via-alpina" },
    { id: "vajolet", name: "Vajolet Towers", place: "Dolomites, Italy", page: "dolomites-hut-to-hut", map: "The Rosengarten group, with our four-day route from Vigo di Fassa in red.", photo: "dolomites-hut-to-hut" },
    { id: "triglav", name: "Triglav", place: "Julian Alps, Slovenia", page: "slovenia-julian-alps", map: "Mount Triglav and the Seven Lakes valley, with our six-day route in red.", photo: "slovenia-julian-alps" },
    { id: "picos", name: "Anillo de Picos", place: "Picos de Europa, Spain", page: "picos-de-europa", map: "The western Picos, with our five-day Vindio Ring in red.", photo: "picos-de-europa" },
    { id: "fishermens", name: "Fishermen's Trail", place: "Portugal", page: "portugal-fishermens-trail", map: "The Alentejo coast from Vila Nova de Milfontes to Odeceixe, with our route in red.", photo: "portugal-fishermens-trail" },
    { id: "multisport", name: "Dolomites Multisport", place: "Dolomites, Italy", page: "dolomites-multisport", map: "The Sella group, between Passo Gardena and Passo Pordoi.", photo: "dolomites-multisport" },
    { id: "balkans", name: "Balkans Bikepacking", place: "Montenegro", page: "balkans-bikepacking", map: "The Durmitor mountains above Žabljak, on the way through Montenegro.", photo: "balkans-bikepacking" },
    { id: "huayhuash", name: "Huayhuash", place: "Peru", page: "peru-huayhuash", map: "The Cordillera Huayhuash, the range our Peru treks go around.", photo: "peru-huayhuash" },
    { id: "chimborazo", name: "Chimborazo", place: "Ecuador", page: "ecuador-mountaineering", map: "The volcano Chimborazo, 6,263 m high.", photo: "ecuador-mountaineering" },
    { id: "cotopaxi", name: "Cotopaxi", place: "Ecuador", page: "ecuador-mountaineering", map: "The volcano Cotopaxi, 5,897 m high, and its crater.", photo: "ecuador-mountaineering" },
    { id: "morocco", name: "Moroccan Surf Safari", place: "Taghazout, Morocco", page: "morocco-surf-safari", map: "The coast at Taghazout, where our surf trip stays, and the hills behind it.", photo: "morocco-surf-safari" }
  ],
  products: [
    { id: "hoodie-hex", kind: "tops", name: "Trip Map Hoodie", price: 78, map: true, fits: true, sizes: "top", colors: ["Black"], imgs: ["hoodie-hex-{fit}-{trip}", "hoodie-front"], alt: "Back of a black hoodie with a white hexagon showing the {trip} map",
      text: "Our logo is on the left chest. On the back is the logo's white hexagon, filled with the real contour lines of the trip you pick.", facts: ["Heavy cotton-blend fleece with a front pocket", "Printed logo on the chest, large print on the back"] },
    { id: "tee-hex", kind: "tees", name: "Trip Map T-Shirt", price: 38, map: true, fits: true, sizes: "top", colors: ["Black"], imgs: ["tee-hex-{fit}-{trip}", "tee-front"], alt: "Back of a black T-shirt with a white hexagon showing the {trip} map",
      text: "The same design as the Trip Map Hoodie, on a T-shirt. The logo is on the left chest and the map of your trip is on the back.", facts: ["Heavyweight cotton", "Printed logo on the chest, large print on the back"] },
    { id: "hoodie-line", kind: "tops", name: "Contour Line Hoodie", price: 78, map: true, fits: true, sizes: "top", colors: ["Black"], imgs: ["hoodie-line-{fit}-{trip}", "hoodie-front"], alt: "Back of a black hoodie with the {trip} map in white lines",
      text: "The map is drawn in white lines straight onto the black fabric. There's less ink than on the Trip Map Hoodie, so the print feels softer.", facts: ["Heavy cotton-blend fleece with a front pocket", "Printed logo on the chest, line print on the back"] },
    { id: "bottle", kind: "gear", name: "Trip Map Bottle", price: 38, map: true, colors: ["Green"], imgs: ["bottle-{trip}"], alt: "Green steel water bottle with the {trip} map in white lines",
      text: "A steel water bottle with the map of your trip on the front.", facts: ["Insulated steel, 17 oz (500 ml)", "Wash it by hand to protect the print"] },
    { id: "sticker", kind: "gear", name: "Trip Map Stickers", price: 12, unit: "for 3", map: true, colors: [], imgs: ["sticker-{trip}"], alt: "Hexagon sticker with the {trip} map on a laptop",
      text: "A set of three vinyl stickers with the map of the trip you pick.", facts: ["Three stickers, each 3 in (7.5 cm) high", "Sticks to laptops, bottles and helmets"] },
    { id: "crew-ridge", kind: "tops", name: "Ridgeline Pullover", price: 68, sizes: "top", colors: ["Forest green"], imgs: ["crew-ridge"], alt: "Green crewneck pullover with ridgelines across the chest",
      text: "The ridgelines from our logo, stretched across the chest of a green crewneck.", facts: ["Heavy cotton-blend fleece", "One cut for men and women"] },
    { id: "quarterzip", kind: "tops", name: "Quarter-Zip Pullover", price: 68, sizes: "top", colors: ["Natural"], imgs: ["quarterzip"], alt: "Natural white quarter-zip pullover with the Contour logo on the chest",
      text: "A plain quarter zip with our logo stitched on the left chest.", facts: ["Cotton-blend fleece", "Stitched logo", "One cut for men and women"] },
    { id: "tee-profile", kind: "tees", name: "Elevation Profile T-Shirt", price: 36, sizes: "top", colors: ["Oat"], imgs: ["tee-profile"], alt: "Oat T-shirt with the elevation profile of the Via Alpina",
      text: "Every climb and descent of our four-day Via Alpina trek, from Lauterbrunnen to Kandersteg.", facts: ["Heavyweight cotton", "One cut for men and women"] },
    { id: "fivepanel", kind: "hats", name: "Five-Panel Hat", price: 36, colors: ["Tan", "Black"], imgs: ["fivepanel-{color}"], alt: "{color} five-panel hat with a stitched Contour logo",
      text: "A five-panel hat with a flat brim and our logo stitched on the front.", facts: ["Stitched logo", "Adjustable strap, one size"] },
    { id: "trucker", kind: "hats", name: "Trucker Hat", price: 36, colors: ["White and black"], imgs: ["trucker"], alt: "White and black trucker hat with a stitched Contour logo",
      text: "A trucker hat with a mesh back and our logo stitched on the front.", facts: ["Stitched logo", "Snap closure, one size"] },
    { id: "beanie", kind: "hats", name: "Beanie", price: 32, colors: ["Black", "Rust"], imgs: ["beanie-{color}"], alt: "{color} beanie with a Contour logo patch",
      text: "A knitted beanie with a folded cuff and our logo on the front.", facts: ["Logo on the cuff", "One size"] },
    { id: "giftcard", kind: "gift", name: "Gift Card", price: 50, from: true, amounts: [50, 100, 250, 500], colors: [], imgs: ["giftcard"], alt: "Contour Expeditions gift card with a map of the Via Alpina",
      text: "You pick the amount and we email the card. It can be used for a trip or for anything in this shop.", facts: ["Sent by email", "No fees"] }
  ],
  kinds: [["all", "Everything"], ["tops", "Hoodies & Pullovers"], ["tees", "T-Shirts"], ["hats", "Hats & Beanies"], ["gear", "Bottles & Stickers"], ["gift", "Gift Cards"]],
  sizes: { top: ["XS", "S", "M", "L", "XL", "2XL", "3XL"] }
};
