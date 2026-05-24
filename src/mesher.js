import * as THREE from "three";
import { BLOCK, BLOCK_DEFS, isTransparent } from "./blocks.js";
import { CHUNK_SIZE, CHUNK_HEIGHT } from "./world.js";

// Build a mesh for a chunk. Two passes: opaque and transparent.
// Hidden faces (between two opaque blocks) are skipped.
// Each face is stored with vertex colors derived from the block's color.

const FACE_NORMALS = [
  [ 1, 0, 0], // +X
  [-1, 0, 0], // -X
  [ 0, 1, 0], // +Y (top)
  [ 0,-1, 0], // -Y (bottom)
  [ 0, 0, 1], // +Z
  [ 0, 0,-1], // -Z
];

// Face vertices (in local cube space, cube from (0,0,0) to (1,1,1)), wound CCW from outside.
const FACE_VERTS = [
  // +X
  [[1,0,0],[1,1,0],[1,1,1],[1,0,1]],
  // -X
  [[0,0,1],[0,1,1],[0,1,0],[0,0,0]],
  // +Y (top)
  [[0,1,1],[1,1,1],[1,1,0],[0,1,0]],
  // -Y (bottom)
  [[0,0,0],[1,0,0],[1,0,1],[0,0,1]],
  // +Z
  [[1,0,1],[1,1,1],[0,1,1],[0,0,1]],
  // -Z
  [[0,0,0],[0,1,0],[1,1,0],[1,0,0]],
];

// Slight per-face shading to give a sense of lighting (similar to a fixed "AO" tint).
const FACE_SHADE = [0.85, 0.85, 1.0, 0.6, 0.92, 0.78];

function colorForBlockFace(blockId, faceIdx) {
  const def = BLOCK_DEFS[blockId];
  if (!def) return 0xffffff;
  if (blockId === BLOCK.GRASS) {
    if (faceIdx === 2) return 0x57b047;  // top: green
    if (faceIdx === 3) return 0x7a5a3a;  // bottom: dirt
    return 0x6a4a2a;                     // sides: dirt-with-grass tint
  }
  if (blockId === BLOCK.WOOD) {
    if (faceIdx === 2 || faceIdx === 3) return def.topColor ?? def.color;
    return def.color;
  }
  return def.color;
}

// Return block at (lx, ly, lz) — possibly outside the chunk by 1, in which case we ask the world.
function sampleBlock(chunk, world, lx, ly, lz) {
  if (lx >= 0 && lx < CHUNK_SIZE && lz >= 0 && lz < CHUNK_SIZE && ly >= 0 && ly < CHUNK_HEIGHT) {
    return chunk.blocks[chunk.idx(lx, ly, lz)];
  }
  // Cross-chunk fallback via world
  const wx = chunk.cx * CHUNK_SIZE + lx;
  const wz = chunk.cz * CHUNK_SIZE + lz;
  return world.getBlock(wx, ly, wz);
}

// Should we render the face of `me` against neighbor `nb`?
function shouldRenderFace(me, nb) {
  if (nb === BLOCK.AIR) return true;
  const meT = isTransparent(me);
  const nbT = isTransparent(nb);
  // Opaque face against transparent neighbor: yes.
  if (!meT && nbT) return true;
  // Transparent face against air: yes.
  if (meT && nb === BLOCK.AIR) return true;
  // Transparent face against different transparent: yes (e.g. glass next to water).
  if (meT && nbT && me !== nb) return true;
  return false;
}

export function buildChunkMesh(chunk, world) {
  // Two builders: opaque and transparent.
  const builders = {
    opaque:      { positions: [], normals: [], colors: [], indices: [], vcount: 0 },
    transparent: { positions: [], normals: [], colors: [], indices: [], vcount: 0 },
  };

  const baseX = chunk.cx * CHUNK_SIZE;
  const baseZ = chunk.cz * CHUNK_SIZE;

  for (let y = 0; y < CHUNK_HEIGHT; y++) {
    for (let z = 0; z < CHUNK_SIZE; z++) {
      for (let x = 0; x < CHUNK_SIZE; x++) {
        const id = chunk.blocks[chunk.idx(x, y, z)];
        if (id === BLOCK.AIR) continue;

        const def = BLOCK_DEFS[id];
        const isT = !!def?.transparent;
        const builder = isT ? builders.transparent : builders.opaque;

        for (let f = 0; f < 6; f++) {
          const [nx, ny, nz] = FACE_NORMALS[f];
          const nb = sampleBlock(chunk, world, x + nx, y + ny, z + nz);
          if (!shouldRenderFace(id, nb)) continue;

          // Water only renders its top face (cheap "water surface" look)
          if (id === BLOCK.WATER && f !== 2) continue;

          const verts = FACE_VERTS[f];
          const shade = FACE_SHADE[f];
          const colorInt = colorForBlockFace(id, f);
          const cr = ((colorInt >> 16) & 0xff) / 255 * shade;
          const cg = ((colorInt >> 8)  & 0xff) / 255 * shade;
          const cb = ((colorInt)       & 0xff) / 255 * shade;

          // Water sits slightly lower
          const yOff = (id === BLOCK.WATER && f === 2) ? -0.12 : 0;

          const start = builder.vcount;
          for (let v = 0; v < 4; v++) {
            const [vx, vy, vz] = verts[v];
            builder.positions.push(
              baseX + x + vx,
              y + vy + yOff,
              baseZ + z + vz
            );
            builder.normals.push(nx, ny, nz);
            builder.colors.push(cr, cg, cb);
          }
          builder.indices.push(start, start + 1, start + 2, start, start + 2, start + 3);
          builder.vcount += 4;
        }
      }
    }
  }

  return {
    opaque:      finalizeGeometry(builders.opaque),
    transparent: finalizeGeometry(builders.transparent),
  };
}

function finalizeGeometry(b) {
  if (b.indices.length === 0) return null;
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(b.positions, 3));
  g.setAttribute("normal",   new THREE.Float32BufferAttribute(b.normals, 3));
  g.setAttribute("color",    new THREE.Float32BufferAttribute(b.colors, 3));
  g.setIndex(b.indices);
  g.computeBoundingSphere();
  return g;
}
