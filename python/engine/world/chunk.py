from dataclasses import dataclass, field
import numpy as np
from typing import List, Optional

@dataclass
class Voxel:
    block_id: int
    light_level: int

@dataclass
class Chunk:
    position: tuple
    size: int
    voxels: np.ndarray = field(init=False)
    is_generated: bool = False

    def __post_init__(self):
        self.voxels = np.zeros((self.size, self.size, self.size), dtype=Voxel)

    def generate(self):
        # Placeholder for chunk generation logic
        self.is_generated = True

    def get_voxel(self, x: int, y: int, z: int) -> Optional[Voxel]:
        if 0 <= x < self.size and 0 <= y < self.size and 0 <= z < self.size:
            return self.voxels[x, y, z]
        return None

    def set_voxel(self, x: int, y: int, z: int, voxel: Voxel):
        if 0 <= x < self.size and 0 <= y < self.size and 0 <= z < self.size:
            self.voxels[x, y, z] = voxel

    def update(self):
        # Placeholder for chunk update logic
        pass

    def unload(self):
        # Logic to unload the chunk
        self.is_generated = False
        self.voxels.fill(0)  # Clear voxel data
