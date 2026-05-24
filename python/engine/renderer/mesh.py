from typing import List, Tuple
import numpy as np
import moderngl

class Mesh:
    def __init__(self, ctx: moderngl.Context):
        self.ctx = ctx
        self.vbo = None
        self.ibo = None
        self.vertex_count = 0

    def create_buffers(self, vertices: List[float], indices: List[int]):
        """Create vertex and index buffers."""
        self.vertex_count = len(indices)
        self.vbo = self.ctx.buffer(np.array(vertices, dtype='f4'))
        self.ibo = self.ctx.buffer(np.array(indices, dtype='i4'))
        
    def render(self, program: moderngl.Program):
        """Render the mesh using the provided shader program."""
        if self.vbo is None or self.ibo is None:
            raise ValueError("Buffers not initialized. Call create_buffers() first.")
        
        vao = self.ctx.simple_vertex_array(program, self.vbo, 'in_vert', 'in_normal', 'in_texcoord')
        vao.render(moderngl.TRIANGLES, self.ibo)

    def delete_buffers(self):
        """Delete the vertex and index buffers."""
        if self.vbo:
            self.vbo.release()
            self.vbo = None
        if self.ibo:
            self.ibo.release()
            self.ibo = None
        self.vertex_count = 0

    def get_vertex_count(self) -> int:
        """Return the number of vertices in the mesh."""
        return self.vertex_count

    def update_vertices(self, vertices: List[float]):
        """Update the vertex buffer with new vertex data."""
        if self.vbo is None:
            raise ValueError("Vertex buffer not initialized. Call create_buffers() first.")
        self.vbo.write(np.array(vertices, dtype='f4'))