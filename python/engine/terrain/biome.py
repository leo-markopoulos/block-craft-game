from dataclasses import dataclass
from typing import List, Dict

@dataclass
class Biome:
    name: str
    temperature: float
    rainfall: float
    terrain_features: List[str]
    block_types: Dict[str, int]  # Block type and its frequency

    def generate_terrain(self):
        # Logic to generate terrain based on biome characteristics
        pass

# Example biomes
biomes = {
    "plains": Biome(
        name="Plains",
        temperature=0.8,
        rainfall=0.4,
        terrain_features=["grass", "flowers"],
        block_types={"grass": 70, "dirt": 20, "stone": 10}
    ),
    "desert": Biome(
        name="Desert",
        temperature=1.0,
        rainfall=0.1,
        terrain_features=["sand", "cacti"],
        block_types={"sand": 80, "stone": 15, "dirt": 5}
    ),
    "forest": Biome(
        name="Forest",
        temperature=0.7,
        rainfall=0.8,
        terrain_features=["trees", "bushes"],
        block_types={"grass": 50, "dirt": 30, "wood": 15, "leaves": 5}
    ),
    "mountain": Biome(
        name="Mountain",
        temperature=0.5,
        rainfall=0.5,
        terrain_features=["rocky", "snow"],
        block_types={"stone": 60, "dirt": 30, "snow": 10}
    )
}