# Vertex Shader for Terrain Rendering

# This shader is responsible for transforming vertex positions and passing necessary data to the fragment shader.

# Vertex attributes
# - position: The position of the vertex in model space.
# - normal: The normal vector for lighting calculations.
# - texCoord: The texture coordinates for mapping textures.

# Uniforms
# - model: The model matrix for transforming vertex positions.
# - view: The view matrix for the camera.
# - projection: The projection matrix for perspective.

# Output
# - fragTexCoord: The texture coordinates passed to the fragment shader.
# - fragNormal: The normal vector passed to the fragment shader.

# GLSL version
# This shader uses GLSL version 330 core.

# Vertex shader code
# The shader transforms the vertex position and passes the necessary data to the fragment shader.

# Vertex shader
# version 330 core

# layout(location = 0) in vec3 position; // Vertex position
# layout(location = 1) in vec3 normal;   // Vertex normal
# layout(location = 2) in vec2 texCoord;  // Vertex texture coordinates

# uniform mat4 model;       // Model matrix
# uniform mat4 view;        // View matrix
# uniform mat4 projection;   // Projection matrix

# out vec2 fragTexCoord;    // Output texture coordinates
# out vec3 fragNormal;       // Output normal vector

# void main() {
#     // Transform the vertex position
#     gl_Position = projection * view * model * vec4(position, 1.0);
#     
#     // Pass the texture coordinates to the fragment shader
#     fragTexCoord = texCoord;
#     
#     // Pass the normal vector to the fragment shader
#     fragNormal = normalize(mat3(model) * normal);
# }