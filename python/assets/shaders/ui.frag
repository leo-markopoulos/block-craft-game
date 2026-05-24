# Fragment Shader for UI Rendering

# This shader is responsible for rendering the user interface elements in the game.
# It takes in texture coordinates and outputs the final color for each pixel.

# Version declaration
#version 330 core

# Input from the vertex shader
in vec2 fragTexCoord;

# Output color
out vec4 outColor;

# Uniforms for texture
uniform sampler2D uiTexture;

void main() {
    # Sample the texture at the given texture coordinates
    outColor = texture(uiTexture, fragTexCoord);
}