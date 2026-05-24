# Sky Fragment Shader (sky.frag)

#version 330 core

out vec4 FragColor;

in vec3 FragPos;
in vec3 Normal;

uniform vec3 lightPos;
uniform vec3 viewPos;

void main()
{
    // Calculate the color of the sky based on the fragment position
    vec3 skyColor = vec3(0.5, 0.7, 1.0); // Light blue color for the sky
    vec3 sunColor = vec3(1.0, 1.0, 0.5); // Yellow color for the sun

    // Simple lighting effect based on the normal direction
    float brightness = max(dot(normalize(Normal), normalize(lightPos - FragPos)), 0.0);
    vec3 finalColor = mix(skyColor, sunColor, brightness);

    FragColor = vec4(finalColor, 1.0);
}