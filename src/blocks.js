// Block registry. ID 0 is reserved for "air".
// Mirrors the block list from assets/atlas/atlas_layout.json in the original Python game.

export const BLOCK = {
  AIR: 0,
  GRASS: 1,
  DIRT: 2,
  STONE: 3,
  SAND: 4,
  WATER: 5,
  WOOD: 6,
  LEAVES: 7,
  GLASS: 8,
  TORCH: 9,
};

// Per-face colors: [+X, -X, +Y, -Y, +Z, -Z] (right, left, top, bottom, front, back)
// Top/sides/bottom can differ to mimic grass blocks etc.
const top    = (rgb) => rgb;
const side   = (rgb) => rgb;
const bottom = (rgb) => rgb;

export const BLOCK_DEFS = {
  [BLOCK.GRASS]: {
    name: "grass",
    solid: true,
    transparent: false,
    faces: [
      side(0x6a4a2a),      // brown sides... no wait, grass shows top green, sides dirt-with-grass
      side(0x6a4a2a),
      top(0x57b047),
      bottom(0x7a5a3a),
      side(0x6a4a2a),
      side(0x6a4a2a),
    ],
    // Mix sides: dirt with a grass strip
    sideTopBand: 0x57b047,
  },
  [BLOCK.DIRT]:   { name: "dirt",   solid: true,  transparent: false, color: 0x7a5a3a },
  [BLOCK.STONE]:  { name: "stone",  solid: true,  transparent: false, color: 0x8a8a8a },
  [BLOCK.SAND]:   { name: "sand",   solid: true,  transparent: false, color: 0xe6d28a },
  [BLOCK.WATER]:  { name: "water",  solid: false, transparent: true,  color: 0x3a7ad9, opacity: 0.65 },
  [BLOCK.WOOD]:   { name: "wood",   solid: true,  transparent: false, color: 0x6b4a2a, topColor: 0x9a7a4a },
  [BLOCK.LEAVES]: { name: "leaves", solid: true,  transparent: true,  color: 0x3f8c3f, opacity: 0.92 },
  [BLOCK.GLASS]:  { name: "glass",  solid: true,  transparent: true,  color: 0xbedcff, opacity: 0.35 },
  [BLOCK.TORCH]:  { name: "torch",  solid: false, transparent: true,  color: 0xffb84a, emissive: 0xffb84a },
};

export function isSolid(id) {
  if (id === BLOCK.AIR) return false;
  const def = BLOCK_DEFS[id];
  return def ? def.solid : false;
}

export function isTransparent(id) {
  if (id === BLOCK.AIR) return true;
  const def = BLOCK_DEFS[id];
  return def ? !!def.transparent : false;
}

export function blockName(id) {
  return BLOCK_DEFS[id]?.name ?? "air";
}

// Hotbar slot → block id
export const HOTBAR = [
  BLOCK.GRASS,
  BLOCK.DIRT,
  BLOCK.STONE,
  BLOCK.SAND,
  BLOCK.WOOD,
  BLOCK.LEAVES,
  BLOCK.GLASS,
  BLOCK.WATER,
  BLOCK.TORCH,
];
