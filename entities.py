# Módulo de objetos gráficos e entidades com comportamentos distintos para cada sala
import math

class Player:
    def __init__(self, x: float, y: float):
        self.spawn_x = x
        self.spawn_y = y
        self.x = x
        self.y = y
        self.size = 44.0
        self.hitbox_half = 14.5
        self.speed = 240.0
        self.lives = 3
        self.keycards = 0
        self.handcuffs = 0  
        self.has_flashlight = False
        self.flashlight_on = False
        self.flashlight_battery = 100.0
        self.has_artifact = False
        self.invuln_timer = 0.0
        self.is_hidden = False

    def reset(self):
        """Restaura atributos iniciais do jogador."""
        self.x = self.spawn_x
        self.y = self.spawn_y
        self.lives = 3
        self.keycards = 0
        self.handcuffs = 0
        self.has_flashlight = False
        self.flashlight_on = False
        self.flashlight_battery = 100.0
        self.has_artifact = False
        self.invuln_timer = 0.0
        self.is_hidden = False

    def toggle_flashlight(self):
        """Liga ou desliga a lanterna para economizar bateria."""
        if self.has_flashlight and self.flashlight_battery > 0.0:
            self.flashlight_on = not self.flashlight_on

    def update(self, dt: float, dx: float, dy: float, map_manager, extra_blocker_fn=None):
        if self.invuln_timer > 0.0:
            self.invuln_timer = max(0.0, self.invuln_timer - dt)

        if self.has_flashlight and self.flashlight_on and map_manager.is_in_dark_room(self.x, self.y):
            self.flashlight_battery = max(0.0, self.flashlight_battery - 7.0 * dt)
            if self.flashlight_battery <= 0.0:
                self.flashlight_on = False

        if dx != 0.0 and dy != 0.0:
            inv = 1.0 / math.sqrt(2.0)
            dx *= inv
            dy *= inv

        next_x = self.x + dx * self.speed * dt
        blocked_x = map_manager.check_wall_collision(next_x, self.y, self.hitbox_half, self.keycards)
        if not blocked_x and extra_blocker_fn:
            blocked_x = extra_blocker_fn(next_x, self.y, self.hitbox_half)
        if not blocked_x:
            self.x = next_x

        next_y = self.y + dy * self.speed * dt
        blocked_y = map_manager.check_wall_collision(self.x, next_y, self.hitbox_half, self.keycards)
        if not blocked_y and extra_blocker_fn:
            blocked_y = extra_blocker_fn(self.x, next_y, self.hitbox_half)
        if not blocked_y:
            self.y = next_y

        self.is_hidden = map_manager.is_hiding_spot(self.x, self.y)

    def take_damage(self) -> bool:
        """Aplica dano com breve invulnerabilidade. Retorna True se as vidas zeraram."""
        if self.invuln_timer > 0.0:
            return False
        self.lives -= 1
        self.invuln_timer = 1.3
        return self.lives <= 0

    def draw(self, renderer, texture_id: int):
        if self.invuln_timer > 0.0 and int(self.invuln_timer * 14) % 2 == 0:
            tint = (1.0, 0.3, 0.3)
        elif self.is_hidden:
            tint = (0.40, 0.65, 0.95)
        else:
            tint = (1.0, 1.0, 1.0)
        renderer.draw_sprite(texture_id, self.x, self.y, self.size, self.size, tint=tint)


class TimedLaser:
    def __init__(self, x: float, y: float, length: float, angle_deg: float = 0.0,
                 angular_speed: float = 0.0, on_time: float = 1.6, off_time: float = 1.4,
                 phase: float = 0.0, move_offset: tuple[float, float] = (0.0, 0.0), move_speed: float = 0.0):
        self.base_x = x
        self.base_y = y
        self.x = x
        self.y = y
        self.length = length
        self.start_angle = angle_deg
        self.angle_deg = angle_deg
        self.angular_speed = angular_speed
        self.on_time = on_time
        self.off_time = off_time
        self.phase = phase
        self.move_offset = move_offset
        self.move_speed = move_speed
        self.is_active = True
        self.disabled = False

    def reset(self):
        self.x = self.base_x
        self.y = self.base_y
        self.angle_deg = self.start_angle
        self.is_active = True
        self.disabled = False

    def update(self, dt: float, elapsed_time: float, speed_mult: float = 1.0):
        if self.disabled:
            self.is_active = False
            return

        period = self.on_time + self.off_time
        if period > 0.0:
            cycle_pos = (elapsed_time + self.phase) % period
            self.is_active = cycle_pos < self.on_time

        if self.angular_speed != 0.0:
            self.angle_deg = (self.angle_deg + self.angular_speed * speed_mult * dt) % 360.0

        if self.move_speed != 0.0:
            wave = math.sin(elapsed_time * self.move_speed * speed_mult + self.phase)
            self.x = self.base_x + self.move_offset[0] * wave
            self.y = self.base_y + self.move_offset[1] * wave

    def is_point_blocked(self, px: float, py: float, radius: float) -> bool:
        if self.disabled or not self.is_active:
            return False
        rad = math.radians(self.angle_deg)
        dx = math.cos(rad) * (self.length / 2.0)
        dy = math.sin(rad) * (self.length / 2.0)
        x1, y1 = self.x - dx, self.y - dy
        x2, y2 = self.x + dx, self.y + dy
        seg_dx, seg_dy = x2 - x1, y2 - y1
        seg_len_sq = seg_dx * seg_dx + seg_dy * seg_dy
        if seg_len_sq == 0:
            return False
        t = ((px - x1) * seg_dx + (py - y1) * seg_dy) / seg_len_sq
        t = max(0.0, min(1.0, t))
        closest_x = x1 + t * seg_dx
        closest_y = y1 + t * seg_dy
        dist = math.hypot(px - closest_x, py - closest_y)
        return dist < (radius + 4.0)

    def collides_with(self, player) -> bool:
        return self.is_point_blocked(player.x, player.y, player.hitbox_half * 0.85)

    def draw(self, renderer, texture_id: int):
        if self.disabled:
            return
        if self.is_active:
            renderer.draw_sprite(texture_id, self.x, self.y, self.length, 15.0, rotation_deg=self.angle_deg, tint=(1.0, 1.0, 1.0))
        else:
            renderer.draw_sprite(texture_id, self.x, self.y, self.length, 4.0, rotation_deg=self.angle_deg, tint=(0.35, 0.15, 0.2))


class StealthGuard:
    def __init__(self, waypoints: list[tuple[float, float]], patrol_speed: float = 120.0,
                 chase_speed: float = 185.0, detect_radius: float = 165.0, room_id: int = 1):
        self.waypoints = waypoints
        self.x, self.y = waypoints[0]
        self.patrol_speed = patrol_speed
        self.chase_speed = chase_speed
        self.detect_radius = detect_radius
        self.room_id = room_id
        self.size = 44.0
        self.hitbox_half = 14.5
        self.wp_index = 1 if len(waypoints) > 1 else 0
        self.alerted = False
        self.lost_sight_timer = 0.0
        self.suspended = False
        self.arrested = False  
        self.emergency_boost = 1.0

    def reset(self):
        self.x, self.y = self.waypoints[0]
        self.wp_index = 1 if len(self.waypoints) > 1 else 0
        self.alerted = False
        self.lost_sight_timer = 0.0
        self.suspended = False
        self.arrested = False
        self.emergency_boost = 1.0

    def forget_player(self):
        self.alerted = False
        self.lost_sight_timer = 0.0

    def _can_move_to(self, nx: float, ny: float, map_manager, lasers: list[TimedLaser]) -> bool:
        if map_manager.check_wall_collision(nx, ny, self.hitbox_half, 0, is_player=False):
            return False
        if map_manager.is_hiding_spot(nx, ny) or map_manager.is_entrance_safe_zone(nx, ny):
            return False

        # Evita atravessar a linha de qualquer laser ativo (mesmo durante o intervalo apagado)
        for l in lasers:
            if l.disabled:
                continue
            was_active = l.is_active
            l.is_active = True
            blocked = l.is_point_blocked(nx, ny, self.hitbox_half + 10.0)
            l.is_active = was_active
            if blocked:
                return False
        return True

    def _move_avoiding_obstacles(self, vx: float, vy: float, speed: float, dt: float, map_manager, lasers: list[TimedLaser]):
        dist = math.hypot(vx, vy)
        if dist < 2.0:
            return
        ux, uy = vx / dist, vy / dist
        step = speed * dt
        candidate_dirs = [(ux, uy), (ux, 0.0), (0.0, uy), (-uy, ux), (uy, -ux)]
        for cx, cy in candidate_dirs:
            mag = math.hypot(cx, cy)
            if mag == 0.0: continue
            nx = self.x + (cx / mag) * step
            ny = self.y + (cy / mag) * step
            if self._can_move_to(nx, ny, map_manager, lasers):
                self.x = nx
                self.y = ny
                return

    def update(self, dt: float, player: Player, map_manager, lasers: list[TimedLaser] = None, force_chase: bool = False, extra_blocker_fn=None):
        if self.arrested:
            return  # Se foi preso pelas algemas, não se move nem detecta
            
        if lasers is None: lasers = []

        if self.suspended and not force_chase:
            self.forget_player()
            return

        in_same_room = map_manager.get_current_room(player.x, player.y) == self.room_id
        in_safe_zone = map_manager.is_entrance_safe_zone(player.x, player.y)

        if not in_same_room or player.is_hidden or in_safe_zone:
            self.forget_player()
        elif force_chase:
            self.alerted = True
        else:
            dist_to_player = math.hypot(player.x - self.x, player.y - self.y)
            can_see = (
                dist_to_player <= self.detect_radius
                and map_manager.has_line_of_sight(self.x, self.y, player.x, player.y, extra_blocker_fn=extra_blocker_fn)
            )
            if can_see:
                self.alerted = True
                self.lost_sight_timer = 2.2
            elif self.alerted:
                self.lost_sight_timer -= dt
                if self.lost_sight_timer <= 0.0:
                    self.forget_player()

        if self.alerted:
            spd = self.chase_speed * self.emergency_boost
            self._move_avoiding_obstacles(player.x - self.x, player.y - self.y, spd, dt, map_manager, lasers)
        else:
            tx, ty = self.waypoints[self.wp_index]
            vx, vy = tx - self.x, ty - self.y
            if math.hypot(vx, vy) < 6.0:
                self.wp_index = (self.wp_index + 1) % len(self.waypoints)
            else:
                self._move_avoiding_obstacles(vx, vy, self.patrol_speed, dt, map_manager, lasers)

    def collides_with(self, player: Player) -> bool:
        if self.suspended or player.is_hidden or self.arrested:
            return False
        return math.hypot(self.x - player.x, self.y - player.y) < 30.0

    def draw(self, renderer, texture_id: int):
        if self.arrested:
            tint = (0.25, 0.25, 0.35)  # Fica cinza escuro quando algemado
        elif self.suspended:
            tint = (0.35, 0.45, 0.55)
        elif self.alerted:
            tint = (1.0, 0.32, 0.32)
        else:
            tint = (1.0, 1.0, 1.0)
        renderer.draw_sprite(texture_id, self.x, self.y, self.size, self.size, tint=tint)


class PulsingSensor:
    def __init__(self, x: float, y: float, base_size: float = 52.0, phase: float = 0.0, hidden_in_dark: bool = False):
        self.x = x
        self.y = y
        self.base_size = base_size
        self.phase = phase
        self.hidden_in_dark = hidden_in_dark
        self.current_scale = 1.0
        self.disabled = False

    def reset(self):
        self.disabled = False

    def update(self, elapsed_time: float):
        if self.disabled: return
        self.current_scale = 0.90 + 0.32 * math.sin(elapsed_time * 3.6 + self.phase)

    def collides_with(self, player: Player) -> bool:
        if self.disabled or player.is_hidden: return False
        active_radius = (self.base_size * self.current_scale) * 0.40
        return math.hypot(self.x - player.x, self.y - player.y) < (active_radius + player.hitbox_half * 0.65)

    def draw(self, renderer, texture_id: int, player: Player = None, light_radius: float = 0.0):
        if self.disabled:
            renderer.draw_sprite(texture_id, self.x, self.y, self.base_size * 0.75, self.base_size * 0.75, tint=(0.25, 0.3, 0.35))
            return
        size = self.base_size * self.current_scale
        tint = (1.0, 1.0, 1.0)
        if self.hidden_in_dark and player is not None:
            dist = math.hypot(self.x - player.x, self.y - player.y)
            if dist > light_radius * 0.85:
                tint = (0.12, 0.12, 0.16)
        renderer.draw_sprite(texture_id, self.x, self.y, size, size, tint=tint)


class Collectible:
    def __init__(self, x: float, y: float, item_type: str):
        self.x = x
        self.y = y
        self.item_type = item_type
        self.collected = False
        self.bob_offset = 0.0

    def reset(self):
        self.collected = False

    def update(self, elapsed_time: float):
        self.bob_offset = math.sin(elapsed_time * 4.0) * 3.5

    def check_pickup(self, player: Player) -> bool:
        if self.collected: return False
        if math.hypot(self.x - player.x, self.y - player.y) < 32.0:
            self.collected = True
            return True
        return False

    def draw(self, renderer, textures: dict):
        if self.collected: return
        if self.item_type == "battery":
            renderer.draw_sprite(textures["flashlight"], self.x, self.y + self.bob_offset, 32.0, 32.0, tint=(0.35, 1.0, 0.55))
        elif self.item_type == "handcuffs":
            renderer.draw_sprite(textures["handcuffs"], self.x, self.y + self.bob_offset, 32.0, 32.0, tint=(1.0, 1.0, 1.0))
        else:
            renderer.draw_sprite(textures[self.item_type], self.x, self.y + self.bob_offset, 34.0, 34.0)


class EnigmaTerminal:
    def __init__(self, x: float, y: float, code: str, title: str, tint: tuple[float, float, float]):
        self.x = x
        self.y = y
        self.code = code
        self.title = title
        self.tint = tint
        self.activated = True

    def reset(self):
        self.activated = True

    def is_player_near(self, player: Player) -> bool:
        return math.hypot(self.x - player.x, self.y - player.y) < 44.0

    def draw(self, renderer, textures: dict):
        scale = 52.0 if self.activated else 48.0
        tex_id = textures["terminal_ok"] if self.activated else textures["terminal_error"]
        active_tint = self.tint if self.activated else (0.45, 0.45, 0.45)
        renderer.draw_sprite(tex_id, self.x, self.y, scale, scale, tint=active_tint)