# Módulo responsável pelo cenário, matriz das salas, esconderijos, portas falsas/certas e ocultação da próxima sala
import random

TILE_SIZE = 64.0

# Legenda da matriz (27 colunas x 21 linhas):
# '0' = Chão | '1' = Parede | 'H' = Esconderijo | 'D' = Porta de Entrada | 'F' = Porta Falsa
# '2' = Porta Certa Sala 1->2 | '3' = Porta Certa Sala 2->3 | '4' = Porta Sala 3->4 | 'E' = Final
RAW_MAP = [
    "111111111111111111111111111",  # Row 0
    "100000100000001000100000001",  # Row 1 (Sala 4 canto superior direito ampliado | Sala 3 norte)
    "1E0000100000001010101110101",  # Row 2 (Sala 4 extração 'E' à esq. e ala superior direita ampla)
    "111100111111001010000000101",  # Row 3 (Passagem para saída 'E' nas colunas 4 e 5)
    "100000000000001011111010101",  # Row 4 (Sala 4 câmara central)
    "100000000000004000001010101",  # Row 5 (Porta '4' conecta Sala 3 -> Sala 4)
    "100000H00000001111101010101",  # Row 6 (Sala 4 esconderijo 'H')
    "11111111110H001000100010101",  # Row 7 (Sala 4 esconderijo 'H' | Sala 3 ala oeste com lanterna)
    "100000000000001010111000101",  # Row 8 (Corredor inferior Sala 4 com Terminal Azul encostado em col=1)
    "1000000H0000001000000000001",  # Row 9 (Corredor de entrada da Sala 3)
    "11111111111111111F11311F111",  # Row 10 (3 portas Sala 2->3: só 1 é verdadeira)
    "111110010000001000000000001",  # Row 11 (Sala 1: Vigilância | Sala 2: Lasers com respiros)
    "11111001H000002000000000001",  # Row 12 (Esconderijo 'H' na Sala 1 | Porta 1 Sala 1->2)
    "111110000000001000000000001",  # Row 13
    "11111H011100H01000000000001",  # Row 14 (Esconderijos 'H' na Sala 1)
    "1111100H010000F000000000001",  # Row 15 (Esconderijo central 'H' | Porta 2 Sala 1->2)
    "111111000001111000000000001",  # Row 16 (Abertura entre Sala 0 e Sala 1)
    "100010000000001000000000001",  # Row 17 (Sala 0: Quadrado 3x3 interno de frente para 'D')
    "1000D000H00000F000000000001",  # Row 18 (Porta 'D' de entrada | Esconderijo 'H' | Porta 3)
    "100010000000001000000000001",  # Row 19 (Sala 0: Base do quadrado 3x3)
    "111111111111111111111111111",  # Row 20
]


class MapManager:
    def __init__(self, textures: dict):
        self.textures = textures
        self.rows = len(RAW_MAP)
        self.cols = len(RAW_MAP[0])
        self.grid = []
        self.touched_fake_door = False
        self.entered_complex = False
        self.reset()

    def reset(self):
        """Restaura o mapa, tranca as portas e sorteia qual das portas múltiplas é a certa."""
        self.grid = [list(row) for row in RAW_MAP]
        self.touched_fake_door = False
        self.entered_complex = False

        # Sorteia 1 porta verdadeira ('2') e 2 portas falsas ('F') entre Sala 1 e Sala 2
        doors_1_to_2 = [(14, 12), (14, 15), (14, 18)]
        real_1_to_2 = random.choice(doors_1_to_2)
        for c, r in doors_1_to_2:
            self.grid[r][c] = '2' if (c, r) == real_1_to_2 else 'F'

        # Sorteia 1 porta verdadeira ('3') e 2 portas falsas ('F') entre Sala 2 e Sala 3
        doors_2_to_3 = [(17, 10), (20, 10), (23, 10)]
        real_2_to_3 = random.choice(doors_2_to_3)
        for c, r in doors_2_to_3:
            self.grid[r][c] = '3' if (c, r) == real_2_to_3 else 'F'

    def tile_to_world(self, col: int, row: int) -> tuple[float, float]:
        """Converte índices (col, row) da matriz para coordenadas centrais no mundo OpenGL."""
        wx = col * TILE_SIZE + (TILE_SIZE / 2.0)
        wy = (self.rows - 1 - row) * TILE_SIZE + (TILE_SIZE / 2.0)
        return wx, wy

    def world_to_tile(self, wx: float, wy: float) -> tuple[int, int]:
        """Converte posição no mundo para índices (col, row) da matriz."""
        col = int(wx // TILE_SIZE)
        row = self.rows - 1 - int(wy // TILE_SIZE)
        return col, row

    def get_current_room(self, wx: float, wy: float) -> int:
        """Identifica em qual sala o agente está (0 = Entrada, 1..4 = Salas do complexo)."""
        col, row = self.world_to_tile(wx, wy)
        if col <= 4 and row >= 16:
            return 0  # Antecâmara inicial quadrada antes da porta de entrada
        if row >= 10 and col <= 14:
            return 1  # Sala 1: Área de Vigilância
        elif row >= 10 and col > 14:
            return 2  # Sala 2: Corredor de Segurança (Lasers)
        elif row < 10 and col > 14:
            return 3  # Sala 3: Setor Escuro
        else:
            return 4  # Sala 4: Núcleo do Complexo

    def is_hiding_spot(self, wx: float, wy: float) -> bool:
        """Retorna True se o ponto (wx, wy) estiver dentro de um espaço de esconderijo ('H')."""
        col, row = self.world_to_tile(wx, wy)
        if 0 <= row < self.rows and 0 <= col < self.cols:
            return self.grid[row][col] == 'H'
        return False

    def is_tile_visible(self, col: int, row: int, current_room: int) -> bool:
        """Oculta completamente as próximas salas até o jogador entrar nelas."""
        if current_room == 0:
            return (0 <= col <= 4) and (16 <= row <= 20)
        elif current_room == 1:
            return (4 <= col <= 14) and (10 <= row <= 20)
        elif current_room == 2:
            return (14 <= col <= 26) and (10 <= row <= 20)
        elif current_room == 3:
            return (14 <= col <= 26) and (0 <= row <= 10)
        elif current_room == 4:
            return (0 <= col <= 14) and (0 <= row <= 10)
        return False

    def is_in_dark_room(self, wx: float, wy: float) -> bool:
        """Retorna True na Sala 3 e na ala escura nordeste da Sala 4."""
        col, row = self.world_to_tile(wx, wy)
        room = self.get_current_room(wx, wy)
        if room == 3:
            return True
        if room == 4 and col >= 7 and row <= 2:
            return True
        return False

    def is_blocked_tile(self, col: int, row: int) -> bool:
        if row < 0 or row >= self.rows or col < 0 or col >= self.cols:
            return True
        return self.grid[row][col] in ('1', 'D', 'F', '2', '3', '4')

    def has_line_of_sight(self, x1: float, y1: float, x2: float, y2: float, extra_blocker_fn=None) -> bool:
        """Verifica se há visão direta sem paredes ou barreiras entre dois pontos."""
        steps = 14
        for i in range(1, steps):
            t = i / float(steps)
            sx = x1 + (x2 - x1) * t
            sy = y1 + (y2 - y1) * t
            c, r = self.world_to_tile(sx, sy)
            if self.is_blocked_tile(c, r):
                return False
            if extra_blocker_fn and extra_blocker_fn(sx, sy, 2.0):
                return False
        return True
    
    def is_entrance_safe_zone(self, wx: float, wy: float) -> bool:
        """Retorna True no espaço da porta de entrada da Sala 1 (tiles (4, 18) e (5, 18))."""
        col, row = self.world_to_tile(wx, wy)
        return (col in (4, 5)) and (row == 18)
    
    def check_wall_collision(self, x: float, y: float, half_size: float, keycards_collected: int, is_player: bool = True) -> bool:
        """Verifica colisão AABB contra paredes, porta de entrada, portas falsas e portas trancadas."""
        min_col = max(0, int((x - half_size) // TILE_SIZE))
        max_col = min(self.cols - 1, int((x + half_size) // TILE_SIZE))
        min_row = max(0, self.rows - 1 - int((y + half_size) // TILE_SIZE))
        max_row = min(self.rows - 1, self.rows - 1 - int((y - half_size) // TILE_SIZE))

        doors_to_open = []

        for r in range(min_row, max_row + 1):
            for c in range(min_col, max_col + 1):
                cell = self.grid[r][c]
                if cell == '1':
                    return True
                elif cell == 'D':
                    if is_player:
                        doors_to_open.append((c, r, 'D'))
                    else:
                        return True
                elif cell == 'F':
                    if is_player:
                        self.touched_fake_door = True
                    return True
                elif cell in ('2', '3', '4'):
                    if not is_player:
                        return True
                    required_cards = int(cell) - 1
                    if keycards_collected >= required_cards:
                        doors_to_open.append((c, r, cell))
                    else:
                        return True

        for c, r, cell in doors_to_open:
            self.grid[r][c] = '0'
            if cell == 'D':
                self.entered_complex = True

        return False

    def is_on_exit(self, x: float, y: float) -> bool:
        """Verifica se o jogador pisou na zona de extração ('E')."""
        col, row = self.world_to_tile(x, y)
        if 0 <= row < self.rows and 0 <= col < self.cols:
            return self.grid[row][col] == 'E'
        return False

    def is_dark_corner_tile(self, col: int, row: int) -> bool:
        """Identifica o corredor escuro nordeste da Sala 4 e sua passagem de entrada."""
        return ((7 <= col <= 13) and (1 <= row <= 2)) or (col in (12, 13) and row == 3)

    def draw(self, renderer, current_room: int, player_x: float = 0.0, player_y: float = 0.0, player_in_dark: bool = False):
        """Renderiza os blocos da sala atual; no canto escuro da Sala 4 aplica luz baixa local."""
        for r in range(self.rows):
            for c in range(self.cols):
                if not self.is_tile_visible(c, r, current_room):
                    continue

                wx, wy = self.tile_to_world(c, r)
                cell = self.grid[r][c]

                # Controle de iluminação exclusivo do corredor escuro da Sala 4 (sem apagar o resto da Sala 4)
                tile_tint = (1.0, 1.0, 1.0)
                if current_room == 4 and self.is_dark_corner_tile(c, r):
                    if not player_in_dark:
                        tile_tint = (0.02, 0.02, 0.03)  # Totalmente escuro visto de fora
                    else:
                        dist = ((wx - player_x) ** 2 + (wy - player_y) ** 2) ** 0.5
                        if dist <= 75.0:
                            tile_tint = (0.55, 0.58, 0.65)  # Luz baixa bem perto do agente
                        elif dist <= 125.0:
                            tile_tint = (0.18, 0.20, 0.24)  # Penumbra na borda
                        else:
                            tile_tint = (0.02, 0.02, 0.03)  # Escuro distante

                renderer.draw_sprite(self.textures["floor"], wx, wy, TILE_SIZE, TILE_SIZE, tint=tile_tint)

                if cell == '1':
                    renderer.draw_sprite(self.textures["wall"], wx, wy, TILE_SIZE, TILE_SIZE, tint=tile_tint)
                elif cell == 'H':
                    renderer.draw_sprite(
                        self.textures["shelter"],
                        wx,
                        wy,
                        TILE_SIZE * 0.96,
                        TILE_SIZE * 0.96,
                        tint=tile_tint,
                    )
                elif cell in ('D', 'F', '2', '3', '4'):
                    renderer.draw_sprite(self.textures["door"], wx, wy, TILE_SIZE, TILE_SIZE, tint=tile_tint)
                elif cell == 'E':
                    renderer.draw_sprite(self.textures["exit"], wx, wy, TILE_SIZE, TILE_SIZE, tint=tile_tint)