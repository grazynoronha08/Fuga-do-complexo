# Arquivo principal: Loop GLFW, estados do jogo, câmera 2D, iluminação e mecânicas das 4 salas
import glfw
from OpenGL.GL import *
from renderer import Renderer2D
from map_manager import MapManager, TILE_SIZE
from entities import (
    Player,
    StealthGuard,
    TimedLaser,
    PulsingSensor,
    Collectible,
    EnigmaTerminal,
)
from ui import TitleHeaderWidget, CharacterCardWidget, PixelBanner

WINDOW_WIDTH = 960
WINDOW_HEIGHT = 640

STATE_MENU = 0
STATE_INTRO = 1
STATE_PLAYING = 2
STATE_VICTORY = 3
STATE_GAME_OVER = 4

GENDER_MAN = 0
GENDER_WOMAN = 1

EMERGENCY_DURATION = 25.0


def create_level_objects(map_mgr: MapManager):
    """Instancia os desafios específicos de cada uma das 4 salas."""
    sx, sy = map_mgr.tile_to_world(2, 18)
    player = Player(sx, sy)

    # 4 guardas na Sala 1 e 2 guardas na Sala 4
    guards = [
        StealthGuard([map_mgr.tile_to_world(10, 12), map_mgr.tile_to_world(10, 18)], patrol_speed=130.0, chase_speed=185.0, detect_radius=165.0, room_id=1),
        StealthGuard([map_mgr.tile_to_world(6, 13), map_mgr.tile_to_world(12, 13)], patrol_speed=125.0, chase_speed=185.0, detect_radius=160.0, room_id=1),
        StealthGuard([map_mgr.tile_to_world(6, 17), map_mgr.tile_to_world(12, 17)], patrol_speed=125.0, chase_speed=185.0, detect_radius=160.0, room_id=1),
        StealthGuard([map_mgr.tile_to_world(6, 11), map_mgr.tile_to_world(6, 19)], patrol_speed=120.0, chase_speed=180.0, detect_radius=155.0, room_id=1),
        # Guarda 5 (Sala 4 - Área escura)
        StealthGuard(
            [
                map_mgr.tile_to_world(9, 1),
                map_mgr.tile_to_world(13, 1),
                map_mgr.tile_to_world(13, 2),
                map_mgr.tile_to_world(8, 2),
            ],
            patrol_speed=120.0,
            chase_speed=180.0,
            detect_radius=155.0,
            room_id=4,
        ),
        # Guarda 6 (Sala 4 - Corredor sul)
        StealthGuard([map_mgr.tile_to_world(4, 8), map_mgr.tile_to_world(12, 8)], patrol_speed=115.0, chase_speed=185.0, detect_radius=145.0, room_id=4),
        # Guarda 7 (Sala 4 - Central)
        StealthGuard(
            [
                map_mgr.tile_to_world(7, 4),
                map_mgr.tile_to_world(12, 4),
                map_mgr.tile_to_world(12, 6),
                map_mgr.tile_to_world(7, 6),
            ],
            patrol_speed=120.0,
            chase_speed=185.0,
            detect_radius=155.0,
            room_id=4,
        ),
    ]

    safe_sala2_tiles = {(15, 11), (15, 12), (15, 13), (15, 15), (15, 18), (25, 11)}
    sala2_lasers = []
    laser_slot_count = 0
    for r in range(11, 20):
        for c in range(15, 26):
            if (c, r) in safe_sala2_tiles:
                continue
            laser_slot_count += 1
            if laser_slot_count % 4 == 0:
                continue
            wx, wy = map_mgr.tile_to_world(c, r)
            angle = 0.0 if (c + r) % 2 == 0 else 90.0
            phase = ((c * 0.55) + (r * 0.70)) % 3.2
            sala2_lasers.append(TimedLaser(wx, wy, length=48.0, angle_deg=angle, on_time=1.0, off_time=2.2, phase=phase))

    # Sala 4:
    # Laser vertical tampando os 2 tiles de passagem (row 8 e row 9) à frente do Terminal Azul
    pass_x, pass_y_top = map_mgr.tile_to_world(3, 8)
    _, pass_y_bot = map_mgr.tile_to_world(3, 9)
    sala4_lasers = [
        TimedLaser(
            pass_x,
            (pass_y_top + pass_y_bot) / 2.0,
            length=128.0,
            angle_deg=90.0,
            on_time=1.4,
            off_time=1.8,
            phase=0.0,
        ),
    ]

    # Laser alinhado exatamente na entrada da sala de saída final (colunas 4 e 5 na linha 3)
    exit_gate_x = 5.0 * TILE_SIZE
    _, exit_gate_y = map_mgr.tile_to_world(4, 3)
    emergency_exit_laser = TimedLaser(exit_gate_x, exit_gate_y, length=128.0, angle_deg=0.0, on_time=1.1, off_time=1.3, phase=0.0)
    emergency_exit_laser.disabled = True

    sala23_sensors = [
        PulsingSensor(*map_mgr.tile_to_world(15, 9), base_size=44.0, phase=0.4, hidden_in_dark=True),
        PulsingSensor(*map_mgr.tile_to_world(21, 6), base_size=44.0, phase=1.1, hidden_in_dark=True),
        PulsingSensor(*map_mgr.tile_to_world(20, 3), base_size=44.0, phase=2.0, hidden_in_dark=True),
        PulsingSensor(*map_mgr.tile_to_world(25, 3), base_size=44.0, phase=2.7, hidden_in_dark=True),
        PulsingSensor(*map_mgr.tile_to_world(15, 3), base_size=44.0, phase=3.4, hidden_in_dark=True),
    ]

    sala4_sensors = [
        PulsingSensor(*map_mgr.tile_to_world(11, 4), base_size=46.0, phase=0.5, hidden_in_dark=False),
        PulsingSensor(*map_mgr.tile_to_world(6, 5), base_size=46.0, phase=1.8, hidden_in_dark=False),
        PulsingSensor(*map_mgr.tile_to_world(11, 2), base_size=44.0, phase=2.4, hidden_in_dark=True),
    ]

    artifact_item = Collectible(*map_mgr.tile_to_world(2, 5), "artifact")
    collectibles = [
        Collectible(*map_mgr.tile_to_world(11, 15), "keycard"),
        Collectible(*map_mgr.tile_to_world(25, 17), "keycard"),
        Collectible(*map_mgr.tile_to_world(15, 7), "flashlight"),
        Collectible(*map_mgr.tile_to_world(19, 1), "battery"),
        Collectible(*map_mgr.tile_to_world(25, 1), "keycard"),
        Collectible(*map_mgr.tile_to_world(13, 3), "battery"),
        Collectible(*map_mgr.tile_to_world(17, 1), "handcuffs"),  # Algema do jogo (Sala 3)
        artifact_item,
    ]

    # Terminal Azul encostado na parede esquerda (col=1, row=8), com laser 2 quadrados à frente em (3, 8)
    terminals = [
        EnigmaTerminal(*map_mgr.tile_to_world(1, 8), "AZUL", "FIO AZUL", (0.25, 0.75, 1.0)),
        EnigmaTerminal(*map_mgr.tile_to_world(10, 5), "VERMELHO", "FIO VERM", (1.0, 0.32, 0.32)),
        EnigmaTerminal(*map_mgr.tile_to_world(7, 1), "VERDE", "FIO VERDE", (0.25, 1.0, 0.45)),
    ]

    vault_barrier = TimedLaser(*map_mgr.tile_to_world(4, 5), length=192.0, angle_deg=90.0, on_time=1.0, off_time=0.0)

    return (
        player,
        guards,
        sala2_lasers,
        sala4_lasers,
        emergency_exit_laser,
        sala23_sensors,
        sala4_sensors,
        collectibles,
        artifact_item,
        terminals, 
        vault_barrier,
    )


def main():
    if not glfw.init():
        raise RuntimeError("Falha ao inicializar GLFW.")

    glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, 3)
    glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, 3)
    glfw.window_hint(glfw.OPENGL_PROFILE, glfw.OPENGL_CORE_PROFILE)

    window = glfw.create_window(WINDOW_WIDTH, WINDOW_HEIGHT, "Fuga do Complexo - UFC Russas", None, None)    
    glfw.make_context_current(window)
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

    renderer = Renderer2D(WINDOW_WIDTH, WINDOW_HEIGHT)
    textures = {
        "floor": renderer.load_texture("textures/floor.png"),
        "wall": renderer.load_texture("textures/wall.png"),
        "door": renderer.load_texture("textures/door.png"),
        "exit": renderer.load_texture("textures/exit.png"),
        "agent_man": renderer.load_texture("textures/agent_man.png"),
        "agent_woman": renderer.load_texture("textures/agent_woman.png"),
        "guard": renderer.load_texture("textures/guard.png"),
        "laser": renderer.load_texture("textures/laser.png"),
        "sensor": renderer.load_texture("textures/sensor.png"),
        "keycard": renderer.load_texture("textures/keycard.png"),
        "flashlight": renderer.load_texture("textures/flashlight.png"),
        "artifact": renderer.load_texture("textures/item.png"),
        "shelter": renderer.load_texture("textures/Abrigo.png"),
        "handcuffs": renderer.load_texture("textures/algema.png"),
        "terminal_ok": renderer.load_texture("textures/terminal.png"),
        "terminal_error": renderer.load_texture("textures/Terminal erro.png"),
    }

    map_mgr = MapManager(textures)
    (
        player,
        guards,
        sala2_lasers,
        sala4_lasers,
        emergency_exit_laser,
        sala23_sensors,
        sala4_sensors,
        collectibles,
        artifact_item,
        terminals,
        vault_barrier,
    ) = create_level_objects(map_mgr)

    room_checkpoints = {
        0: map_mgr.tile_to_world(2, 18),
        1: map_mgr.tile_to_world(10, 18),
        2: map_mgr.tile_to_world(15, 12),
        3: map_mgr.tile_to_world(20, 9),
        4: map_mgr.tile_to_world(13, 5),
    }

    title_header = TitleHeaderWidget()
    card_man_selected = CharacterCardWidget("HOMEM", selected=True)
    card_man_unselected = CharacterCardWidget("HOMEM", selected=False)
    card_woman_selected = CharacterCardWidget("MULHER", selected=True)
    card_woman_unselected = CharacterCardWidget("MULHER", selected=False)

    banner_menu_hint = PixelBanner(920, 44, scale=3)
    banner_menu_hint.update_text("PRESSIONE ESPACO PARA INICIAR   <--> PARA ALTERNAR", text_color=(255, 255, 255, 255), bg_color=(0, 0, 0, 0))

    banner_intro = PixelBanner(880, 290, scale=2)
    banner_intro.update_text(
        "INFILTRACAO NO COMPLEXO\n\n"
        "OBJETIVO: INFILTRE-SE PELAS 4 SALAS, RECUPERE O ARTEFATO\n"
        "NO NUCLEO E ESCAPE PELA SAIDA VERDE.\n\n"
        "- COLETE CARTOES E ENCONTRE A PORTA VERDADEIRA\n"
        "- SALA 1: FUJA DOS GUARDAS\n"
        "- SALA 2: DESVIE DOS LASERS\n"
        "- SALA 3: PASSE PELO LABIRINTO ENCONTRE A LANTERNA E A ALGEMA\n"
        "- SALA 4: DESCONECTE OS 3 FIOS DOS TERMINAIS (E) PARA LIBERAR O COFRE\n"
        "PRESSIONE ESPACO PARA ENTRAR NA SALA DE ACESSO",
        text_color=(230, 245, 255, 255),
        bg_color=(12, 16, 24, 242),
        border_color=(100, 170, 240, 255),
    )

    banner_hud = PixelBanner(940, 38, scale=2)
    banner_subhud = PixelBanner(940, 34, scale=2)
    banner_end = PixelBanner(840, 145, scale=3)

    term_labels = []
    for t in terminals:
        lbl = PixelBanner(156, 26, scale=2)
        lbl.update_text(f"{t.title} (E)", text_color=(255, 255, 255, 255), bg_color=(15, 18, 25, 210))
        term_labels.append((t, lbl))

    game_state = STATE_MENU
    selected_gender = GENDER_MAN
    emergency_active = False
    emergency_timer = EMERGENCY_DURATION

    status_msg = "ATRAVESSE A PORTA DE ENTRADA PARA INVADIR O COMPLEXO"
    status_timer = 4.5
    prev_keys = {}

    def set_status(msg: str, duration: float = 3.0):
        nonlocal status_msg, status_timer
        status_msg = msg
        status_timer = duration

    def key_just_pressed(key):
        pressed = glfw.get_key(window, key) == glfw.PRESS
        was_pressed = prev_keys.get(key, False)
        prev_keys[key] = pressed
        return pressed and not was_pressed

    def start_emergency_protocol():
        nonlocal emergency_active, emergency_timer
        emergency_active = True
        emergency_timer = EMERGENCY_DURATION
        for l in sala4_lasers:
            l.disabled = False
        emergency_exit_laser.disabled = False
        for s in sala4_sensors:
            s.disabled = False
        for g in guards:
            if g.room_id == 4 and not g.arrested:
                g.suspended = False
                g.alerted = True
                g.emergency_boost = 1.22
        set_status("PROTOCOLO DE EMERGENCIA! 25S PARA ESCAPAR PELA SAIDA VERDE!", 5.0)

    def reset_emergency_on_timeout():
        nonlocal emergency_active, emergency_timer
        emergency_active = False
        emergency_timer = EMERGENCY_DURATION
        player.has_artifact = False
        artifact_item.collected = False
        player.x, player.y = room_checkpoints[4]
        for g in guards:
            if g.room_id == 4:
                estado_algema = g.arrested
                g.reset()
                g.arrested = estado_algema
                g.suspended = True

    def restart_game():
        nonlocal emergency_active, emergency_timer
        map_mgr.reset()
        player.reset()
        for g in guards:
            g.reset()
        for l in sala2_lasers + sala4_lasers:
            l.reset()
        emergency_exit_laser.reset()
        emergency_exit_laser.disabled = True
        for s in sala23_sensors + sala4_sensors:
            s.reset()
        for c in collectibles:
            c.reset()
        for t in terminals:
            t.reset()

        vault_barrier.reset()
        vault_barrier.disabled = False
        emergency_active = False
        emergency_timer = EMERGENCY_DURATION
        set_status("ATRAVESSE A PORTA DE ENTRADA PARA INVADIR O COMPLEXO", 4.5)

    def vault_blocker(nx: float, ny: float, half: float) -> bool:
        if not vault_barrier.disabled:
            if abs(nx - vault_barrier.x) < (half + 14.0) and abs(ny - vault_barrier.y) < (vault_barrier.length / 2.0):
                return True
        return False

    last_time = glfw.get_time()

    while not glfw.window_should_close(window):
        now = glfw.get_time()
        dt = min(now - last_time, 0.05)
        last_time = now
        glfw.poll_events()

        if game_state == STATE_MENU:
            if key_just_pressed(glfw.KEY_A) or key_just_pressed(glfw.KEY_LEFT):
                selected_gender = GENDER_MAN
            if key_just_pressed(glfw.KEY_D) or key_just_pressed(glfw.KEY_RIGHT):
                selected_gender = GENDER_WOMAN
            if key_just_pressed(glfw.KEY_SPACE) or key_just_pressed(glfw.KEY_ENTER):
                restart_game()
                game_state = STATE_INTRO

        elif game_state == STATE_INTRO:
            if key_just_pressed(glfw.KEY_SPACE) or key_just_pressed(glfw.KEY_ENTER):
                game_state = STATE_PLAYING

        elif game_state == STATE_PLAYING:
            if status_timer > 0.0:
                status_timer = max(0.0, status_timer - dt)

            if key_just_pressed(glfw.KEY_R):
                restart_game()

            if key_just_pressed(glfw.KEY_F):
                if player.has_flashlight:
                    player.toggle_flashlight()
                    estado_luz = "LIGADA" if player.flashlight_on else "DESLIGADA (ECONOMIA)"
                    set_status(f"LANTERNA {estado_luz}", 2.0)

            dx, dy = 0.0, 0.0
            if glfw.get_key(window, glfw.KEY_W) == glfw.PRESS or glfw.get_key(window, glfw.KEY_UP) == glfw.PRESS:
                dy += 1.0
            if glfw.get_key(window, glfw.KEY_S) == glfw.PRESS or glfw.get_key(window, glfw.KEY_DOWN) == glfw.PRESS:
                dy -= 1.0
            if glfw.get_key(window, glfw.KEY_A) == glfw.PRESS or glfw.get_key(window, glfw.KEY_LEFT) == glfw.PRESS:
                dx -= 1.0
            if glfw.get_key(window, glfw.KEY_D) == glfw.PRESS or glfw.get_key(window, glfw.KEY_RIGHT) == glfw.PRESS:
                dx += 1.0

            prev_room = map_mgr.get_current_room(player.x, player.y)
            was_hidden = player.is_hidden
            player.update(dt, dx, dy, map_mgr, extra_blocker_fn=vault_blocker)
            curr_room = map_mgr.get_current_room(player.x, player.y)

            if player.is_hidden and not was_hidden:
                set_status("ESCONDIDO NA SOMBRA! OS GUARDAS NAO PODEM TE VER", 2.5)
            
            if map_mgr.touched_fake_door:
                map_mgr.touched_fake_door = False
                if player.keycards >= curr_room:
                    set_status("PORTA FALSA! ESSA PORTA ESTA SELADA - TENTE OUTRA!", 2.5)

            if curr_room != prev_room:
                room_checkpoints[curr_room] = (player.x, player.y)
                for g in guards:
                    if g.room_id != curr_room:
                        g.forget_player()

                if curr_room == 1:
                    set_status("SALA 1: USE OS ESCONDERIJOS E PEGUE O CARTAO!", 4.5)
                elif curr_room == 2:
                    set_status("SALA 2: DESVIE DOS QUADRADOS DE LASER!", 4.0)
                elif curr_room == 3:
                    set_status("SALA 3: PROCURE A LANTERNA NO ESCURO E USE (F)!", 4.5)
                elif curr_room == 4:
                    set_status("NUCLEO: DESCONECTE OS FIOS (E) NOS 3 TERMINAIS!", 5.0)

            for l in sala2_lasers:
                l.update(dt, now)
                if curr_room == 2 and l.collides_with(player):
                    if player.take_damage():
                        game_state = STATE_GAME_OVER
                    else:
                        set_status("ATINGIDO PELO LASER! -1 VIDA", 2.5)

            s4_laser_speed = 1.35 if emergency_active else 1.0
            for l in sala4_lasers:
                l.update(dt, now, speed_mult=s4_laser_speed)
                if curr_room == 4 and l.collides_with(player):
                    if player.take_damage():
                        game_state = STATE_GAME_OVER
                    else:
                        set_status("LASER DO NUCLEO ATIVO! -1 VIDA", 2.5)

            emergency_exit_laser.update(dt, now, speed_mult=1.2)
            if curr_room == 4 and emergency_exit_laser.collides_with(player):
                if player.take_damage():
                    game_state = STATE_GAME_OVER
                else:
                    set_status("BARREIRA DE EMERGENCIA! -1 VIDA", 2.5)

            all_lasers = (
                sala2_lasers
                + sala4_lasers
                + ([emergency_exit_laser] if not emergency_exit_laser.disabled else [])
                + ([vault_barrier] if not vault_barrier.disabled else [])
            )

            for g in guards:
                if g.room_id != curr_room:
                    g.forget_player()
                    continue
                force_chase = emergency_active and (g.room_id == 4)
                g.update(dt, player, map_mgr, lasers=all_lasers, force_chase=force_chase, extra_blocker_fn=vault_blocker)
                if g.collides_with(player):
                    if curr_room == 4 and player.handcuffs > 0:
                        player.handcuffs -= 1
                        g.arrested = True
                        set_status("GUARDA ALGEMADO! ALGEMA UTILIZADA!", 4.0)
                    else:
                        if player.take_damage():
                            game_state = STATE_GAME_OVER
                        else:
                            set_status("CAPTURADO PELO GUARDA! -1 VIDA", 2.5)

            for s in sala23_sensors + sala4_sensors:
                s.update(now)
                if map_mgr.get_current_room(s.x, s.y) == curr_room and s.collides_with(player):
                    if player.take_damage():
                        game_state = STATE_GAME_OVER
                    else:
                        set_status("SENSOR DE VIGILANCIA ATIVADO! -1 VIDA", 2.5)

            for c in collectibles:
                c.update(now)
                if c.check_pickup(player):
                    if c.item_type == "keycard":
                        player.keycards += 1
                        set_status(f"CARTAO COLETADO ({player.keycards}/3)! TESTE AS PORTAS!", 3.0)
                    elif c.item_type == "flashlight":
                        player.has_flashlight = True
                        player.flashlight_on = True
                        set_status("LANTERNA OBTIDA! PRESSIONE (F) PARA LIGAR/DESLIGAR", 3.5)
                    elif c.item_type == "battery":
                        player.flashlight_battery = min(100.0, player.flashlight_battery + 50.0)
                        set_status("BATERIA EXTRA COLETADA (+50%)!", 2.5)
                    elif c.item_type == "handcuffs":
                        player.handcuffs += 1
                        set_status("ALGEMA COLETADA (1/1)! GUARDE PARA A SALA 4!", 3.5)
                    elif c.item_type == "artifact":
                        player.has_artifact = True
                        start_emergency_protocol()

            # DESCONECTAR TERMINAIS
            if key_just_pressed(glfw.KEY_E) and curr_room == 4:
                for t in terminals:
                    if t.is_player_near(player) and t.activated:
                        t.activated = False
                        if t.code == "AZUL":
                            set_status("FIO AZUL DESCONECTADO DA SEGURANCA!", 3.5)
                        elif t.code == "VERMELHO":
                            set_status("FIO VERMELHO DESCONECTADO DA SEGURANCA!", 3.5)
                        elif t.code == "VERDE":
                            set_status("FIO VERDE DESCONECTADO DA SEGURANCA!", 3.5)

                        if all(not term.activated for term in terminals):
                            vault_barrier.disabled = True
                            set_status("TODOS OS FIOS DESCONECTADOS! O COFRE ESTA ABERTO!", 5.0)
                        break

            if emergency_active:
                emergency_timer = max(0.0, emergency_timer - dt)
                if emergency_timer <= 0.0:
                    if player.take_damage():
                        game_state = STATE_GAME_OVER
                    else:
                        set_status("TEMPO ESGOTADO! -1 VIDA E RETORNO A PORTA", 4.0)
                        reset_emergency_on_timeout()

            all_terminals_done = all(not t.activated for t in terminals)
            if player.keycards >= 3 and all_terminals_done and player.has_artifact and map_mgr.is_on_exit(player.x, player.y):
                game_state = STATE_VICTORY

        elif game_state in (STATE_VICTORY, STATE_GAME_OVER):
            if key_just_pressed(glfw.KEY_SPACE) or key_just_pressed(glfw.KEY_ENTER) or key_just_pressed(glfw.KEY_R):
                restart_game()
                game_state = STATE_MENU

        glClearColor(0.06, 0.07, 0.09, 1.0)
        glClear(GL_COLOR_BUFFER_BIT)

        if game_state == STATE_MENU:
            renderer.set_camera(WINDOW_WIDTH / 2.0, WINDOW_HEIGHT / 2.0)
            glUseProgram(renderer.shader_program)
            renderer.set_float("u_ambientLight", 1.0)
            renderer.set_float("u_lightRadius", 0.0)

            for r in range(10):
                for c in range(15):
                    renderer.draw_sprite(textures["wall"], c * 64 + 32, r * 64 + 32, 64, 64, tint=(0.55, 0.6, 0.7))

            title_header.draw(renderer, WINDOW_WIDTH / 2.0, 520.0)

            man_card = card_man_selected if selected_gender == GENDER_MAN else card_man_unselected
            man_card.draw(renderer, 330.0, 265.0)
            renderer.draw_sprite(textures["agent_man"], 330.0, 298.0, 128.0, 128.0)

            woman_card = card_woman_selected if selected_gender == GENDER_WOMAN else card_woman_unselected
            woman_card.draw(renderer, 630.0, 265.0)
            renderer.draw_sprite(textures["agent_woman"], 630.0, 298.0, 128.0, 128.0)

            banner_menu_hint.draw(renderer, WINDOW_WIDTH / 2.0, 62.0)

        else:
            renderer.set_camera(player.x, player.y)
            curr_room = map_mgr.get_current_room(player.x, player.y)
            glUseProgram(renderer.shader_program)
            renderer.set_vec2("u_lightPos", player.x, player.y)

            in_dark_s3 = (curr_room == 3)
            in_dark_s4 = (curr_room == 4) and map_mgr.is_in_dark_room(player.x, player.y)

            active_light_radius = 0.0
            if in_dark_s3:
                renderer.set_float("u_ambientLight", 0.03)
                if player.has_flashlight and player.flashlight_on and player.flashlight_battery > 0.0:
                    active_light_radius = 155.0
                else:
                    active_light_radius = 46.0
                renderer.set_float("u_lightRadius", active_light_radius)
            else:
                # Sala 4 mantém a sala principal iluminada e escurece apenas o canto superior direito
                renderer.set_float("u_ambientLight", 1.0)
                renderer.set_float("u_lightRadius", 0.0)
                if in_dark_s4:
                    if player.has_flashlight and player.flashlight_on and player.flashlight_battery > 0.0:
                        active_light_radius = 155.0  # Lanterna ligada: enxerga o corredor
                    else:
                        active_light_radius = 28.0   # Lanterna desligada: quase sem visão (só o próprio pé)

            map_mgr.draw(renderer, curr_room, player_x=player.x, player_y=player.y, player_in_dark=in_dark_s4)

            def is_hidden_in_s4_corner(wx: float, wy: float) -> bool:
                if curr_room != 4:
                    return False
                c, r = map_mgr.world_to_tile(wx, wy)
                if not map_mgr.is_dark_corner_tile(c, r):
                    return False
                # Se estiver fora do corredor escuro, esconde tudo lá dentro
                if not in_dark_s4:
                    return True
                # Se estiver dentro do corredor escuro, só revela o que alcançar pela luz baixa
                dist = ((wx - player.x) ** 2 + (wy - player.y) ** 2) ** 0.5
                return dist > active_light_radius

            for s in sala23_sensors + sala4_sensors:
                if map_mgr.get_current_room(s.x, s.y) == curr_room and not is_hidden_in_s4_corner(s.x, s.y):
                    s.draw(renderer, textures["sensor"], player=player, light_radius=active_light_radius)

            if curr_room == 4:
                for t, lbl in term_labels:
                    if not is_hidden_in_s4_corner(t.x, t.y):
                        t.draw(renderer, textures)
                        lbl.draw(renderer, t.x, t.y + 34.0)

            for c in collectibles:
                if map_mgr.get_current_room(c.x, c.y) == curr_room and not is_hidden_in_s4_corner(c.x, c.y):
                    c.draw(renderer, textures)

            if curr_room == 2:
                for l in sala2_lasers:
                    l.draw(renderer, textures["laser"])
            elif curr_room == 4:
                for l in sala4_lasers:
                    l.draw(renderer, textures["laser"])
                emergency_exit_laser.draw(renderer, textures["laser"])
                vault_barrier.draw(renderer, textures["laser"])

            for g in guards:
                if g.room_id == curr_room and not is_hidden_in_s4_corner(g.x, g.y):
                    g.draw(renderer, textures["guard"])

            active_agent_tex = textures["agent_man"] if selected_gender == GENDER_MAN else textures["agent_woman"]
            player.draw(renderer, active_agent_tex)

            renderer.set_camera(WINDOW_WIDTH / 2.0, WINDOW_HEIGHT / 2.0)
            glUseProgram(renderer.shader_program)
            renderer.set_float("u_ambientLight", 1.0)
            renderer.set_float("u_lightRadius", 0.0)

            if game_state == STATE_INTRO:
                banner_intro.draw(renderer, WINDOW_WIDTH / 2.0, WINDOW_HEIGHT / 2.0)
            else:
                sala_txt = "ENTRADA" if curr_room == 0 else f"{curr_room}/4"
                if not player.has_flashlight:
                    flash_txt = "NAO"
                else:
                    flash_txt = f"{'ON' if player.flashlight_on else 'OFF'}({int(player.flashlight_battery)}%)"
                art_txt = f" | ARTEFATO:{'SIM' if player.has_artifact else 'NAO'}" if curr_room == 4 else ""

                hud_str = f"SALA:{sala_txt} | VIDAS:{player.lives} | ALGEMA:{player.handcuffs}/1 | CARTOES:{player.keycards}/3 | LUZ:{flash_txt}{art_txt}"

                banner_hud.update_text(hud_str, border_color=(90, 140, 200, 255))
                banner_hud.draw(renderer, WINDOW_WIDTH / 2.0, WINDOW_HEIGHT - 22.0)

                if emergency_active:
                    em_str = f"EMERGENCIA: {emergency_timer:.1f}s  -  CORRA PARA A SAIDA VERDE!"
                    banner_subhud.update_text(em_str, text_color=(255, 95, 95, 255), border_color=(255, 65, 65, 255))
                    banner_subhud.draw(renderer, WINDOW_WIDTH / 2.0, 22.0)
                elif curr_room == 4 and not vault_barrier.disabled:
                    t_count = sum(1 for t in terminals if not t.activated)
                    sub_str = f"DESCONECTE OS FIOS ({t_count}/3) USE (E) PARA LIBERAR O COFRE"
                    banner_subhud.update_text(sub_str, text_color=(255, 230, 110, 255), border_color=(200, 170, 60, 255))
                    banner_subhud.draw(renderer, WINDOW_WIDTH / 2.0, 22.0)
                elif status_timer > 0.0:
                    banner_subhud.update_text(status_msg, text_color=(230, 245, 255, 255), border_color=(80, 130, 190, 255))
                    banner_subhud.draw(renderer, WINDOW_WIDTH / 2.0, 22.0)

                if game_state == STATE_VICTORY:
                    banner_end.update_text(
                        "MISSAO CONCLUIDA! VOCE ESCAPOU DO NUCLEO!\nPRESSIONE ESPACO PARA VOLTAR AO MENU",
                        text_color=(110, 255, 150, 255),
                        border_color=(110, 255, 150, 255),
                    )
                    banner_end.draw(renderer, WINDOW_WIDTH / 2.0, WINDOW_HEIGHT / 2.0)
                elif game_state == STATE_GAME_OVER:
                    banner_end.update_text(
                        "MISSAO FRACASSADA! VOCE FOI CAPTURADO!\nPRESSIONE ESPACO PARA VOLTAR AO MENU",
                        text_color=(255, 95, 95, 255),
                        border_color=(255, 95, 95, 255),
                    )
                    banner_end.draw(renderer, WINDOW_WIDTH / 2.0, WINDOW_HEIGHT / 2.0)

        glfw.swap_buffers(window)

    glfw.terminate()


if __name__ == "__main__":
    main() 