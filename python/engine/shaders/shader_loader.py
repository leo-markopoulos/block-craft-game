import os
from typing import List

def load_shader(shader_type: str, file_path: str) -> int:
    """Load and compile a shader from a file."""
    with open(file_path, 'r') as file:
        shader_source = file.read()

    shader = glCreateShader(shader_type)
    glShaderSource(shader, shader_source)
    glCompileShader(shader)

    # Check for compilation errors
    compile_status = glGetShaderiv(shader, GL_COMPILE_STATUS)
    if compile_status != GL_TRUE:
        error_log = glGetShaderInfoLog(shader)
        glDeleteShader(shader)
        raise RuntimeError(f"Shader compilation failed: {error_log.decode()}")

    return shader

def load_shaders(shader_files: List[str]) -> int:
    """Load and link multiple shaders into a shader program."""
    shaders = []
    for shader_file in shader_files:
        shader_type = GL_VERTEX_SHADER if shader_file.endswith('.vert') else GL_FRAGMENT_SHADER
        shader = load_shader(shader_type, shader_file)
        shaders.append(shader)

    program = glCreateProgram()
    for shader in shaders:
        glAttachShader(program, shader)

    glLinkProgram(program)

    # Clean up shaders as they are no longer needed after linking
    for shader in shaders:
        glDeleteShader(shader)

    return program

def get_shader_path(shader_name: str) -> str:
    """Construct the full path for a shader file."""
    return os.path.join(os.path.dirname(__file__), shader_name)