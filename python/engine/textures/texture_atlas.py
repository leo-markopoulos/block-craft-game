from typing import List, Tuple
import numpy as np
from PIL import Image

class TextureAtlas:
    def __init__(self, texture_size: int, atlas_size: int):
        self.texture_size = texture_size
        self.atlas_size = atlas_size
        self.atlas_image = Image.new("RGBA", (atlas_size, atlas_size))
        self.texture_coords: List[Tuple[float, float, float, float]] = []
        self.current_x = 0
        self.current_y = 0
        self.row_height = 0

    def add_texture(self, image: Image.Image) -> Tuple[float, float, float, float]:
        if self.current_x + self.texture_size > self.atlas_size:
            self.current_x = 0
            self.current_y += self.row_height
            self.row_height = 0

        if self.current_y + self.texture_size > self.atlas_size:
            raise ValueError("Texture atlas is full")

        self.atlas_image.paste(image, (self.current_x, self.current_y))
        coords = (
            self.current_x / self.atlas_size,
            self.current_y / self.atlas_size,
            (self.current_x + self.texture_size) / self.atlas_size,
            (self.current_y + self.texture_size) / self.atlas_size,
        )
        self.texture_coords.append(coords)

        self.current_x += self.texture_size
        self.row_height = max(self.row_height, self.texture_size)

        return coords

    def save_atlas(self, path: str):
        self.atlas_image.save(path)

    def get_texture_coords(self) -> List[Tuple[float, float, float, float]]:
        return self.texture_coords