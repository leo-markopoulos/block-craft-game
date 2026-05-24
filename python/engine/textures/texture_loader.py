from PIL import Image
import numpy as np

class TextureLoader:
    def __init__(self):
        self.textures = {}

    def load_texture(self, file_path: str) -> int:
        """Load a texture from an image file and return its ID."""
        image = Image.open(file_path).convert("RGBA")
        texture_data = np.array(image)

        texture_id = self._generate_texture_id()
        self.textures[texture_id] = texture_data
        return texture_id

    def _generate_texture_id(self) -> int:
        """Generate a unique texture ID."""
        return len(self.textures) + 1

    def get_texture(self, texture_id: int) -> np.ndarray:
        """Retrieve the texture data by its ID."""
        return self.textures.get(texture_id)

    def unload_texture(self, texture_id: int):
        """Unload a texture by its ID."""
        if texture_id in self.textures:
            del self.textures[texture_id]