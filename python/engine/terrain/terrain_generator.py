from noise import snoise2
import numpy as np
from typing import List, Tuple

class TerrainGenerator:
    def __init__(self, seed: int, chunk_size: int, height_scale: float):
        self.seed = seed
        self.chunk_size = chunk_size
        self.height_scale = height_scale

    def generate_heightmap(self, x_offset: int, z_offset: int) -> np.ndarray:
        heightmap = np.zeros((self.chunk_size, self.chunk_size), dtype=np.float32)
        for x in range(self.chunk_size):
            for z in range(self.chunk_size):
                height = snoise2(
                    (x + x_offset) / 100.0,
                    (z + z_offset) / 100.0,
                    octaves=6,
                    persistence=0.5,
                    lacunarity=2.0,
                    repeatx=1024,
                    repeaty=1024,
                    base=self.seed
                )
                heightmap[x][z] = height * self.height_scale
        return heightmap

    def generate_terrain(self, x_offset: int, z_offset: int) -> List[Tuple[int, int, int]]:
        heightmap = self.generate_heightmap(x_offset, z_offset)
        terrain = []
        for x in range(self.chunk_size):
            for z in range(self.chunk_size):
                height = int(heightmap[x][z])
                terrain.append((x, height, z))
        return terrain

    def generate_caves(self, heightmap: np.ndarray) -> List[Tuple[int, int, int]]:
        caves = []
        for x in range(self.chunk_size):
            for z in range(self.chunk_size):
                if np.random.rand() < 0.1:  # 10% chance to create a cave
                    height = int(heightmap[x][z])
                    caves.append((x, height - 1, z))  # Cave one block below the surface
        return caves

    def generate_trees(self, heightmap: np.ndarray) -> List[Tuple[int, int, int]]:
        trees = []
        for x in range(self.chunk_size):
            for z in range(self.chunk_size):
                height = int(heightmap[x][z])
                if height > 5 and np.random.rand() < 0.05:  # 5% chance to place a tree
                    trees.append((x, height, z))  # Place tree on the surface
        return trees
