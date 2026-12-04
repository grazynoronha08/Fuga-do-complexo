#version 330 core

in vec2 v_texCoord;
in vec2 v_worldPos;

out vec4 FragColor;

// [R06] Textura aplicada ao objeto
uniform sampler2D u_texture;
uniform vec3 u_colorTint;

// [Desafio Adicional - Iluminação 2D] Parâmetros da lanterna na Sala 3
uniform float u_ambientLight; // 1.0 nas salas normais; ~0.05 na sala escura
uniform vec2 u_lightPos;      // Posição (x, y) do agente/lanterna no mundo
uniform float u_lightRadius;  // Raio de alcance da luz
uniform vec3 u_lightColor;    // Cor da luz (ex: branco amarelado)

void main() {
    vec4 texColor = texture(u_texture, v_texCoord) * vec4(u_colorTint, 1.0);

    // Descarta pixels totalmente transparentes (útil para sprites PNG)
    if (texColor.a < 0.1) {
        discard;
    }

    // Cálculo da atenuação suave da lanterna (Iluminação 2D)
    float dist = distance(v_worldPos, u_lightPos);
    float spotIntensity = smoothstep(u_lightRadius, u_lightRadius * 0.2, dist);

    // Combina a luz ambiente da sala com o foco da lanterna
    vec3 lighting = vec3(u_ambientLight) + (u_lightColor * spotIntensity);
    lighting = clamp(lighting, 0.0, 1.0);

    FragColor = vec4(texColor.rgb * lighting, texColor.a);
}