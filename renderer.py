import os
import math
import numpy as np
from OpenGL.GL import *
from PIL import Image

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


class Renderer2D:
    def __init__(self, screen_width: int, screen_height: int):
        self.screen_width = screen_width
        self.screen_height = screen_height

        # Carrega e compila Vertex e Fragment Shaders
        vertex_path = os.path.join(BASE_DIR, "shaders", "vertex.glsl")
        fragment_path = os.path.join(BASE_DIR, "shaders", "fragment.glsl")
        self.shader_program = self._create_shader_program(vertex_path, fragment_path)

        # Configura VAO e VBO para um quadrado unitário (Quad)
        self.vao, self.vbo = self._create_quad_buffers()

        # Configura a Projeção Ortográfica (origem no canto inferior esquerdo)
        self.projection = self.ortho_matrix(0.0, float(screen_width), 0.0, float(screen_height), -1.0, 1.0)

        glUseProgram(self.shader_program)
        self.set_mat4("u_projection", self.projection)

        # Valores padrão de iluminação
        self.set_float("u_ambientLight", 1.0)
        self.set_vec2("u_lightPos", 0.0, 0.0)
        self.set_float("u_lightRadius", 150.0)
        self.set_vec3("u_lightColor", 1.0, 0.95, 0.8)

    def _create_shader_program(self, vertex_path: str, fragment_path: str) -> int:
        with open(vertex_path, "r", encoding="utf-8") as f:
            vertex_src = f.read()
        with open(fragment_path, "r", encoding="utf-8") as f:
            fragment_src = f.read()

        vs = self._compile_shader(vertex_src, GL_VERTEX_SHADER)
        fs = self._compile_shader(fragment_src, GL_FRAGMENT_SHADER)

        program = glCreateProgram()
        glAttachShader(program, vs)
        glAttachShader(program, fs)
        glLinkProgram(program)

        if not glGetProgramiv(program, GL_LINK_STATUS):
            raise RuntimeError(f"Erro ao linkar shader program: {glGetProgramInfoLog(program).decode()}")

        glDeleteShader(vs)
        glDeleteShader(fs)
        return program

    def _compile_shader(self, source: str, shader_type: int) -> int:
        shader = glCreateShader(shader_type)
        glShaderSource(shader, source)
        glCompileShader(shader)
        if not glGetShaderiv(shader, GL_COMPILE_STATUS):
            raise RuntimeError(f"Erro ao compilar shader: {glGetShaderInfoLog(shader).decode()}")
        return shader

    def _create_quad_buffers(self):
        # Primitiva geométrica: 2 triângulos formando um quadrado centrado na origem
        vertices = np.array([
            -0.5, -0.5,  0.0, 0.0,
             0.5, -0.5,  1.0, 0.0,
             0.5,  0.5,  1.0, 1.0,

            -0.5, -0.5,  0.0, 0.0,
             0.5,  0.5,  1.0, 1.0,
            -0.5,  0.5,  0.0, 1.0,
        ], dtype=np.float32)

        vao = glGenVertexArrays(1)
        vbo = glGenBuffers(1)

        glBindVertexArray(vao)
        glBindBuffer(GL_ARRAY_BUFFER, vbo)
        glBufferData(GL_ARRAY_BUFFER, vertices.nbytes, vertices, GL_STATIC_DRAW)

        stride = 4 * vertices.itemsize
        glVertexAttribPointer(0, 2, GL_FLOAT, GL_FALSE, stride, ctypes.c_void_p(0))
        glEnableVertexAttribArray(0)
        glVertexAttribPointer(1, 2, GL_FLOAT, GL_FALSE, stride, ctypes.c_void_p(2 * vertices.itemsize))
        glEnableVertexAttribArray(1)

        glBindBuffer(GL_ARRAY_BUFFER, 0)
        glBindVertexArray(0)
        return vao, vbo

    def load_texture(self, relative_path: str, fallback_color=(200, 200, 200, 255)) -> int:
        """Carrega uma textura PNG/JPG com Pillow."""
        full_path = os.path.join(BASE_DIR, relative_path)
        if os.path.exists(full_path):
            img = Image.open(full_path).convert("RGBA")
            img = img.transpose(Image.FLIP_TOP_BOTTOM)
        else:
            img = Image.new("RGBA", (64, 64), fallback_color)
            pixels = img.load()
            for i in range(64):
                pixels[i, 0] = pixels[i, 63] = pixels[0, i] = pixels[63, i] = (30, 30, 30, 255)

        img_data = np.array(img, dtype=np.uint8)
        tex_id = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, tex_id)

        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_REPEAT)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_NEAREST)

        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, img.width, img.height, 0, GL_RGBA, GL_UNSIGNED_BYTE, img_data)
        glBindTexture(GL_TEXTURE_2D, 0)
        return tex_id

    def draw_sprite(self, texture_id: int, x: float, y: float, width: float, height: float,
                    rotation_deg: float = 0.0, tint=(1.0, 1.0, 1.0)):
        """Aplica Translação, Rotação e Escala e desenha o objeto texturizado."""
        glUseProgram(self.shader_program)

        model = self.model_matrix(x, y, width, height, rotation_deg)
        self.set_mat4("u_model", model)
        self.set_vec3("u_colorTint", *tint)

        glActiveTexture(GL_TEXTURE0)
        glBindTexture(GL_TEXTURE_2D, texture_id)
        glUniform1i(glGetUniformLocation(self.shader_program, "u_texture"), 0)

        glBindVertexArray(self.vao)
        glDrawArrays(GL_TRIANGLES, 0, 6)
        glBindVertexArray(0)

    def set_camera(self, cam_x: float, cam_y: float):
        """Atualiza a matriz View centralizando a câmera 2D no alvo."""
        offset_x = (self.screen_width / 2.0) - cam_x
        offset_y = (self.screen_height / 2.0) - cam_y
        view = np.array([
            [1.0, 0.0, 0.0, offset_x],
            [0.0, 1.0, 0.0, offset_y],
            [0.0, 0.0, 1.0, 0.0],
            [0.0, 0.0, 0.0, 1.0]
        ], dtype=np.float32)
        glUseProgram(self.shader_program)
        self.set_mat4("u_view", view)

    @staticmethod
    def ortho_matrix(left, right, bottom, top, near, far):
        return np.array([
            [2.0 / (right - left), 0.0, 0.0, -(right + left) / (right - left)],
            [0.0, 2.0 / (top - bottom), 0.0, -(top + bottom) / (top - bottom)],
            [0.0, 0.0, -2.0 / (far - near), -(far + near) / (far - near)],
            [0.0, 0.0, 0.0, 1.0]
        ], dtype=np.float32)

    @staticmethod
    def model_matrix(x: float, y: float, sx: float, sy: float, angle_deg: float):
        rad = math.radians(angle_deg)
        c, s = math.cos(rad), math.sin(rad)
        return np.array([
            [sx * c, -sy * s, 0.0, x],
            [sx * s,  sy * c, 0.0, y],
            [0.0,     0.0,    1.0, 0.0],
            [0.0,     0.0,    0.0, 1.0]
        ], dtype=np.float32)

    def set_mat4(self, name: str, mat: np.ndarray):
        loc = glGetUniformLocation(self.shader_program, name)
        glUniformMatrix4fv(loc, 1, GL_TRUE, mat)

    def set_float(self, name: str, value: float):
        glUniform1f(glGetUniformLocation(self.shader_program, name), value)

    def set_vec2(self, name: str, x: float, y: float):
        glUniform2f(glGetUniformLocation(self.shader_program, name), x, y)

    def set_vec3(self, name: str, x: float, y: float, z: float):
        glUniform3f(glGetUniformLocation(self.shader_program, name), x, y, z)