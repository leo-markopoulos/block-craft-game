from noise import snoise3
import numpy as np
from typing import List, Tuple

class CaveGenerator:
    def __init__(self, width: int, height: int, depth: int, scale: float, threshold: float):
        self.width = width
        self.height = height
        self.depth = depth
        self.scale = scale
        self.threshold = threshold
        self.cave_map = np.zeros((width, height, depth), dtype=bool)

    def generate_caves(self, seed: int) -> np.ndarray:
        for x in range(self.width):
            for y in range(self.height):
                for z in range(self.depth):
                    noise_value = snoise3(
                        x / self.scale,
                        y / self.scale,
                        z / self.scale,
                        octaves=4,
                        persistence=0.5,
                        lacunarity=2.0,
                        repeatx=self.width,
                        repeaty=self.height,
                        repeatz=self.depth,
                        base=seed
                    )
                    self.cave_map[x, y, z] = noise_value < self.threshold
        return self.cave_map

    def get_cave_coordinates(self) -> List[Tuple[int, int, int]]:
        return [(x, y, z) for x in range(self.width) for y in range(self.height) for z in range(self.depth) if self.cave_map[x, y, z]]