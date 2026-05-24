from dataclasses import dataclass, field
from typing import Dict, Type

class Block:
    def __init__(self, block_id: int, name: str, texture: str, solid: bool = True):
        self.block_id = block_id
        self.name = name
        self.texture = texture
        self.solid = solid

class BlockRegistry:
    def __init__(self):
        self.blocks: Dict[int, Block] = {}
        self.block_names: Dict[str, Block] = {}

    def register_block(self, block: Block):
        self.blocks[block.block_id] = block
        self.block_names[block.name] = block

    def get_block_by_id(self, block_id: int) -> Block:
        return self.blocks.get(block_id)

    def get_block_by_name(self, name: str) -> Block:
        return self.block_names.get(name)

# Predefined blocks
def create_default_blocks() -> BlockRegistry:
    registry = BlockRegistry()
    registry.register_block(Block(0, "Air", "air_texture", solid=False))
    registry.register_block(Block(1, "Grass", "grass_texture"))
    registry.register_block(Block(2, "Dirt", "dirt_texture"))
    registry.register_block(Block(3, "Stone", "stone_texture"))
    registry.register_block(Block(4, "Sand", "sand_texture"))
    registry.register_block(Block(5, "Water", "water_texture", solid=False))
    registry.register_block(Block(6, "Wood", "wood_texture"))
    registry.register_block(Block(7, "Leaves", "leaves_texture", solid=False))
    registry.register_block(Block(8, "Glass", "glass_texture", solid=False))
    registry.register_block(Block(9, "Torch", "torch_texture"))
    return registry

# Global block registry instance
block_registry = create_default_blocks()