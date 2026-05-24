from typing import List, Dict
import numpy as np
from engine.world.chunk import Chunk
from engine.world.block_registry import BlockRegistry

class World:
    def __init__(self, seed: int, chunk_size: int):
        self.seed = seed
        self.chunk_size = chunk_size
        self.chunks: Dict[str, Chunk] = {}
        self.block_registry = BlockRegistry()
        self.generate_world()

    def generate_world(self):
        # Generate initial chunks around the origin
        for x in range(-1, 2):
            for z in range(-1, 2):
                self.load_chunk(x, z)

    def load_chunk(self, chunk_x: int, chunk_z: int):
        chunk_key = f"{chunk_x}_{chunk_z}"
        if chunk_key not in self.chunks:
            chunk = Chunk(chunk_x, chunk_z, self.chunk_size, self.block_registry)
            chunk.generate()
            self.chunks[chunk_key] = chunk

    def unload_chunk(self, chunk_x: int, chunk_z: int):
        chunk_key = f"{chunk_x}_{chunk_z}"
        if chunk_key in self.chunks:
            del self.chunks[chunk_key]

    def get_chunk(self, chunk_x: int, chunk_z: int) -> Chunk:
        chunk_key = f"{chunk_x}_{chunk_z}"
        return self.chunks.get(chunk_key)

    def get_block(self, x: int, y: int, z: int):
        chunk_x = x // self.chunk_size
        chunk_z = z // self.chunk_size
        chunk = self.get_chunk(chunk_x, chunk_z)
        if chunk:
            return chunk.get_block(x % self.chunk_size, y, z % self.chunk_size)
        return None

    def set_block(self, x: int, y: int, z: int, block_id: int):
        chunk_x = x // self.chunk_size
        chunk_z = z // self.chunk_size
        chunk = self.get_chunk(chunk_x, chunk_z)
        if chunk:
            chunk.set_block(x % self.chunk_size, y, z % self.chunk_size, block_id)

    def update(self):
        # Update logic for the world, such as chunk loading/unloading based on player position
        pass

    def save(self):
        # Save world state to a file
        pass

    def load(self):
        # Load world state from a file
        pass