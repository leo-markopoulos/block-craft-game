// Tiny seeded value-noise / perlin-style 2D noise. Self-contained, no deps.
// Good enough for terrain heightmaps in a sandbox game.

function hash32(x) {
  x |= 0;
  x = ((x ^ 61) ^ (x >>> 16)) >>> 0;
  x = (x + (x << 3)) >>> 0;
  x = (x ^ (x >>> 4)) >>> 0;
  x = Math.imul(x, 0x27d4eb2d) >>> 0;
  x = (x ^ (x >>> 15)) >>> 0;
  return x;
}

function rand2D(seed, ix, iy) {
  const h = hash32(hash32(ix + seed * 374761) ^ (iy * 668265263));
  return (h / 0xffffffff) * 2 - 1;
}

function fade(t) {
  return t * t * t * (t * (t * 6 - 15) + 10);
}

function lerp(a, b, t) {
  return a + (b - a) * t;
}

export function noise2D(seed, x, y) {
  const x0 = Math.floor(x), y0 = Math.floor(y);
  const x1 = x0 + 1,        y1 = y0 + 1;
  const sx = fade(x - x0),  sy = fade(y - y0);

  const n00 = rand2D(seed, x0, y0);
  const n10 = rand2D(seed, x1, y0);
  const n01 = rand2D(seed, x0, y1);
  const n11 = rand2D(seed, x1, y1);

  return lerp(lerp(n00, n10, sx), lerp(n01, n11, sx), sy);
}

export function fbm2D(seed, x, y, { octaves = 4, persistence = 0.5, lacunarity = 2 } = {}) {
  let amp = 1, freq = 1, sum = 0, norm = 0;
  for (let i = 0; i < octaves; i++) {
    sum += amp * noise2D(seed + i * 131, x * freq, y * freq);
    norm += amp;
    amp *= persistence;
    freq *= lacunarity;
  }
  return sum / norm;
}

// Deterministic [0,1) hash for placing features (trees, etc.)
export function hash01(seed, ix, iy) {
  return (hash32(hash32(ix + seed) ^ (iy * 2654435761)) >>> 0) / 0xffffffff;
}
