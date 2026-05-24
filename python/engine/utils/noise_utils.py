from noise import snoise2
import numpy as np

def generate_perlin_noise(width: int, height: int, scale: float, octaves: int, persistence: float, lacunarity: float, seed: int) -> np.ndarray:
    noise = np.zeros((height, width), dtype=np.float32)
    for octave in range(octaves):
        frequency = lacunarity ** octave
        amplitude = persistence ** octave
        for y in range(height):
            for x in range(width):
                noise[y][x] += amplitude * snoise2((x + seed) / scale * frequency, (y + seed) / scale * frequency)
    return noise

def normalize_noise(noise: np.ndarray) -> np.ndarray:
    min_val = np.min(noise)
    max_val = np.max(noise)
    return (noise - min_val) / (max_val - min_val)

def generate_heightmap(width: int, height: int, scale: float, octaves: int, persistence: float, lacunarity: float, seed: int) -> np.ndarray:
    noise = generate_perlin_noise(width, height, scale, octaves, persistence, lacunarity, seed)
    return normalize_noise(noise) * 255  # Scale to 0-255 for heightmap representation

def generate_cave_noise(width: int, height: int, scale: float, threshold: float, seed: int) -> np.ndarray:
    noise = generate_perlin_noise(width, height, scale, 1, 0.5, 2.0, seed)
    return (noise > threshold).astype(np.uint8)  # Convert to binary cave representation