"""
Self-contained voxel sandbox game.

This module bypasses the partially-implemented engine submodules and provides
a working pyglet + moderngl voxel game. It exposes `GameApp`, the class
imported by main.py.
"""
from __future__ import annotations

import math

import numpy as np
import moderngl
import pyglet
from pyglet.window import key, mouse

try:
    from noise import pnoise2
except Exception:  # pragma: no cover - fallback if noise lib unavailable
    def pnoise2(x, y, octaves=1, **_):
        return math.sin(x * 1.3) * math.cos(y * 1.7) * 0.5


# ---------- Configuration ----------
CHUNK_SIZE = 16
WORLD_HEIGHT = 64
SEA_LEVEL = 16
RENDER_RADIUS = 4  # in chunks

GRAVITY = -28.0
JUMP_SPEED = 9.0
MOVE_SPEED = 6.0
SPRINT_SPEED = 10.0
MOUSE_SENSITIVITY = 0.0025
PLAYER_HEIGHT = 1.7
PLAYER_RADIUS = 0.3
REACH = 6.0

# Block ids
AIR = 0
GRASS = 1
DIRT = 2
STONE = 3
SAND = 4
WOOD = 5
LEAVES = 6
WATER = 7

# Color per block (r,g,b)
BLOCK_COLORS = {
    GRASS:  (0.30, 0.70, 0.25),
    DIRT:   (0.45, 0.30, 0.18),
    STONE:  (0.55, 0.55, 0.58),
    SAND:   (0.90, 0.85, 0.55),
    WOOD:   (0.45, 0.28, 0.15),
    LEAVES: (0.18, 0.55, 0.20),
    WATER:  (0.20, 0.40, 0.85),
}

HOTBAR = [GRASS, DIRT, STONE, SAND, WOOD, LEAVES]


# ---------- Math helpers ----------
def perspective(fovy_deg, aspect, znear, zfar):
    f = 1.0 / math.tan(math.radians(fovy_deg) / 2.0)
    m = np.zeros((4, 4), dtype="f4")
    m[0, 0] = f / aspect
    m[1, 1] = f
    m[2, 2] = (zfar + znear) / (znear - zfar)
    m[2, 3] = (2 * zfar * znear) / (znear - zfar)
    m[3, 2] = -1.0
    return m


def look_at(eye, center, up):
    eye = np.array(eye, dtype="f4")
    center = np.array(center, dtype="f4")
    up = np.array(up, dtype="f4")
    f = center - eye
    f /= np.linalg.norm(f)
    s = np.cross(f, up)
    s /= (np.linalg.norm(s) or 1.0)
    u = np.cross(s, f)
    m = np.identity(4, dtype="f4")
    m[0, 0:3] = s
    m[1, 0:3] = u
    m[2, 0:3] = -f
    m[0, 3] = -np.dot(s, eye)
    m[1, 3] = -np.dot(u, eye)
    m[2, 3] = np.dot(f, eye)
    return m


# ---------- World ----------
class Chunk:
    __slots__ = ("cx", "cz", "blocks", "dirty", "vbo", "vao", "vertex_count")

    def __init__(self, cx, cz):
        self.cx = cx
        self.cz = cz
        self.blocks = np.zeros((CHUNK_SIZE, WORLD_HEIGHT, CHUNK_SIZE), dtype=np.uint8)
        self.dirty = True
        self.vbo = None
        self.vao = None
        self.vertex_count = 0


class World:
    def __init__(self, seed=1337):
        self.seed = seed
        self.chunks: dict[tuple[int, int], Chunk] = {}

    def get_block(self, x, y, z):
        if y < 0 or y >= WORLD_HEIGHT:
            return AIR
        cx, lx = divmod(x, CHUNK_SIZE)
        cz, lz = divmod(z, CHUNK_SIZE)
        chunk = self.chunks.get((cx, cz))
        if chunk is None:
            return AIR
        return int(chunk.blocks[lx, y, lz])

    def set_block(self, x, y, z, block):
        if y < 0 or y >= WORLD_HEIGHT:
            return
        cx, lx = divmod(x, CHUNK_SIZE)
        cz, lz = divmod(z, CHUNK_SIZE)
        chunk = self.chunks.get((cx, cz))
        if chunk is None:
            return
        chunk.blocks[lx, y, lz] = block
        chunk.dirty = True
        if lx == 0:
            n = self.chunks.get((cx - 1, cz))
            if n: n.dirty = True
        if lx == CHUNK_SIZE - 1:
            n = self.chunks.get((cx + 1, cz))
            if n: n.dirty = True
        if lz == 0:
            n = self.chunks.get((cx, cz - 1))
            if n: n.dirty = True
        if lz == CHUNK_SIZE - 1:
            n = self.chunks.get((cx, cz + 1))
            if n: n.dirty = True

    def ensure_chunk(self, cx, cz):
        if (cx, cz) in self.chunks:
            return self.chunks[(cx, cz)]
        chunk = Chunk(cx, cz)
        self._generate_chunk(chunk)
        self.chunks[(cx, cz)] = chunk
        return chunk

    def _generate_chunk(self, chunk: Chunk):
        base_x = chunk.cx * CHUNK_SIZE
        base_z = chunk.cz * CHUNK_SIZE
        heights = np.zeros((CHUNK_SIZE, CHUNK_SIZE), dtype=np.int32)
        for lx in range(CHUNK_SIZE):
            for lz in range(CHUNK_SIZE):
                wx = base_x + lx
                wz = base_z + lz
                n = pnoise2(
                    (wx + self.seed) * 0.015,
                    (wz + self.seed) * 0.015,
                    octaves=4,
                    persistence=0.5,
                )
                # Map noise (-1..1) to terrain heights around sea level
                height = int(SEA_LEVEL + 4 + n * 14)
                height = max(2, min(WORLD_HEIGHT - 8, height))
                heights[lx, lz] = height
                for y in range(height):
                    if y == height - 1:
                        if height <= SEA_LEVEL + 1:
                            chunk.blocks[lx, y, lz] = SAND
                        else:
                            chunk.blocks[lx, y, lz] = GRASS
                    elif y > height - 4:
                        chunk.blocks[lx, y, lz] = DIRT
                    else:
                        chunk.blocks[lx, y, lz] = STONE
                # Fill water up to sea level
                if height - 1 < SEA_LEVEL:
                    for y in range(height, SEA_LEVEL + 1):
                        chunk.blocks[lx, y, lz] = WATER

        # Trees: deterministic per (wx, wz) using seed-based hash
        for lx in range(2, CHUNK_SIZE - 2):
            for lz in range(2, CHUNK_SIZE - 2):
                wx = base_x + lx
                wz = base_z + lz
                if chunk.blocks[lx, heights[lx, lz] - 1, lz] != GRASS:
                    continue
                # Pseudo-random
                h = (wx * 73856093) ^ (wz * 19349663) ^ (self.seed * 83492791)
                h &= 0xFFFFFFFF
                if (h % 100) < 3:  # 3% of grass blocks get a tree
                    self._place_tree(chunk, lx, heights[lx, lz], lz, h)

    def _place_tree(self, chunk: Chunk, lx: int, ground_y: int, lz: int, rng: int):
        trunk_height = 4 + (rng % 3)
        top_y = ground_y + trunk_height
        if top_y + 2 >= WORLD_HEIGHT:
            return
        # Trunk
        for y in range(ground_y, top_y):
            chunk.blocks[lx, y, lz] = WOOD
        # Leaves: 3x3x3 around top, plus a cap
        for dy in range(-1, 2):
            for dx in range(-2, 3):
                for dz in range(-2, 3):
                    if abs(dx) == 2 and abs(dz) == 2:
                        continue
                    x = lx + dx
                    z = lz + dz
                    y = top_y + dy
                    if 0 <= x < CHUNK_SIZE and 0 <= z < CHUNK_SIZE and 0 <= y < WORLD_HEIGHT:
                        if chunk.blocks[x, y, z] == AIR:
                            chunk.blocks[x, y, z] = LEAVES
        # Top cap
        for dx in range(-1, 2):
            for dz in range(-1, 2):
                x = lx + dx
                z = lz + dz
                y = top_y + 2
                if 0 <= x < CHUNK_SIZE and 0 <= z < CHUNK_SIZE and 0 <= y < WORLD_HEIGHT:
                    if chunk.blocks[x, y, z] == AIR:
                        chunk.blocks[x, y, z] = LEAVES


# ---------- Meshing ----------
FACE_DIRS = [
    (0, 1, 0),    # +Y top
    (0, -1, 0),   # -Y bottom
    (1, 0, 0),    # +X
    (-1, 0, 0),   # -X
    (0, 0, 1),    # +Z
    (0, 0, -1),   # -Z
]

FACE_VERTS = [
    [(0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0)],  # +Y CCW from above
    [(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)],  # -Y CCW from below
    [(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)],  # +X
    [(0, 0, 1), (0, 1, 1), (0, 1, 0), (0, 0, 0)],  # -X
    [(1, 0, 1), (1, 1, 1), (0, 1, 1), (0, 0, 1)],  # +Z
    [(0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0)],  # -Z
]

FACE_SHADE = [1.0, 0.55, 0.78, 0.78, 0.86, 0.86]


def build_chunk_mesh(world: World, chunk: Chunk):
    verts = []
    base_x = chunk.cx * CHUNK_SIZE
    base_z = chunk.cz * CHUNK_SIZE
    blocks = chunk.blocks
    for lx in range(CHUNK_SIZE):
        for ly in range(WORLD_HEIGHT):
            for lz in range(CHUNK_SIZE):
                b = blocks[lx, ly, lz]
                if b == AIR:
                    continue
                color = BLOCK_COLORS.get(int(b), (1.0, 0.0, 1.0))
                wx = base_x + lx
                wz = base_z + lz
                for fi, (dx, dy, dz) in enumerate(FACE_DIRS):
                    nx, ny, nz = wx + dx, ly + dy, wz + dz
                    neighbor = world.get_block(nx, ny, nz)
                    # Cull only when fully occluded:
                    # - solid block neighbor occludes everything
                    # - water occludes water
                    if is_solid(int(neighbor)):
                        continue
                    if neighbor == WATER and b == WATER:
                        continue
                    shade = FACE_SHADE[fi]
                    cr, cg, cb = color[0] * shade, color[1] * shade, color[2] * shade
                    quad = FACE_VERTS[fi]
                    for idx in (0, 1, 2, 0, 2, 3):
                        vx, vy, vz = quad[idx]
                        verts.extend((wx + vx, ly + vy, wz + vz, cr, cg, cb))
    if not verts:
        return None
    return np.array(verts, dtype="f4")


# ---------- Shaders ----------
VERT_SHADER = """
#version 330
uniform mat4 u_mvp;
in vec3 in_pos;
in vec3 in_color;
out vec3 v_color;
void main() {
    v_color = in_color;
    gl_Position = u_mvp * vec4(in_pos, 1.0);
}
"""

FRAG_SHADER = """
#version 330
in vec3 v_color;
out vec4 f_color;
void main() {
    f_color = vec4(v_color, 1.0);
}
"""

HUD_VERT = """
#version 330
uniform vec2 u_screen;
in vec2 in_pos;
in vec3 in_color;
out vec3 v_color;
void main() {
    v_color = in_color;
    vec2 ndc = (in_pos / u_screen) * 2.0 - 1.0;
    gl_Position = vec4(ndc.x, -ndc.y, 0.0, 1.0);
}
"""

HUD_FRAG = """
#version 330
in vec3 v_color;
out vec4 f_color;
void main() {
    f_color = vec4(v_color, 1.0);
}
"""


# ---------- Player ----------
class Player:
    def __init__(self, position=(0.0, 30.0, 0.0)):
        self.pos = np.array(position, dtype="f4")
        self.vel = np.zeros(3, dtype="f4")
        self.yaw = 0.0
        self.pitch = 0.0
        self.on_ground = False
        self.selected_slot = 0

    def forward_vec(self):
        cy, sy = math.cos(self.yaw), math.sin(self.yaw)
        cp, sp = math.cos(self.pitch), math.sin(self.pitch)
        return np.array([cp * sy, sp, -cp * cy], dtype="f4")

    def right_vec(self):
        cy, sy = math.cos(self.yaw), math.sin(self.yaw)
        return np.array([cy, 0.0, sy], dtype="f4")

    def eye_pos(self):
        return self.pos + np.array([0.0, PLAYER_HEIGHT * 0.9, 0.0], dtype="f4")


# ---------- Physics / collision ----------
def aabb_blocks(pos):
    minx = math.floor(pos[0] - PLAYER_RADIUS)
    maxx = math.floor(pos[0] + PLAYER_RADIUS)
    miny = math.floor(pos[1])
    maxy = math.floor(pos[1] + PLAYER_HEIGHT)
    minz = math.floor(pos[2] - PLAYER_RADIUS)
    maxz = math.floor(pos[2] + PLAYER_RADIUS)
    return minx, maxx, miny, maxy, minz, maxz


def is_solid(block_id: int) -> bool:
    return block_id != AIR and block_id != WATER


def collides(world: World, pos):
    minx, maxx, miny, maxy, minz, maxz = aabb_blocks(pos)
    for x in range(minx, maxx + 1):
        for y in range(miny, maxy + 1):
            for z in range(minz, maxz + 1):
                if is_solid(world.get_block(x, y, z)):
                    return True
    return False


def move_player(world: World, player: Player, dt):
    player.vel[1] += GRAVITY * dt

    new_pos = player.pos.copy()
    for axis in (0, 1, 2):
        delta = float(player.vel[axis]) * dt
        if delta == 0:
            continue
        candidate = new_pos.copy()
        candidate[axis] += delta
        if collides(world, candidate):
            if axis == 1:
                if delta < 0:
                    player.on_ground = True
                player.vel[1] = 0.0
            else:
                player.vel[axis] = 0.0
        else:
            new_pos = candidate
            if axis == 1:
                player.on_ground = False
    player.pos = new_pos


# ---------- Raycasting (DDA) ----------
def raycast(world: World, origin, direction, max_dist=REACH):
    x = math.floor(origin[0])
    y = math.floor(origin[1])
    z = math.floor(origin[2])

    dx, dy, dz = float(direction[0]), float(direction[1]), float(direction[2])
    step_x = 1 if dx > 0 else -1
    step_y = 1 if dy > 0 else -1
    step_z = 1 if dz > 0 else -1

    def boundary(o, s, step):
        if step > 0 and s != 0:
            return (math.floor(o) + 1 - o) / s
        if step < 0 and s != 0:
            return (o - math.floor(o)) / -s
        return float("inf")

    t_max_x = boundary(float(origin[0]), dx, step_x)
    t_max_y = boundary(float(origin[1]), dy, step_y)
    t_max_z = boundary(float(origin[2]), dz, step_z)

    t_delta_x = abs(1 / dx) if dx != 0 else float("inf")
    t_delta_y = abs(1 / dy) if dy != 0 else float("inf")
    t_delta_z = abs(1 / dz) if dz != 0 else float("inf")

    last_face = None
    t = 0.0
    while t <= max_dist:
        if world.get_block(x, y, z) != AIR:
            return (x, y, z), last_face
        if t_max_x < t_max_y and t_max_x < t_max_z:
            x += step_x
            t = t_max_x
            t_max_x += t_delta_x
            last_face = (-step_x, 0, 0)
        elif t_max_y < t_max_z:
            y += step_y
            t = t_max_y
            t_max_y += t_delta_y
            last_face = (0, -step_y, 0)
        else:
            z += step_z
            t = t_max_z
            t_max_z += t_delta_z
            last_face = (0, 0, -step_z)
    return None, None


# ---------- Application ----------
class GameApp:
    def __init__(self, window: pyglet.window.Window):
        self.window = window
        self.ctx = moderngl.create_context()
        self.ctx.enable(moderngl.DEPTH_TEST | moderngl.CULL_FACE)
        self.ctx.front_face = "ccw"

        self.program = self.ctx.program(
            vertex_shader=VERT_SHADER, fragment_shader=FRAG_SHADER
        )
        self.hud_program = self.ctx.program(
            vertex_shader=HUD_VERT, fragment_shader=HUD_FRAG
        )

        self.world = World(seed=1337)
        # Spawn the player on top of the terrain at (8, ?, 8)
        spawn_x, spawn_z = 8, 8
        self.world.ensure_chunk(0, 0)
        spawn_y = WORLD_HEIGHT
        for y in range(WORLD_HEIGHT - 1, -1, -1):
            if is_solid(self.world.get_block(spawn_x, y, spawn_z)):
                spawn_y = y + 1
                break
        self.player = Player(position=(spawn_x + 0.5, float(spawn_y) + 0.1, spawn_z + 0.5))

        # Track key state manually — more reliable than KeyStateHandler on macOS
        self._keys_down: set[int] = set()

        window.set_exclusive_mouse(True)
        self._mouse_captured = True

        window.push_handlers(
            on_draw=self.on_draw,
            on_mouse_motion=self.on_mouse_motion,
            on_mouse_press=self.on_mouse_press,
            on_key_press=self.on_key_press,
            on_key_release=self.on_key_release,
            on_resize=self.on_resize,
            on_activate=self.on_activate,
            on_deactivate=self.on_deactivate,
        )

        self._ensure_chunks_around_player()

        self.hud_vbo = self.ctx.buffer(reserve=8192)
        self.hud_vao = self.ctx.vertex_array(
            self.hud_program, [(self.hud_vbo, "2f 3f", "in_pos", "in_color")]
        )
        self.hud_program["u_screen"].value = (window.width, window.height)

        pyglet.clock.schedule_interval(self.update, 1 / 60.0)

    def _ensure_chunks_around_player(self):
        pcx = int(math.floor(self.player.pos[0] / CHUNK_SIZE))
        pcz = int(math.floor(self.player.pos[2] / CHUNK_SIZE))
        for dx in range(-RENDER_RADIUS, RENDER_RADIUS + 1):
            for dz in range(-RENDER_RADIUS, RENDER_RADIUS + 1):
                self.world.ensure_chunk(pcx + dx, pcz + dz)

    def _rebuild_dirty_meshes(self, max_per_frame=2):
        built = 0
        for chunk in list(self.world.chunks.values()):
            if not chunk.dirty:
                continue
            data = build_chunk_mesh(self.world, chunk)
            if chunk.vao is not None:
                chunk.vao.release()
                chunk.vao = None
            if chunk.vbo is not None:
                chunk.vbo.release()
                chunk.vbo = None
            if data is not None and len(data) > 0:
                chunk.vbo = self.ctx.buffer(data.tobytes())
                chunk.vao = self.ctx.vertex_array(
                    self.program,
                    [(chunk.vbo, "3f 3f", "in_pos", "in_color")],
                )
                chunk.vertex_count = len(data) // 6
            else:
                chunk.vertex_count = 0
            chunk.dirty = False
            built += 1
            if built >= max_per_frame:
                break

    # ----- Events -----
    def on_resize(self, width, height):
        self.ctx.viewport = (0, 0, width, height)
        self.hud_program["u_screen"].value = (width, height)

    def on_mouse_motion(self, x, y, dx, dy):
        if not self._mouse_captured:
            return
        self.player.yaw += dx * MOUSE_SENSITIVITY
        self.player.pitch += dy * MOUSE_SENSITIVITY
        limit = math.radians(89.0)
        if self.player.pitch > limit:
            self.player.pitch = limit
        if self.player.pitch < -limit:
            self.player.pitch = -limit

    def on_mouse_press(self, x, y, button, modifiers):
        if not self._mouse_captured:
            self.window.set_exclusive_mouse(True)
            self._mouse_captured = True
            return
        eye = self.player.eye_pos()
        dirv = self.player.forward_vec()
        hit, face = raycast(self.world, eye, dirv)
        if hit is None:
            return
        if button == mouse.LEFT:
            self.world.set_block(hit[0], hit[1], hit[2], AIR)
        elif button == mouse.RIGHT and face is not None:
            place = (hit[0] - face[0], hit[1] - face[1], hit[2] - face[2])
            if not self._block_overlaps_player(place):
                self.world.set_block(
                    place[0], place[1], place[2], HOTBAR[self.player.selected_slot]
                )

    def _block_overlaps_player(self, block):
        bx, by, bz = block
        px, py, pz = float(self.player.pos[0]), float(self.player.pos[1]), float(self.player.pos[2])
        if bx + 1 <= px - PLAYER_RADIUS or bx >= px + PLAYER_RADIUS:
            return False
        if bz + 1 <= pz - PLAYER_RADIUS or bz >= pz + PLAYER_RADIUS:
            return False
        if by + 1 <= py or by >= py + PLAYER_HEIGHT:
            return False
        return True

    def on_key_press(self, symbol, modifiers):
        self._keys_down.add(symbol)
        if symbol == key.ESCAPE:
            if self._mouse_captured:
                self.window.set_exclusive_mouse(False)
                self._mouse_captured = False
            else:
                pyglet.app.exit()
        elif symbol == key.SPACE:
            if self.player.on_ground:
                self.player.vel[1] = JUMP_SPEED
                self.player.on_ground = False
        elif key._1 <= symbol <= key._6:
            self.player.selected_slot = symbol - key._1

    def on_key_release(self, symbol, modifiers):
        self._keys_down.discard(symbol)

    def on_activate(self):
        # Window regained focus — clear stale keys
        self._keys_down.clear()

    def on_deactivate(self):
        self._keys_down.clear()
        if self._mouse_captured:
            self.window.set_exclusive_mouse(False)
            self._mouse_captured = False

    # ----- Update -----
    def update(self, dt):
        if dt > 0.1:
            dt = 0.1

        speed = SPRINT_SPEED if (key.LSHIFT in self._keys_down or key.RSHIFT in self._keys_down) else MOVE_SPEED
        fwd = self.player.forward_vec()
        fwd[1] = 0.0
        n = np.linalg.norm(fwd)
        if n > 0:
            fwd /= n
        right = self.player.right_vec()

        wish = np.zeros(3, dtype="f4")
        if key.W in self._keys_down:
            wish += fwd
        if key.S in self._keys_down:
            wish -= fwd
        if key.D in self._keys_down:
            wish += right
        if key.A in self._keys_down:
            wish -= right
        wn = np.linalg.norm(wish)
        if wn > 0:
            wish /= wn

        self.player.vel[0] = wish[0] * speed
        self.player.vel[2] = wish[2] * speed

        move_player(self.world, self.player, dt)

        # Respawn if fell out of world
        if self.player.pos[1] < -10:
            self.player.pos = np.array([8.0, 40.0, 8.0], dtype="f4")
            self.player.vel[:] = 0.0

        self._ensure_chunks_around_player()
        self._rebuild_dirty_meshes()

    # ----- Render -----
    def on_draw(self):
        self.ctx.clear(0.53, 0.81, 0.92)
        self.ctx.enable(moderngl.DEPTH_TEST | moderngl.CULL_FACE)

        w, h = self.window.width, self.window.height
        proj = perspective(70.0, w / max(1, h), 0.1, 500.0)
        eye = self.player.eye_pos()
        fwd = self.player.forward_vec()
        view = look_at(eye, eye + fwd, (0.0, 1.0, 0.0))
        mvp = (proj @ view).astype("f4")
        self.program["u_mvp"].write(mvp.T.tobytes())

        for chunk in self.world.chunks.values():
            if chunk.vao is not None and chunk.vertex_count > 0:
                chunk.vao.render(moderngl.TRIANGLES)

        self._draw_hud()

    def _draw_hud(self):
        self.ctx.disable(moderngl.DEPTH_TEST | moderngl.CULL_FACE)
        w, h = self.window.width, self.window.height
        verts = []

        cx, cy = w / 2, h / 2
        col = (1.0, 1.0, 1.0)
        size = 10
        self._add_quad(verts, cx - size, cy - 1, size * 2, 2, col)
        self._add_quad(verts, cx - 1, cy - size, 2, size * 2, col)

        slot_size = 44
        pad = 4
        total_w = len(HOTBAR) * slot_size + (len(HOTBAR) - 1) * pad
        start_x = (w - total_w) / 2
        y0 = h - slot_size - 16
        for i, blk in enumerate(HOTBAR):
            x0 = start_x + i * (slot_size + pad)
            border = (1.0, 1.0, 1.0) if i == self.player.selected_slot else (0.1, 0.1, 0.1)
            self._add_quad(verts, x0 - 2, y0 - 2, slot_size + 4, slot_size + 4, border)
            self._add_quad(verts, x0, y0, slot_size, slot_size, (0.0, 0.0, 0.0))
            color = BLOCK_COLORS.get(blk, (1, 0, 1))
            self._add_quad(verts, x0 + 6, y0 + 6, slot_size - 12, slot_size - 12, color)

        data = np.array(verts, dtype="f4").tobytes()
        if len(data) > self.hud_vbo.size:
            self.hud_vbo.orphan(len(data))
        self.hud_vbo.write(data)
        self.hud_vao.render(moderngl.TRIANGLES, vertices=len(verts) // 5)

    @staticmethod
    def _add_quad(verts, x, y, w, h, color):
        cr, cg, cb = color
        verts += [x,     y,     cr, cg, cb,
                  x + w, y,     cr, cg, cb,
                  x + w, y + h, cr, cg, cb,
                  x,     y,     cr, cg, cb,
                  x + w, y + h, cr, cg, cb,
                  x,     y + h, cr, cg, cb]
