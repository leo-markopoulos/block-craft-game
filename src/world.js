import { BLOCK, isTransparent, isSolid } from "./blocks.js";
import { fbm2D, hash01 } from "./noise.js";

export const CHUNK_SIZE = 16;
export const CHUNK_HEIGHT = 64;
export const WORLD_RADIUS = 4; // chunks from origin to load (radius in each axis)
export const SEA_LEVEL = 22;

// Generate terrain height for a given world (x,z).
function terrainHeight(seed, x, z) {
  const base = fbm2D(seed, x * 0.012, z * 0.012, { octaves: 4, persistence: 0.55 });
  const hills = fbm2D(seed + 1000, x * 0.04, z * 0.04, { octaves: 3, persistence: 0.5 });
  const h = 24 + base * 12 + hills * 4;
  return Math.max(2, Math.min(CHUNK_HEIGHT - 5, Math.floor(h)));
}

function biomeFor(seed, x, z) {
  // simple moisture-like field
  const m = fbm2D(seed + 7777, x * 0.006, z * 0.006, { octaves: 2 });
  if (m < -0.3) return "desert";
  return "plains";
}

export class Chunk {
  constructor(cx, cz) {
    this.cx = cx;
    this.cz = cz;
    this.blocks = new Uint8Array(CHUNK_SIZE * CHUNK_HEIGHT * CHUNK_SIZE);
    this.dirty = true;
    this.mesh = null;
    this.transparentMesh = null;
  }

  idx(x, y, z) {
    return (y * CHUNK_SIZE + z) * CHUNK_SIZE + x;
  }

  get(x, y, z) {
    if (x < 0 || x >= CHUNK_SIZE || z < 0 || z >= CHUNK_SIZE || y < 0 || y >= CHUNK_HEIGHT) return BLOCK.AIR;
    return this.blocks[this.idx(x, y, z)];
  }

  set(x, y, z, id) {
    if (x < 0 || x >= CHUNK_SIZE || z < 0 || z >= CHUNK_SIZE || y < 0 || y >= CHUNK_HEIGHT) return;
    this.blocks[this.idx(x, y, z)] = id;
    this.dirty = true;
  }
}

export class World {
  constructor(seed = 1337) {
    this.seed = seed;
    this.chunks = new Map(); // key "cx,cz" -> Chunk
  }

  key(cx, cz) { return `${cx},${cz}`; }

  getChunk(cx, cz) { return this.chunks.get(this.key(cx, cz)); }

  ensureChunk(cx, cz) {
    let chunk = this.getChunk(cx, cz);
    if (chunk) return chunk;
    chunk = new Chunk(cx, cz);
    this.generateChunk(chunk);
    this.chunks.set(this.key(cx, cz), chunk);
    return chunk;
  }

  generateChunk(chunk) {
    const { cx, cz, blocks } = chunk;
    for (let lx = 0; lx < CHUNK_SIZE; lx++) {
      for (let lz = 0; lz < CHUNK_SIZE; lz++) {
        const wx = cx * CHUNK_SIZE + lx;
        const wz = cz * CHUNK_SIZE + lz;
        const h = terrainHeight(this.seed, wx, wz);
        const biome = biomeFor(this.seed, wx, wz);

        for (let y = 0; y <= h; y++) {
          let id;
          if (y === 0) id = BLOCK.STONE;
          else if (y < h - 3) id = BLOCK.STONE;
          else if (y < h) id = (biome === "desert") ? BLOCK.SAND : BLOCK.DIRT;
          else id = (biome === "desert") ? BLOCK.SAND
                  : (h <= SEA_LEVEL ? BLOCK.SAND : BLOCK.GRASS);
          blocks[chunk.idx(lx, y, lz)] = id;
        }
        // Water fill
        for (let y = h + 1; y <= SEA_LEVEL; y++) {
          blocks[chunk.idx(lx, y, lz)] = BLOCK.WATER;
        }

        // Trees on grass
        if (biome === "plains" && h > SEA_LEVEL) {
          const top = blocks[chunk.idx(lx, h, lz)];
          if (top === BLOCK.GRASS) {
            const r = hash01(this.seed + 31, wx, wz);
            if (r < 0.012 && lx > 1 && lx < CHUNK_SIZE - 2 && lz > 1 && lz < CHUNK_SIZE - 2) {
              this.placeTree(chunk, lx, h + 1, lz);
            }
          }
        }
      }
    }
    chunk.dirty = true;
  }

  placeTree(chunk, lx, ly, lz) {
    const trunkH = 4 + Math.floor(Math.random() * 2);
    for (let i = 0; i < trunkH; i++) {
      if (ly + i < CHUNK_HEIGHT) {
        chunk.blocks[chunk.idx(lx, ly + i, lz)] = BLOCK.WOOD;
      }
    }
    const topY = ly + trunkH;
    for (let dy = -1; dy <= 2; dy++) {
      const r = (dy === 2) ? 1 : 2;
      for (let dx = -r; dx <= r; dx++) {
        for (let dz = -r; dz <= r; dz++) {
          if (dx === 0 && dz === 0 && dy < 2) continue;
          if (Math.abs(dx) === r && Math.abs(dz) === r && dy !== 0) continue;
          const x = lx + dx, y = topY + dy, z = lz + dz;
          if (x < 0 || x >= CHUNK_SIZE || z < 0 || z >= CHUNK_SIZE || y >= CHUNK_HEIGHT) continue;
          if (chunk.blocks[chunk.idx(x, y, z)] === BLOCK.AIR) {
            chunk.blocks[chunk.idx(x, y, z)] = BLOCK.LEAVES;
          }
        }
      }
    }
  }

  // World-coordinate block access
  getBlock(wx, wy, wz) {
    if (wy < 0 || wy >= CHUNK_HEIGHT) return BLOCK.AIR;
    const cx = Math.floor(wx / CHUNK_SIZE);
    const cz = Math.floor(wz / CHUNK_SIZE);
    const chunk = this.getChunk(cx, cz);
    if (!chunk) return BLOCK.AIR;
    const lx = wx - cx * CHUNK_SIZE;
    const lz = wz - cz * CHUNK_SIZE;
    return chunk.blocks[chunk.idx(lx, wy, lz)];
  }

  setBlock(wx, wy, wz, id) {
    if (wy < 0 || wy >= CHUNK_HEIGHT) return null;
    const cx = Math.floor(wx / CHUNK_SIZE);
    const cz = Math.floor(wz / CHUNK_SIZE);
    const chunk = this.ensureChunk(cx, cz);
    const lx = wx - cx * CHUNK_SIZE;
    const lz = wz - cz * CHUNK_SIZE;
    chunk.blocks[chunk.idx(lx, wy, lz)] = id;
    chunk.dirty = true;

    const dirty = [chunk];
    // Mark neighbors dirty if we touched a chunk boundary
    if (lx === 0) dirty.push(this.getChunk(cx - 1, cz));
    if (lx === CHUNK_SIZE - 1) dirty.push(this.getChunk(cx + 1, cz));
    if (lz === 0) dirty.push(this.getChunk(cx, cz - 1));
    if (lz === CHUNK_SIZE - 1) dirty.push(this.getChunk(cx, cz + 1));
    for (const c of dirty) if (c) c.dirty = true;
    return dirty;
  }

  isSolidAt(wx, wy, wz) {
    return isSolid(this.getBlock(wx, wy, wz));
  }
}

export { isSolid, isTransparent };
