from typing import Dict, List
from engine.world.chunk import Chunk

class ChunkManager:
    def __init__(self, chunk_size: int, load_distance: int):
        self.chunk_size = chunk_size
        self.load_distance = load_distance
        self.chunks: Dict[str, Chunk] = {}
        self.loaded_chunks: List[Chunk] = []

    def get_chunk_key(self, x: int, z: int) -> str:
        return f"{x}_{z}"

    def load_chunk(self, x: int, z: int) -> None:
        key = self.get_chunk_key(x, z)
        if key not in self.chunks:
            chunk = Chunk(x, z, self.chunk_size)
            chunk.generate()  # Assuming generate method exists in Chunk
            self.chunks[key] = chunk
            self.loaded_chunks.append(chunk)

    def unload_chunk(self, x: int, z: int) -> None:
        key = self.get_chunk_key(x, z)
        if key in self.chunks:
            chunk = self.chunks.pop(key)
            self.loaded_chunks.remove(chunk)

    def update_chunks(self, player_x: int, player_z: int) -> None:
        for x in range(player_x - self.load_distance, player_x + self.load_distance + 1):
            for z in range(player_z - self.load_distance, player_z + self.load_distance + 1):
                self.load_chunk(x, z)

        # Unload chunks that are outside the load distance
        for key in list(self.chunks.keys()):
            x, z = map(int, key.split('_'))
            if abs(x - player_x) > self.load_distance or abs(z - player_z) > self.load_distance:
                self.unload_chunk(x, z)

    def get_loaded_chunks(self) -> List[Chunk]:
        return self.loaded_chunks