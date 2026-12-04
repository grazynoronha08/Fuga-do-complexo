# Módulo de interface em Pixel Art nítida para Tela Inicial, HUD e alertas
import numpy as np
from OpenGL.GL import *
from PIL import Image, ImageDraw

PIXEL_FONT_5X7 = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01111", "10000", "10000", "10000", "10000", "10000", "01111"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01111", "10000", "10000", "10111", "10001", "10001", "01111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "J": ["00111", "00010", "00010", "00010", "10010", "10010", "01100"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "0": ["01110", "10011", "10101", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["01110", "10000", "10000", "11110", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00001", "01110"],
    "-": ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
    ":": ["00000", "00100", "00100", "00000", "00100", "00100", "00000"],
    "/": ["00001", "00010", "00010", "00100", "01000", "01000", "10000"],
    "|": ["00100", "00100", "00100", "00100", "00100", "00100", "00100"],
    "<": ["00010", "00100", "01000", "10000", "01000", "00100", "00010"],
    ">": ["01000", "00100", "00010", "00001", "00010", "00100", "01000"],
    "!": ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    ".": ["00000", "00000", "00000", "00000", "00000", "00100", "00100"],
    ",": ["00000", "00000", "00000", "00000", "00100", "00100", "01000"],
    "(": ["00010", "00100", "01000", "01000", "01000", "00100", "00010"],
    ")": ["01000", "00100", "00010", "00010", "00010", "00100", "01000"],
    "%": ["11001", "11010", "00100", "00100", "01011", "10011", "00000"],
    " ": ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
    "+": ["00000", "00100", "00100", "11111", "00100", "00100", "00000"],
}

ACCENT_MAP = {
    "Ã": ("A", "tilde"),
    "Á": ("A", "acute"),
    "À": ("A", "acute"),
    "Â": ("A", "tilde"),
    "É": ("E", "acute"),
    "Ê": ("E", "tilde"),
    "Í": ("I", "acute"),
    "Ó": ("O", "acute"),
    "Õ": ("O", "tilde"),
    "Ô": ("O", "tilde"),
    "Ú": ("U", "acute"),
    "Ç": ("C", "cedilla"),
}


def draw_pixel_text(img: Image.Image, text: str, center_x: int, top_y: int, scale: int = 3,
                    fill=(255, 255, 255, 255), shadow=(12, 14, 18, 255),
                    outline=None, bottom_shade=None):
    """Desenha texto em pixel art nítida diretamente na imagem Pillow."""
    text = text.upper()
    char_w = 5 * scale
    spacing = 1 * scale
    total_w = len(text) * (char_w + spacing) - spacing if text else 0
    start_x = center_x - total_w // 2
    px = img.load()
    max_w, max_h = img.size

    def plot_block(bx, by, color):
        for dy in range(scale):
            for dx in range(scale):
                xx, yy = bx + dx, by + dy
                if 0 <= xx < max_w and 0 <= yy < max_h:
                    px[xx, yy] = color

    active_blocks = []
    for idx, raw_ch in enumerate(text):
        accent = None
        ch = raw_ch
        if raw_ch in ACCENT_MAP:
            ch, accent = ACCENT_MAP[raw_ch]
        glyph = PIXEL_FONT_5X7.get(ch, PIXEL_FONT_5X7[" "])
        gx = start_x + idx * (char_w + spacing)

        for r in range(7):
            for c in range(5):
                if glyph[r][c] == "1":
                    active_blocks.append((gx + c * scale, top_y + r * scale, r))

        if accent == "tilde":
            for c, r_off in [(1, -2), (2, -3), (3, -2)]:
                active_blocks.append((gx + c * scale, top_y + r_off * scale, -1))
        elif accent == "acute":
            for c, r_off in [(3, -3), (2, -2)]:
                active_blocks.append((gx + c * scale, top_y + r_off * scale, -1))
        elif accent == "cedilla":
            for c, r_off in [(2, 7), (1, 8)]:
                active_blocks.append((gx + c * scale, top_y + r_off * scale, 7))

    if shadow:
        off = max(2, scale // 2)
        for bx, by, _ in active_blocks:
            plot_block(bx + off, by + off, shadow)

    if outline:
        o_off = max(2, scale // 2)
        for bx, by, _ in active_blocks:
            for oy in (-o_off, 0, o_off):
                for ox in (-o_off, 0, o_off):
                    if ox != 0 or oy != 0:
                        plot_block(bx + ox, by + oy, outline)

    for bx, by, row_idx in active_blocks:
        c = bottom_shade if (bottom_shade and row_idx >= 4) else fill
        plot_block(bx, by, c)


def _upload_nearest_texture(tex_id: int, img: Image.Image):
    img_flipped = img.transpose(Image.FLIP_TOP_BOTTOM)
    data = np.array(img_flipped, dtype=np.uint8)
    glBindTexture(GL_TEXTURE_2D, tex_id)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_NEAREST)
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, img.width, img.height, 0, GL_RGBA, GL_UNSIGNED_BYTE, data)
    glBindTexture(GL_TEXTURE_2D, 0)


class TitleHeaderWidget:
    """Cabeçalho da Tela Inicial em estilo pixel art arcade."""
    def __init__(self):
        self.width = 920
        self.height = 220
        self.tex_id = glGenTextures(1)
        self._build()

    def _build(self):
        img = Image.new("RGBA", (self.width, self.height), (0, 0, 0, 0))
        draw_pixel_text(img, "UFC - CAMPUS DE RUSSAS | COMPUTAÇÃO GRÁFICA", 460, 14, scale=2,
                        fill=(245, 248, 255, 255), shadow=(10, 12, 16, 255))

        draw_pixel_text(img, "FUGA DO COMPLEXO", 460, 52, scale=9,
                        fill=(224, 38, 46, 255),
                        bottom_shade=(182, 24, 32, 255),
                        outline=(255, 255, 255, 255),
                        shadow=(10, 12, 16, 255))

        draw_pixel_text(img, "ESCOLHA SEU AGENTE", 460, 174, scale=4,
                        fill=(255, 255, 255, 255), shadow=(10, 12, 16, 255))

        _upload_nearest_texture(self.tex_id, img)

    def draw(self, renderer, x: float, y: float):
        renderer.draw_sprite(self.tex_id, x, y, float(self.width), float(self.height))


class CharacterCardWidget:
    """Moldura de seleção com cantos dourados e badge HOMEM/MULHER."""
    def __init__(self, label: str, selected: bool):
        self.width = 230
        self.height = 260
        self.tex_id = glGenTextures(1)
        self._build(label, selected)

    def _build(self, label: str, selected: bool):
        img = Image.new("RGBA", (self.width, self.height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        x0, y0, x1, y1 = 35, 12, 195, 182
        if selected:
            draw.rectangle([x0, y0, x1, y1], fill=(58, 56, 36, 175), outline=(140, 125, 55, 255), width=2)
            gold = (248, 212, 48, 255)
            dark = (15, 16, 20, 255)
            b_len = 24
            thick = 6
            corners = [
                (x0 - 4, y0 - 4, 1, 1),
                (x1 + 4, y0 - 4, -1, 1),
                (x0 - 4, y1 + 4, 1, -1),
                (x1 + 4, y1 + 4, -1, -1),
            ]
            for cx, cy, sx, sy in corners:
                hx0, hx1 = sorted([cx, cx + sx * b_len])
                hy0, hy1 = sorted([cy, cy + sy * thick])
                vx0, vx1 = sorted([cx, cx + sx * thick])
                vy0, vy1 = sorted([cy, cy + sy * b_len])
                draw.rectangle([hx0 - 1, hy0 - 1, hx1 + 1, hy1 + 1], fill=dark)
                draw.rectangle([vx0 - 1, vy0 - 1, vx1 + 1, vy1 + 1], fill=dark)
                draw.rectangle([hx0, hy0, hx1, hy1], fill=gold)
                draw.rectangle([vx0, vy0, vx1, vy1], fill=gold)

            mid_y = (y0 + y1) // 2
            draw.polygon([(x0 - 18, mid_y), (x0 - 8, mid_y - 9), (x0 - 8, mid_y + 9)], fill=gold, outline=dark)
            draw.polygon([(x1 + 18, mid_y), (x1 + 8, mid_y - 9), (x1 + 8, mid_y + 9)], fill=gold, outline=dark)
        else:
            draw.rectangle([x0, y0, x1, y1], fill=(28, 34, 46, 165), outline=(225, 232, 245, 255), width=3)

        bx0, by0, bx1, by1 = 42, 198, 188, 244
        border_col = (248, 212, 48, 255) if selected else (235, 240, 248, 255)
        draw.rectangle([bx0 - 2, by0 - 2, bx1 + 2, by1 + 2], fill=(14, 16, 22, 255))
        draw.rectangle([bx0, by0, bx1, by1], fill=(26, 30, 38, 245), outline=border_col, width=3)
        draw_pixel_text(img, label, self.width // 2, by0 + 13, scale=3,
                        fill=(255, 255, 255, 255), shadow=(10, 12, 16, 255))

        _upload_nearest_texture(self.tex_id, img)

    def draw(self, renderer, x: float, y: float):
        renderer.draw_sprite(self.tex_id, x, y, float(self.width), float(self.height))


class PixelBanner:
    """Banner com fonte pixelada para HUD, rótulos do enigma e telas finais."""
    def __init__(self, width: int, height: int, scale: int = 2):
        self.width = width
        self.height = height
        self.scale = scale
        self.current_text = None
        self.tex_id = glGenTextures(1)

    def update_text(self, text: str, text_color=(255, 255, 255, 255),
                    bg_color=(14, 17, 24, 215), border_color=None):
        if text == self.current_text:
            return
        self.current_text = text

        img = Image.new("RGBA", (self.width, self.height), bg_color)
        draw = ImageDraw.Draw(img)
        if border_color:
            draw.rectangle([1, 1, self.width - 2, self.height - 2], outline=border_color, width=2)

        lines = text.split("\n")
        line_h = 7 * self.scale
        gap = 5 * self.scale
        total_h = len(lines) * line_h + (len(lines) - 1) * gap
        start_y = (self.height - total_h) // 2

        for idx, line in enumerate(lines):
            ly = start_y + idx * (line_h + gap)
            draw_pixel_text(img, line, self.width // 2, ly, scale=self.scale,
                            fill=text_color, shadow=(10, 12, 16, 255))

        _upload_nearest_texture(self.tex_id, img)

    def draw(self, renderer, x: float, y: float):
        renderer.draw_sprite(self.tex_id, x, y, float(self.width), float(self.height))