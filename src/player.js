import * as THREE from "three";
import { CHUNK_HEIGHT } from "./world.js";

const PLAYER_HEIGHT = 1.75;   // eye height
const PLAYER_RADIUS = 0.3;    // half-extent on horizontal axes
const PLAYER_FEET   = 1.55;   // distance from eye down to feet
const GRAVITY       = 28.0;
const JUMP_SPEED    = 8.5;
const WALK_SPEED    = 4.6;
const SPRINT_SPEED  = 7.2;
const FLY_SPEED     = 12.0;

export class Player {
  constructor(world, camera) {
    this.world = world;
    this.camera = camera;
    this.position = new THREE.Vector3(8, CHUNK_HEIGHT - 10, 8);
    this.velocity = new THREE.Vector3();
    this.onGround = false;
    this.fly = false;

    this.yaw = 0;
    this.pitch = 0;

    this.input = { fwd: false, back: false, left: false, right: false, jump: false, sprint: false, descend: false };
    this._tmpDir = new THREE.Vector3();
  }

  setYawPitch(yaw, pitch) {
    this.yaw = yaw;
    const lim = Math.PI / 2 - 0.001;
    this.pitch = Math.max(-lim, Math.min(lim, pitch));
  }

  toggleFly() {
    this.fly = !this.fly;
    this.velocity.set(0, 0, 0);
  }

  update(dt) {
    // Build movement direction in horizontal plane based on yaw
    const sinY = Math.sin(this.yaw), cosY = Math.cos(this.yaw);
    let mx = 0, mz = 0;
    if (this.input.fwd)  { mx -= sinY; mz -= cosY; }
    if (this.input.back) { mx += sinY; mz += cosY; }
    if (this.input.left) { mx -= cosY; mz += sinY; }
    if (this.input.right){ mx += cosY; mz -= sinY; }
    const len = Math.hypot(mx, mz);
    if (len > 0) { mx /= len; mz /= len; }

    if (this.fly) {
      const speed = this.input.sprint ? FLY_SPEED * 1.6 : FLY_SPEED;
      this.velocity.x = mx * speed;
      this.velocity.z = mz * speed;
      this.velocity.y = (this.input.jump ? speed : 0) + (this.input.descend ? -speed : 0);
      this.position.x += this.velocity.x * dt;
      this.position.y += this.velocity.y * dt;
      this.position.z += this.velocity.z * dt;
    } else {
      const speed = this.input.sprint ? SPRINT_SPEED : WALK_SPEED;
      this.velocity.x = mx * speed;
      this.velocity.z = mz * speed;

      if (this.onGround && this.input.jump) {
        this.velocity.y = JUMP_SPEED;
        this.onGround = false;
      }
      this.velocity.y -= GRAVITY * dt;
      if (this.velocity.y < -50) this.velocity.y = -50;

      this.moveWithCollision(this.velocity.x * dt, this.velocity.y * dt, this.velocity.z * dt);
    }

    // Update camera transform
    this.camera.position.copy(this.position);
    this.camera.rotation.order = "YXZ";
    this.camera.rotation.set(this.pitch, this.yaw, 0);
  }

  moveWithCollision(dx, dy, dz) {
    // Move on each axis separately, resolve collisions.
    this.position.x += dx;
    if (this.collidesAt(this.position)) {
      this.position.x -= dx;
      this.velocity.x = 0;
    }

    this.position.y += dy;
    if (this.collidesAt(this.position)) {
      this.position.y -= dy;
      if (dy < 0) this.onGround = true;
      this.velocity.y = 0;
    } else if (dy < 0) {
      // Probe slightly below to test "on ground"
      this.position.y -= 0.05;
      const grounded = this.collidesAt(this.position);
      this.position.y += 0.05;
      this.onGround = grounded;
    } else {
      this.onGround = false;
    }

    this.position.z += dz;
    if (this.collidesAt(this.position)) {
      this.position.z -= dz;
      this.velocity.z = 0;
    }
  }

  collidesAt(p) {
    // AABB from (p - radius, p - feet, p - radius) to (p + radius, p + 0.2, p + radius)
    const minX = Math.floor(p.x - PLAYER_RADIUS);
    const maxX = Math.floor(p.x + PLAYER_RADIUS);
    const minY = Math.floor(p.y - PLAYER_FEET);
    const maxY = Math.floor(p.y + 0.2);
    const minZ = Math.floor(p.z - PLAYER_RADIUS);
    const maxZ = Math.floor(p.z + PLAYER_RADIUS);
    for (let x = minX; x <= maxX; x++) {
      for (let y = minY; y <= maxY; y++) {
        for (let z = minZ; z <= maxZ; z++) {
          if (this.world.isSolidAt(x, y, z)) return true;
        }
      }
    }
    return false;
  }
}
