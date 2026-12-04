#version 330 core

// [R01, R02] Atributos de vértice vindos do VBO: posição (x, y) e coordenada de textura (u, v)
layout (location = 0) in vec2 a_pos;
layout (location = 1) in vec2 a_texCoord;

// [R04, R05] Matrizes de Transformação (Model), Câmera 2D (View) e Projeção Ortográfica (Projection)
uniform mat4 u_model;
uniform mat4 u_view;
uniform mat4 u_projection;

out vec2 v_texCoord;
out vec2 v_worldPos; // Posição no mundo para calcular a distância da lanterna no Fragment Shader

void main() {
    // Calcula a posição do vértice no espaço do mundo
    vec4 worldPosition = u_model * vec4(a_pos, 0.0, 1.0);
    v_worldPos = worldPosition.xy;
    v_texCoord = a_texCoord;

    // Aplica Câmera 2D (View) e Projeção Ortográfica (Projection)
    gl_Position = u_projection * u_view * worldPosition;
}