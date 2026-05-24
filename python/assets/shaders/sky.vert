# Vertex Shader for Sky Rendering

# This shader is responsible for rendering the sky in the voxel sandbox game. It takes in the vertex positions and transforms them to clip space, allowing for a simple skybox effect.

# Vertex Shader Code
# Sky Vertex Shader (sky.vert)

#version 330 core

layout(location = 0) in vec3 aPos; // Vertex position input

uniform mat4 projection; // Projection matrix
uniform mat4 view; // View matrix

out vec3 TexCoords; // Output texture coordinates

void main()
{
    TexCoords = aPos; // Pass the vertex position as texture coordinates
    gl_Position = projection * view * vec4(aPos, 1.0); // Transform the vertex position to clip space
}