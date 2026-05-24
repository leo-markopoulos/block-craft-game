from typing import List
import moderngl
import numpy as np

class Renderer:
    def __init__(self, width: int, height: int):
        self.width = width
        self.height = height
        self.ctx = moderngl.create_standalone_context()
        self.framebuffer = self.ctx.framebuffer(color_attachments=[self.ctx.texture((width, height), 4)])
        self.prog = None  # Shader program will be set later
        self.camera = None  # Camera object will be set later

    def load_shaders(self, vertex_shader: str, fragment_shader: str):
        """Load and compile shaders."""
        self.prog = self.ctx.program(vertex_shader=vertex_shader, fragment_shader=fragment_shader)

    def set_camera(self, camera):
        """Set the camera for the renderer."""
        self.camera = camera

    def render(self, chunks: List):
        """Render the game world."""
        self.framebuffer.use()
        self.ctx.clear()

        if self.prog:
            self.prog['view'].write(self.camera.get_view_matrix())
            self.prog['projection'].write(self.camera.get_projection_matrix())

        for chunk in chunks:
            if chunk.is_visible(self.camera):
                chunk.render(self.prog)

        self.ctx.finish()

    def get_frame(self):
        """Return the rendered frame."""
        return self.framebuffer.read(components=3)

    def cleanup(self):
        """Cleanup resources."""
        self.framebuffer.release()
        self.ctx.release()