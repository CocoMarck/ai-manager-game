import pygame

from core.physics.person_physics_stats import PersonPhysicsStats
from core.physics.physics import Physics
from entities.animation_2d import Animation2D
from entities.collider_2d import Collider2D
from entities.death_person import DeathPerson
from entities.gravity_2d import Gravity2D
from helpers.animation import Animation
from controllers.animation_controller import AnimationController
from helpers.frame.person_frame import PersonFrame
from helpers.frame.person_states import PersonStates
from helpers.input_map import InputMap
from settings import (
    COLOR_ENEMY,
    GRAVITY,
    INVULN_TIME,
    KNOCKBACK_X,
    KNOCKBACK_Y,
    MAX_FALL_SPEED,
    PLAYER_ACCEL_AIR,
    PLAYER_ACCEL_GROUND,
    PLAYER_AIR_FRICTION,
    PLAYER_FRICTION,
    PLAYER_JUMP_FORCE,
    PLAYER_MAX_HP,
    PLAYER_SPEED,
    RESPAWN_DELAY,
    STEP_INTERVAL,
    TILE_SIZE,
)
from z_unordered.sound_manager import sound_manager


class Person(Gravity2D):
    """Personaje base con movimiento, dano y spawn."""

    def __init__(self, x, y, width=28, height=44, color=COLOR_ENEMY, speed=PLAYER_SPEED, max_hp=PLAYER_MAX_HP, weight=1.0):
        super().__init__(x, y, width, height, color, weight=weight)
        self.collider = Collider2D(position=(x, y), size=(width, height), solid=False, parent=self)
        self.bind_collider(self.collider)
        self.base_width = width
        self.base_height = height
        self.color = color
        self.sprite_path = None
        self._base_image = self.image.copy()
        self._max_hp = max_hp
        self.hp = max_hp
        self._spawned_hp = max_hp
        self._spawned_xy = (x, y)
        self.physics_stats = PersonPhysicsStats(
            gravity=GRAVITY,
            max_fall_speed=MAX_FALL_SPEED,
            weight=weight,
            tile_size=TILE_SIZE,
            speed=speed,
            accel_ground=PLAYER_ACCEL_GROUND,
            accel_air=PLAYER_ACCEL_AIR,
            friction=PLAYER_FRICTION,
            air_friction=PLAYER_AIR_FRICTION,
            jump_force=PLAYER_JUMP_FORCE,
            width=width,
            height=height,
        )
        self.speed = speed
        self.accel_ground = PLAYER_ACCEL_GROUND
        self.accel_air = PLAYER_ACCEL_AIR
        self.friction = PLAYER_FRICTION
        self.air_friction = PLAYER_AIR_FRICTION
        self.jump_force = PLAYER_JUMP_FORCE
        self.contact_damage = 10
        self.facing = 1

        self._move_left = False
        self._move_right = False
        self._move_down = False
        self._move_up = False
        self._walk = False
        self._jump = False
        self._grab = False

        self.controller = None
        self._last_frame = None
        self.invuln_timer = 0.0
        self.knockback_timer = 0.0
        self.knockout_timer = 0.0
        self.dead = False
        self.grabbed_item = None
        self.grabbed_person = None
        self._grab_pressed = False
        self.limits = None
        self.is_crouching = False
        self.states = PersonStates()
        self.audio_stack = None
        self.visual = None
        self._step_distance = 0.0
        self.step_interval = STEP_INTERVAL
        self._respawn_delay = RESPAWN_DELAY
        self._respawn_timer = 0.0
        self._pending_respawn = False
        self._setup_animations()

    def load_sprite(self, path):
        # Carga sprite PNG si existe; si no, mantiene figura nativa.
        self.sprite_path = str(path)
        image = pygame.image.load(self.sprite_path)
        if pygame.display.get_surface() is not None:
            image = image.convert_alpha()
        self._base_image = pygame.transform.smoothscale(image, (self.base_width, self.base_height))
        self._setup_animations()
        self._refresh_image(0.0)

    def bind_audio(self, sound_manager):
        # Crea pila de audio 2D para este personaje.
        if hasattr(sound_manager, "create_audio_stack"):
            self.audio_stack = sound_manager.create_audio_stack(source=self)
        else:
            self.audio_stack = None

    def play_sound(self, name, volume=0.7):
        # Reproduce SFX espacial por entidad.
        if self.audio_stack is not None:
            audio = self.audio_stack.get(name)
            if audio is None and hasattr(sound_manager, "resolve_sound_name"):
                audio = self.audio_stack.get(sound_manager.resolve_sound_name(name))
            if audio is not None:
                audio.base_volume = volume
                audio.set_source(self)
                audio.play()
                return
        sound_manager.play(name, volume=volume, source=self)

    def _make_anim_frames(self, base, mode="idle", count=4):
        # Genera frames simples por transformacion (opcion 2) para evitar assets extra.
        frames = []
        width, height = base.get_size()
        for i in range(max(1, count)):
            frame = base.copy()
            if mode == "moving":
                angle = -6 if (i % 2 == 0) else 6
                frame = pygame.transform.rotate(base, angle)
            elif mode == "walk":
                angle = -3 if (i % 2 == 0) else 3
                frame = pygame.transform.rotate(base, angle)
            elif mode in ("jumping", "raising"):
                frame = pygame.transform.scale(base, (max(1, width - 2), min(height + 2, height + 4)))
            elif mode == "falling":
                frame = pygame.transform.scale(base, (min(width + 2, width + 4), max(1, height - 2)))
            elif mode in ("taking_damage", "air_taking_damage", "knockout"):
                frame = base.copy()
                tint = pygame.Surface(frame.get_size(), pygame.SRCALPHA)
                tint.fill((255, 80, 80, 55) if mode != "knockout" else (120, 120, 140, 70))
                frame.blit(tint, (0, 0), special_flags=pygame.BLEND_RGBA_ADD)
                if i % 2 == 0:
                    frame = pygame.transform.rotate(frame, -4)
            elif mode in ("attack",):
                frame = pygame.transform.scale(base, (min(width + 3, width + 6), max(1, height - 1)))
            elif mode in ("defend",):
                frame = pygame.transform.scale(base, (max(1, width - 1), min(height + 2, height + 3)))
            else:
                # idle / air_moving: pequeno pulso vertical.
                if i % 2 == 0:
                    frame = pygame.transform.scale(base, (width, max(1, height - 1)))
            frames.append(frame)
        return frames

    def _setup_animations(self):
        # Crea Animation2D bindeado usando la imagen base actual.
        specs = {
            "idle": 4,
            "moving": 4,
            "walk": 4,
            "run": 4,
            "jumping": 2,
            "raising": 2,
            "falling": 2,
            "air_moving": 2,
            "taking_damage": 2,
            "air_taking_damage": 2,
            "knockout": 2,
            "attack": 2,
            "defend": 2,
        }
        animations = [Animation(name, self._make_anim_frames(self._base_image, name, count), 0.12) for name, count in specs.items()]
        controller = AnimationController(animations, default_name="idle")
        if self.visual is None:
            self.visual = Animation2D(controller, default_name="idle", position=self.rect.topleft)
            self.bind(self.visual)
        else:
            self.visual.animation_controller = controller
            self.visual.default_name = "idle"

    def _select_animation_name(self):
        states = self.states
        if getattr(states, "knockout", False):
            return "knockout"
        if getattr(states, "taking_damage", False):
            return "air_taking_damage" if getattr(states, "in_air", False) else "taking_damage"
        if getattr(states, "jumping", False) or getattr(states, "raising", False):
            return "jumping"
        if getattr(states, "falling", False):
            return "falling"
        if getattr(states, "air_moving", False):
            return "air_moving"
        if getattr(states, "walk", False):
            return "walk"
        if getattr(states, "moving", False):
            return "moving"
        return "idle"

    def _refresh_image(self, dt=0.0):
        # Refresca imagen segun direccion/agachado y estado de animacion.
        if self.visual is None:
            base = self._base_image
        else:
            base = self.visual.play(dt, self._select_animation_name())
        height = max(20, int(self.base_height * 0.65)) if self.is_crouching else self.base_height
        image = pygame.transform.smoothscale(base, (self.base_width, height))
        if self.facing < 0:
            image = pygame.transform.flip(image, True, False)
        bottom = self.rect.bottom
        centerx = self.rect.centerx
        self.save_surf(image)
        self.rect.centerx = centerx
        self.rect.bottom = bottom
        self.hitbox = self.rect.copy()
        if self.collider is not None:
            self.collider.sync_to(self.rect)
        if self.visual is not None:
            self.visual.rect.topleft = self.rect.topleft

    def collect_controller_input(self):
        # Lee el InputMap del controlador y actualiza flags.
        if self.controller is None:
            return
        if hasattr(self.controller, "sync_to_person"):
            self.controller.sync_to_person()
        input_map = self.controller.get_input_map(self._last_frame)
        if not isinstance(input_map, InputMap):
            raise Exception("PersonController.get_input_map debe retornar InputMap")
        self._move_left = input_map.move_left
        self._move_right = input_map.move_right
        self._move_down = input_map.move_down
        self._move_up = input_map.move_up
        self._walk = input_map.walk
        self._jump = input_map.jump
        self._grab = input_map.grab

    def set_controller(self, controller):
        # Bindea controlador Node2D al personaje.
        if self.controller is not None and hasattr(self, "unbind"):
            self.unbind(self.controller)
        self.controller = controller
        if controller is not None:
            if hasattr(controller, "attach_person"):
                controller.attach_person(self)
            else:
                controller.person = self
            if hasattr(self, "bind"):
                self.bind(controller)

    def receive_damage(self, amount, knockback=(0, 0)):
        # Aplica dano con invulnerabilidad temporal y knockback segun dano.
        if self.dead or self.invuln_timer > 0:
            return False
        self.hp -= amount
        self.invuln_timer = max(INVULN_TIME, 0.12 + amount * 0.01)
        self.knockback_timer = 0.08 + min(0.25, amount * 0.005)
        # Un golpe quita el estado knockout.
        self.knockout_timer = 0.0
        scale = 0.6 + (amount / 50.0)
        self.velocity.x = knockback[0] * scale if knockback[0] != 0 else (KNOCKBACK_X * scale * (-self.facing))
        self.velocity.y = knockback[1] * scale if knockback[1] != 0 else (KNOCKBACK_Y * min(1.4, scale))
        self.play_sound("hurt")
        if self.hp <= 0:
            self.hp = 0
            self.die()
        return True

    def throw_self(self, force):
        # Permite ser arrojado por efectos externos.
        self.velocity.x = force[0]
        self.velocity.y = force[1]
        self.knockback_timer = 0.15

    def die(self):
        if self.dead:
            return None
        self.dead = True
        self.death_body = DeathPerson(self.rect.x, self.rect.y, facing=self.facing, life_time=10.0)
        self.kill()
        return self.death_body

    def request_respawn(self, delay=None):
        # Pide respawn con delay (usado por NPC/juego).
        self._pending_respawn = True
        self._respawn_timer = self._respawn_delay if delay is None else max(0.0, float(delay))

    def respawn(self):
        # Reinicia contadores/estado completo.
        self.spawn()

    def spawn(self):
        # Reinicia estado base del personaje.
        self.dead = False
        self._pending_respawn = False
        self._respawn_timer = 0.0
        self.hp = self._spawned_hp
        self.rect.topleft = self._spawned_xy
        self.velocity.update(0, 0)
        self.vertical_force = 0.0
        self.on_ground = False
        self.invuln_timer = 0.0
        self.knockback_timer = 0.0
        self.knockout_timer = 0.0
        self._last_frame = None
        self.grabbed_item = None
        self.grabbed_person = None
        self._grab_pressed = False
        self._step_distance = 0.0
        self.is_crouching = False
        self._move_left = False
        self._move_right = False
        self._move_down = False
        self._move_up = False
        self._walk = False
        self._jump = False
        self._grab = False
        self.states.reset()
        self._refresh_image(0.0)

    def _apply_crouch_shape(self, crouching):
        # Ajusta tamano visual/hitbox al agacharse.
        if self.is_crouching == crouching:
            return
        self.is_crouching = crouching
        self._refresh_image(0.0)

    def _can_stand(self, solids):
        standing_rect = pygame.Rect(
            self.rect.left,
            self.rect.bottom - self.base_height,
            self.base_width,
            self.base_height,
        )
        for rect in self._iter_solid_rects(solids):
            if standing_rect.colliderect(rect):
                return False
        return True

    def _sync_crouch(self, solids):
        if self._move_down and (self.on_ground or self.is_crouching):
            self._apply_crouch_shape(True)
        elif self.is_crouching and self._can_stand(solids):
            self._apply_crouch_shape(False)

    def _update_horizontal(self, dt):
        move_dir = 0
        if self._move_left and not self._move_right:
            move_dir = -1
        elif self._move_right and not self._move_left:
            move_dir = 1
        self.velocity.x, displacement_x = Physics.integrate_horizontal(
            self.velocity.x,
            self.physics_stats,
            dt,
            move_dir=move_dir,
            on_ground=self.on_ground,
            walk=self._walk,
            crouch=self.is_crouching,
        )
        if move_dir != 0:
            self.facing = move_dir
        return displacement_x

    def _update_jump(self):
        if self._jump and self.on_ground and not self.is_crouching:
            self.velocity.y = self.physics_stats.jump_force
            self.on_ground = False
            self.states.jumping = True
            self._step_distance = 0.0
            self.play_sound("jump")

    def _check_limits(self):
        # Si sale de limites, muere.
        if self.limits is None:
            return False
        min_x, min_y, max_x, max_y = self.limits
        if self.rect.right < min_x or self.rect.left > max_x or self.rect.top > max_y or self.rect.bottom < min_y:
            self.hp = 0
            self.die()
            return True
        return False

    def _update_step_sound(self, dt):
        # Reproduce pasos solo cuando esta en piso y avanzando.
        moving_on_floor = self.on_ground and abs(self.velocity.x) > 10 and self.knockout_timer <= 0
        if not moving_on_floor:
            self._step_distance = 0.0
            return
        self._step_distance += abs(self.velocity.x) * dt
        interval = max(8.0, float(self.step_interval))
        while self._step_distance >= interval:
            self._step_distance -= interval
            self.play_sound("step", volume=0.25 if self._walk else 0.35)

    def _sync_grabbed_item(self):
        # Mantiene el item agarrado frente al personaje.
        if self.grabbed_item is None:
            return
        if not self.grabbed_item.alive():
            self.grabbed_item = None
            return
        offset_x = 18 * self.facing
        offset_y = 6
        self.grabbed_item.rect.center = (self.rect.centerx + offset_x, self.rect.centery + offset_y)

    def try_grab(self, dropped_items=None, persons=None):
        # Agarra o arroja item cercano.
        if not self._grab:
            self._grab_pressed = False
            return None
        if self._grab_pressed:
            return None
        self._grab_pressed = True

        if self.grabbed_item is not None:
            item = self.grabbed_item
            item.throw(self.facing)
            self.grabbed_item = None
            return item

        if dropped_items is None:
            return None
        reach = self.rect.inflate(20, 10)
        for item in dropped_items:
            if item.grabbed:
                continue
            if reach.colliderect(item.rect):
                item.set_grabbed(True)
                self.grabbed_item = item
                self.play_sound("pickup")
                return item
        return None

    def build_frame(self, vertical_signals):
        # Construye frame con info relevante para controladores.
        states = self.states
        states.reset()
        states.knockout = self.knockout_timer > 0
        states.on_ground = vertical_signals.on_ground
        states.in_air = not vertical_signals.on_ground
        states.moving = abs(self.velocity.x) > 1
        states.walk = states.moving and self._walk
        states.run = states.moving and not self._walk
        states.idle = states.on_ground and not states.moving
        states.taking_damage = self.invuln_timer > 0 and self.knockback_timer > 0
        states.air_taking_damage = states.in_air and states.taking_damage
        states.jumping = states.in_air and self.velocity.y < 0
        states.raising = states.jumping
        states.falling = states.in_air and self.velocity.y >= 0
        states.air_moving = states.in_air and states.moving
        self._last_frame = PersonFrame(
            x=self.rect.x,
            y=self.rect.y,
            hp=self.hp,
            max_hp=self._max_hp,
            on_ground=vertical_signals.on_ground,
            facing=self.facing,
            velocity_x=self.velocity.x,
            velocity_y=self.velocity.y,
            vertical_signals=vertical_signals,
            states=states,
        )
        return self._last_frame

    def update(self, dt, solids, dropped_items=None, persons=None):
        if self.dead:
            if self._pending_respawn:
                self._respawn_timer -= dt
                if self._respawn_timer <= 0:
                    self.respawn()
            return None

        if self.invuln_timer > 0:
            self.invuln_timer -= dt
        if self.knockback_timer > 0:
            self.knockback_timer -= dt
        if self.knockout_timer > 0:
            self.knockout_timer -= dt

        self.collect_controller_input()
        self._sync_crouch(solids)

        def physics_step(step):
            if self.knockback_timer <= 0 and self.knockout_timer <= 0:
                self._update_horizontal(step)
                self._update_jump()
            else:
                self.velocity.x *= 0.92
            self.apply_gravity(step)
            signals = self.move_and_collide(step, solids)
            self._sync_crouch(solids)
            return signals

        vertical_signals = self.run_physics_steps(dt, physics_step)
        self.states.on_ground = vertical_signals.on_ground
        if vertical_signals.on_ground:
            self.states.jumping = False

        self.try_grab(dropped_items=dropped_items, persons=persons)
        self._sync_grabbed_item()
        self._update_step_sound(dt)
        self._check_limits()
        frame = self.build_frame(vertical_signals)
        self._refresh_image(dt)
        self.sync_binds()
        return frame
