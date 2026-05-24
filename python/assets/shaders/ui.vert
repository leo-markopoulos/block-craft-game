# Vertex Shader for UI Rendering

# This shader is responsible for rendering the user interface elements in the game.
# It transforms the vertex positions and passes texture coordinates to the fragment shader.

# Vertex Shader Code
# Version declaration
#version 330 core

# Input attributes
layout(location = 0) in vec2 aPos;  // Position of the vertex
layout(location = 1) in vec2 aTexCoord;  // Texture coordinates

# Output to the fragment shader
out vec2 TexCoord;

# Uniforms
uniform mat4 projection;  // Projection matrix for UI scaling

void main()
{
    # Transform the vertex position using the projection matrix
    gl_Position = projection * vec4(aPos, 0.0, 1.0);
    
    # Pass the texture coordinates to the fragment shader
    TexCoord = aTexCoord;
}