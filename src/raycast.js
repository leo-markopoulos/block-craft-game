import { BLOCK } from "./blocks.js";

// DDA voxel raycast — walks integer cells along a ray, returns the first solid hit.
// Returns { hit: [x,y,z], normal: [nx,ny,nz], place: [x,y,z] } or null.
export function raycastVoxel(world, originX, originY, originZ, dirX, dirY, dirZ, maxDist = 6) {
  let x = Math.floor(originX);
  let y = Math.floor(originY);
  let z = Math.floor(originZ);

  const stepX = dirX > 0 ? 1 : (dirX < 0 ? -1 : 0);
  const stepY = dirY > 0 ? 1 : (dirY < 0 ? -1 : 0);
  const stepZ = dirZ > 0 ? 1 : (dirZ < 0 ? -1 : 0);

  const tDeltaX = stepX !== 0 ? Math.abs(1 / dirX) : Infinity;
  const tDeltaY = stepY !== 0 ? Math.abs(1 / dirY) : Infinity;
  const tDeltaZ = stepZ !== 0 ? Math.abs(1 / dirZ) : Infinity;

  let tMaxX = stepX > 0 ? (x + 1 - originX) / dirX
            : stepX < 0 ? (x - originX) / dirX : Infinity;
  let tMaxY = stepY > 0 ? (y + 1 - originY) / dirY
            : stepY < 0 ? (y - originY) / dirY : Infinity;
  let tMaxZ = stepZ > 0 ? (z + 1 - originZ) / dirZ
            : stepZ < 0 ? (z - originZ) / dirZ : Infinity;

  let face = [0, 0, 0];
  let t = 0;

  while (t <= maxDist) {
    const id = world.getBlock(x, y, z);
    if (id !== BLOCK.AIR && id !== BLOCK.WATER) {
      return {
        hit: [x, y, z],
        normal: face,
        place: [x + face[0], y + face[1], z + face[2]],
      };
    }
    if (tMaxX < tMaxY) {
      if (tMaxX < tMaxZ) {
        x += stepX; t = tMaxX; tMaxX += tDeltaX; face = [-stepX, 0, 0];
      } else {
        z += stepZ; t = tMaxZ; tMaxZ += tDeltaZ; face = [0, 0, -stepZ];
      }
    } else {
      if (tMaxY < tMaxZ) {
        y += stepY; t = tMaxY; tMaxY += tDeltaY; face = [0, -stepY, 0];
      } else {
        z += stepZ; t = tMaxZ; tMaxZ += tDeltaZ; face = [0, 0, -stepZ];
      }
    }
  }
  return null;
}
