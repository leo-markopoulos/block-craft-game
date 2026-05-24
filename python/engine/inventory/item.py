from dataclasses import dataclass

@dataclass
class Item:
    id: int
    name: str
    texture: str
    stackable: bool = True
    max_stack_size: int = 64

    def __post_init__(self):
        if self.stackable and self.max_stack_size <= 0:
            raise ValueError("Max stack size must be greater than 0 for stackable items.")

    def __repr__(self):
        return f"Item(id={self.id}, name='{self.name}', texture='{self.texture}', stackable={self.stackable}, max_stack_size={self.max_stack_size})"