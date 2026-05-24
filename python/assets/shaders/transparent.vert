# Vertex Shader for Transparent Block Rendering

# This shader is responsible for rendering transparent blocks in the voxel engine.
# It takes vertex positions and texture coordinates as input and outputs the final vertex position and texture coordinates.

# Vertex shader for transparent blocks
# Version 330 core

# Layout location for vertex position
layout(location = 0) in vec3 aPos;
# Layout location for texture coordinates
layout(location = 1) in vec2 aTexCoord;

# Output to the fragment shader
out vec2 TexCoord;

# Uniforms for transformation matrices
uniform mat4 model;
uniform mat4 view;
uniform mat4 projection;

void main()
{
    # Calculate the final vertex position
    gl_Position = projection * view * model * vec4(aPos, 1.0);
    # Pass the texture coordinates to the fragment shader
    TexCoord = aTexCoord;
}