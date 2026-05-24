from typing import List
import moderngl
import numpy as np

class ShaderProgram:
    def __init__(self, context: moderngl.Context, vertex_shader_source: str, fragment_shader_source: str):
        self.program = context.program(
            vertex_shader=vertex_shader_source,
            fragment_shader=fragment_shader_source
        )

    def use(self):
        self.program.use()

    def set_uniform(self, name: str, value):
        if isinstance(value, int):
            self.program[name] = value
        elif isinstance(value, float):
            self.program[name] = value
        elif isinstance(value, np.ndarray):
            if value.ndim == 1:
                self.program[name] = value
            elif value.ndim == 2:
                if value.shape[0] == 4 and value.shape[1] == 4:
                    self.program[name] = value
                else:
                    raise ValueError("Expected a 4x4 matrix for uniform.")
            else:
                raise ValueError("Unsupported array dimension for uniform.")
        else:
            raise TypeError("Unsupported uniform type.")

    def set_uniforms(self, uniforms: dict):
        for name, value in uniforms.items():
            self.set_uniform(name, value)