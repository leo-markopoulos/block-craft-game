from dataclasses import dataclass

@dataclass
class Block:
    id: int
    name: str
    texture_index: int
    is_solid: bool
    is_transparent: bool
    emits_light: bool
    light_level: int

    def __post_init__(self):
        if self.light_level < 0 or self.light_level > 15:
            raise ValueError("Light level must be between 0 and 15.")

    def __repr__(self):
        return f"Block(id={self.id}, name='{self.name}', texture_index={self.texture_index}, " \
               f"is_solid={self.is_solid}, is_transparent={self.is_transparent}, " \
               f"emits_light={self.emits_light}, light_level={self.light_level})"