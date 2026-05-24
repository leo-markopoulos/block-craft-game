# Fragment Shader for Terrain Rendering

# This shader is responsible for rendering the terrain with appropriate lighting and texture mapping.

# Input variables from the vertex shader
in vec2 v_texCoord; // Texture coordinates
in vec3 v_normal;   // Normal vector for lighting
in vec3 v_position; // Fragment position in world space

# Output variable to the framebuffer
out vec4 fragColor; // Final color of the fragment

# Uniforms for texture and lighting
uniform sampler2D u_texture; // Texture sampler
uniform vec3 u_lightDirection; // Direction of the light source
uniform vec3 u_lightColor; // Color of the light
uniform vec3 u_ambientColor; // Ambient light color

void main() {
    // Sample the texture color
    vec4 texColor = texture(u_texture, v_texCoord);

    // Calculate lighting based on the normal and light direction
    float lightIntensity = max(dot(normalize(v_normal), normalize(u_lightDirection)), 0.0);
    vec3 diffuse = lightIntensity * u_lightColor * texColor.rgb;

    // Combine diffuse and ambient lighting
    vec3 finalColor = diffuse + u_ambientColor * texColor.rgb;

    // Set the fragment color
    fragColor = vec4(finalColor, texColor.a);
}