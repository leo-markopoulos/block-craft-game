import * as THREE from "three";
import { World, CHUNK_SIZE, WORLD_RADIUS, CHUNK_HEIGHT } from "./world.js";
import { buildChunkMesh } from "./mesher.js";
import { Player } from "./player.js";
import { raycastVoxel } from "./raycast.js";
import { BLOCK, HOTBAR, blockName } from "./blocks.js";

// -------- Renderer / Scene --------
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x87ceeb);
scene.fog = new THREE.Fog(0x87ceeb, CHUNK_SIZE * 2, CHUNK_SIZE * (WORLD_RADIUS + 1) * 2);

const camera = new THREE.PerspectiveCamera(72, innerWidth / innerHeight, 0.1, 500);
camera.rotation.order = "YXZ";

const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: "high-performance" });
renderer.setPixelRatio(Math.min(devicePixelRatio, 1.5));
renderer.setSize(innerWidth, innerHeight);
document.body.appendChild(renderer.domElement);

window.addEventListener("resize", () => {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});

// -------- Lights --------
scene.add(new THREE.AmbientLight(0xffffff, 0.55));
const sun = new THREE.DirectionalLight(0xffffff, 0.85);
sun.position.set(0.6, 1, 0.4).multiplyScalar(50);
scene.add(sun);

// -------- World --------
const world = new World(Math.floor(Math.random() * 1e9));

// Pre-generate chunks around origin
for (let cx = -WORLD_RADIUS; cx <= WORLD_RADIUS; cx++) {
  for (let cz = -WORLD_RADIUS; cz <= WORLD_RADIUS; cz++) {
    world.ensureChunk(cx, cz);
  }
}

// Build initial meshes
const chunkGroup = new THREE.Group();
scene.add(chunkGroup);

const opaqueMat = new THREE.MeshLambertMaterial({ vertexColors: true });
const transparentMat = new THREE.MeshLambertMaterial({
  vertexColors: true,
  transparent: true,
  opacity: 0.78,
  depthWrite: false,
  side: THREE.DoubleSide,
});

function rebuildChunkMesh(chunk) {
  // Dispose previous meshes
  if (chunk.mesh) {
    chunkGroup.remove(chunk.mesh);
    chunk.mesh.geometry.dispose();
    chunk.mesh = null;
  }
  if (chunk.transparentMesh) {
    chunkGroup.remove(chunk.transparentMesh);
    chunk.transparentMesh.geometry.dispose();
    chunk.transparentMesh = null;
  }
  const { opaque, transparent } = buildChunkMesh(chunk, world);
  if (opaque) {
    const m = new THREE.Mesh(opaque, opaqueMat);
    m.frustumCulled = true;
    chunkGroup.add(m);
    chunk.mesh = m;
  }
  if (transparent) {
    const m = new THREE.Mesh(transparent, transparentMat);
    m.frustumCulled = true;
    chunkGroup.add(m);
    chunk.transparentMesh = m;
  }
  chunk.dirty = false;
}

for (const chunk of world.chunks.values()) rebuildChunkMesh(chunk);

// -------- Player --------
// Spawn player on top of terrain at (8, ?, 8)
const player = new Player(world, camera);
{
  const sx = 8, sz = 8;
  for (let y = CHUNK_HEIGHT - 1; y >= 0; y--) {
    if (world.isSolidAt(sx, y, sz)) {
      player.position.set(sx + 0.5, y + 2.5, sz + 0.5);
      break;
    }
  }
}

// -------- Selection box (highlights the targeted block) --------
const selectionGeo = new THREE.BoxGeometry(1.002, 1.002, 1.002);
const selectionEdges = new THREE.EdgesGeometry(selectionGeo);
const selectionLine = new THREE.LineSegments(
  selectionEdges,
  new THREE.LineBasicMaterial({ color: 0x000000, transparent: true, opacity: 0.6 }),
);
selectionLine.visible = false;
scene.add(selectionLine);

// -------- Input --------
const keys = new Set();
let hotbarIdx = 0;

function updateHotbarUI() {
  document.querySelectorAll("#hotbar .slot").forEach((el, i) => {
    el.classList.toggle("active", i === hotbarIdx);
  });
}
updateHotbarUI();

const startScreen = document.getElementById("start-screen");
const playBtn = document.getElementById("play-btn");
const fpsEl = document.getElementById("fps");
const posEl = document.getElementById("pos");

playBtn.addEventListener("click", () => {
  renderer.domElement.requestPointerLock();
});

document.addEventListener("pointerlockchange", () => {
  const locked = document.pointerLockElement === renderer.domElement;
  startScreen.classList.toggle("hidden", locked);
});

document.addEventListener("mousemove", (e) => {
  if (document.pointerLockElement !== renderer.domElement) return;
  const sens = 0.0024;
  player.setYawPitch(player.yaw - e.movementX * sens, player.pitch - e.movementY * sens);
});

window.addEventListener("keydown", (e) => {
  keys.add(e.code);
  // Hotbar
  if (e.code.startsWith("Digit")) {
    const n = parseInt(e.code.slice(5), 10);
    if (n >= 1 && n <= 9) { hotbarIdx = n - 1; updateHotbarUI(); }
  }
  if (e.code === "KeyF") player.toggleFly();
  updatePlayerInput();
});
window.addEventListener("keyup", (e) => {
  keys.delete(e.code);
  updatePlayerInput();
});

window.addEventListener("wheel", (e) => {
  if (document.pointerLockElement !== renderer.domElement) return;
  hotbarIdx = (hotbarIdx + (e.deltaY > 0 ? 1 : -1) + HOTBAR.length) % HOTBAR.length;
  updateHotbarUI();
});

function updatePlayerInput() {
  player.input.fwd    = keys.has("KeyW");
  player.input.back   = keys.has("KeyS");
  player.input.left   = keys.has("KeyA");
  player.input.right  = keys.has("KeyD");
  player.input.jump   = keys.has("Space");
  player.input.sprint = keys.has("ShiftLeft") || keys.has("ShiftRight");
  player.input.descend = keys.has("ControlLeft") || keys.has("ControlRight");
}

// Block interaction
renderer.domElement.addEventListener("mousedown", (e) => {
  if (document.pointerLockElement !== renderer.domElement) return;
  const dir = new THREE.Vector3(0, 0, -1).applyEuler(camera.rotation);
  const hit = raycastVoxel(
    world,
    player.position.x, player.position.y, player.position.z,
    dir.x, dir.y, dir.z,
    7,
  );
  if (!hit) return;

  if (e.button === 0) {
    // Break
    const [x, y, z] = hit.hit;
    const dirty = world.setBlock(x, y, z, BLOCK.AIR);
    if (dirty) for (const c of dirty) rebuildChunkMesh(c);
  } else if (e.button === 2) {
    // Place
    const [px, py, pz] = hit.place;
    // Don't place inside the player
    const aabb = playerAABB();
    if (boxIntersectsBlock(aabb, px, py, pz)) return;
    const id = HOTBAR[hotbarIdx];
    const dirty = world.setBlock(px, py, pz, id);
    if (dirty) for (const c of dirty) rebuildChunkMesh(c);
  }
});

renderer.domElement.addEventListener("contextmenu", (e) => e.preventDefault());

function playerAABB() {
  return {
    minX: player.position.x - 0.3, maxX: player.position.x + 0.3,
    minY: player.position.y - 1.55, maxY: player.position.y + 0.2,
    minZ: player.position.z - 0.3, maxZ: player.position.z + 0.3,
  };
}

function boxIntersectsBlock(b, x, y, z) {
  return b.maxX > x && b.minX < x + 1 &&
         b.maxY > y && b.minY < y + 1 &&
         b.maxZ > z && b.minZ < z + 1;
}

// -------- Streaming: keep chunks around the player --------
function streamChunks() {
  const px = Math.floor(player.position.x / CHUNK_SIZE);
  const pz = Math.floor(player.position.z / CHUNK_SIZE);

  let built = 0;
  const BUDGET = 1; // build at most N new chunks per frame
  for (let dx = -WORLD_RADIUS; dx <= WORLD_RADIUS && built < BUDGET; dx++) {
    for (let dz = -WORLD_RADIUS; dz <= WORLD_RADIUS && built < BUDGET; dz++) {
      const cx = px + dx, cz = pz + dz;
      if (!world.getChunk(cx, cz)) {
        const c = world.ensureChunk(cx, cz);
        // Mark neighbors dirty so their boundary faces update
        const neighbors = [
          world.getChunk(cx - 1, cz), world.getChunk(cx + 1, cz),
          world.getChunk(cx, cz - 1), world.getChunk(cx, cz + 1),
        ];
        rebuildChunkMesh(c);
        for (const n of neighbors) if (n) rebuildChunkMesh(n);
        built++;
      }
    }
  }

  // Rebuild any chunks newly marked dirty (from edits)
  for (const c of world.chunks.values()) {
    if (c.dirty) rebuildChunkMesh(c);
  }
}

// -------- Main loop --------
let last = performance.now();
let frames = 0, fpsAccum = 0;

function tick(now) {
  const dt = Math.min(0.05, (now - last) / 1000);
  last = now;

  player.update(dt);

  // Update selection highlight
  const dir = new THREE.Vector3(0, 0, -1).applyEuler(camera.rotation);
  const hit = raycastVoxel(
    world,
    player.position.x, player.position.y, player.position.z,
    dir.x, dir.y, dir.z,
    7,
  );
  if (hit) {
    selectionLine.visible = true;
    selectionLine.position.set(hit.hit[0] + 0.5, hit.hit[1] + 0.5, hit.hit[2] + 0.5);
  } else {
    selectionLine.visible = false;
  }

  streamChunks();
  renderer.render(scene, camera);

  // Stats
  frames++;
  fpsAccum += dt;
  if (fpsAccum >= 0.5) {
    fpsEl.textContent = Math.round(frames / fpsAccum);
    posEl.textContent = `${player.position.x.toFixed(1)}, ${player.position.y.toFixed(1)}, ${player.position.z.toFixed(1)}`;
    frames = 0; fpsAccum = 0;
  }

  requestAnimationFrame(tick);
}

requestAnimationFrame(tick);
