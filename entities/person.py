import pygame

from entities.death_person import DeathPerson
from entities.gravity_object import GravityObject
from helpers.frame.person_frame import PersonFrame
from helpers.frame.person_states import PersonStates
from settings import (
    COLOR_ENEMY,
    INVULN_TIME,
    KNOCKBACK_X,
    KNOCKBACK_Y,
    PLAYER_ACCEL_AIR,
    PLAYER_ACCEL_GROUND,
    PLAYER_AIR_FRICTION,
    PLAYER_FRICTION,
    PLAYER_JUMP_FORCE,
    PLAYER_MAX_HP,
    PLAYER_SPEED,
)
from unordered.input_map import InputMap
from unordered.sound_manager import sound_manager


class Person(GravityObject):
    """Personaje base con movimiento, dano y spawn."""

    def __init__(self, x, y, width=28, height=44, color=COLOR_ENEMY, speed=PLAYER_SPEED, max_hp=PLAYER_MAX_HP, weight=1.0):
        super().__init__(x, y, width, height, color, weight=weight)
        self.base_width = width
        self.base_height = height
        self.color = color
        self.sprite_path = None
        self._base_image = self.image.copy()
        self._max_hp = max_hp
        self.hp = max_hp
        self._spawned_hp = max_hp
        self._spawned_xy = (x, y)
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

    def load_sprite(self, path):
        # Carga sprite PNG si existe; si no, mantiene figura nativa.
        self.sprite_path = path
        image = pygame.image.load(path).convert_alpha()
        self._base_image = pygame.transform.smoothscale(image, (self.base_width, self.base_height))
        self._refresh_image()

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
            if audio is not None:
                audio.base_volume = volume
                result = self.audio_stack.play(name)
                if result is not None:
                    return result
        sound_manager.play(name, volume=volume, source=self)

    def _refresh_image(self):
        # Refresca imagen segun direccion y agachado.
        height = max(20, int(self.base_height * 0.65)) if self.is_crouching else self.base_height
        image = pygame.transform.smoothscale(self._base_image, (self.base_width, height))
        if self.facing < 0:
            image = pygame.transform.flip(image, True, False)
        bottom = self.rect.bottom
        centerx = self.rect.centerx
        self.image = image
        self.rect = self.image.get_rect()
        self.rect.centerx = centerx
        self.rect.bottom = bottom
        self.hitbox = self.rect.copy()

    def collect_controller_input(self):
        # Lee el InputMap del controlador y actualiza flags.
        if self.controller is None:
            return
        input_map = self.controller.get_input_map()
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
        self.controller = controller
        if controller is not None:
            controller.person = self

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
        sound_manager.play("hurt")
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

    def spawn(self):
        # Reinicia estado base del personaje.
        self.dead = False
        self.hp = self._spawned_hp
        self.rect.topleft = self._spawned_xy
        self.velocity.update(0, 0)
        self.invuln_timer = 0.0
        self.knockback_timer = 0.0
        self.knockout_timer = 0.0
        self._last_frame = None
        self.grabbed_item = None
        self.grabbed_person = None
        self._grab_pressed = False
        self.is_crouching = False
        self._refresh_image()

    def _apply_crouch_shape(self, crouching):
        # Ajusta tamano visual/hitbox al agacharse.
        if self.is_crouching == crouching:
            return
        self.is_crouching = crouching
        self._refresh_image()

    def _update_horizontal(self, dt):
        # Movimiento horizontal con aceleracion/friccion.
        accel = self.accel_ground if self.on_ground else self.accel_air
        friction = self.friction if self.on_ground else self.air_friction
        speed = self.speed
        if self._walk:
            speed *= 0.45
        if self._move_down and self.on_ground:
            speed *= 0.55
        move_dir = 0
        if self._move_left and not self._move_right:
            move_dir = -1
        elif self._move_right and not self._move_left:
            move_dir = 1

        if move_dir != 0:
            self.velocity.x += move_dir * accel * dt
            self.facing = move_dir
            if abs(self.velocity.x) > speed:
                self.velocity.x = speed * move_dir
        else:
            if self.velocity.x > 0:
                self.velocity.x = max(0, self.velocity.x - friction * dt)
            elif self.velocity.x < 0:
                self.velocity.x = min(0, self.velocity.x + friction * dt)

    def _update_jump(self):
        if self._jump and self.on_ground and not self._move_down:
            self.velocity.y = self.jump_force
            self.on_ground = False
            self.states.jumping = True
            sound_manager.play("jump")

    def _check_limits(self):
        # Si sale de limites, muere.
        if self.limits is None:
            return False
        min_x, min_y, max_x, max_y = self.limits
        if self.rect.right < min_x or self.rect.left > max_x or self.rect.top > max_y or self.rect.bottom < min_y:
            self.die()
            return True
        return False

    def try_grab(self, dropped_items=None, persons=None):
        # Agarra o lanza un item cercano. (Fighter extiende para Person).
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
        reach = self.rect.inflate(24, 10)
        for item in dropped_items:
            if item.grabbed:
                continue
            if reach.colliderect(item.rect):
                item.set_grabbed(True)
                self.grabbed_item = item
                self.play_sound("pickup")
                return item
        return None

    def _build_states(self, signals, was_jumping):
        # Construye estados para animacion/logica.
        moving = abs(self.velocity.x) > 5
        taking_damage = self.knockback_timer > 0 or self.invuln_timer > 0.2
        states = PersonStates()
        if signals.on_ground:
            states.walk = self._walk and moving
            states.moving = moving and not states.walk
            states.idle = not moving
            states.taking_damage = taking_damage
        else:
            states.air_moving = moving
            states.falling = self.velocity.y > 40
            states.raising = self.velocity.y < -40 and not was_jumping
            states.jumping = was_jumping or (self.velocity.y < -40)
            states.air_taking_damage = taking_damage
        return states

    def update(self, dt, solids, dropped_items=None, persons=None):
        if self.dead:
            return None
        if self.invuln_timer > 0:
            self.invuln_timer -= dt
        if self.knockback_timer > 0:
            self.knockback_timer -= dt
        if self.knockout_timer > 0:
            self.knockout_timer -= dt
            # Estar en el aire quita knockout.
            if not self.on_ground:
                self.knockout_timer = 0.0

        was_jumping = False
        self.collect_controller_input()
        if self.knockout_timer > 0:
            # Knockout: no se puede mover ni actuar.
            self._move_left = False
            self._move_right = False
            self._move_up = False
            self._jump = False
            self._grab = False
            self._walk = False

        crouch = self._move_down and self.on_ground
        self._apply_crouch_shape(crouch)

        was_on_ground = self.on_ground
        if self.knockback_timer <= 0 and self.knockout_timer <= 0:
            jump_pressed = self._jump
            self._update_horizontal(dt)
            self._update_jump()
            was_jumping = jump_pressed and was_on_ground and not self.on_ground
        elif self.knockback_timer <= 0:
            # En knockout aplica friccion para detenerlo.
            friction = self.friction if self.on_ground else self.air_friction
            if self.velocity.x > 0:
                self.velocity.x = max(0, self.velocity.x - friction * dt)
            elif self.velocity.x < 0:
                self.velocity.x = min(0, self.velocity.x + friction * dt)

        self.apply_gravity(dt)
        signals = self.move_and_collide(dt, solids)

        if not signals.on_ground and self.knockout_timer > 0:
            # Golpe/impulso en aire tambien libera knockout.
            self.knockout_timer = 0.0

        if self.grabbed_item is not None:
            # El item agarrado sigue a la mano del personaje.
            offset_x = 18 * self.facing
            self.grabbed_item.rect.center = (self.rect.centerx + offset_x, self.rect.centery - 4)

        self.try_grab(dropped_items=dropped_items, persons=persons)

        self._check_limits()
        self.states = self._build_states(signals, was_jumping)
        self._refresh_image()
        self._last_frame = PersonFrame(
            x=self.rect.centerx,
            y=self.rect.centery,
            hp=self.hp,
            max_hp=self._max_hp,
            on_ground=signals.on_ground,
            facing=self.facing,
            velocity_x=self.velocity.x,
            velocity_y=self.velocity.y,
            vertical_signals=signals,
            states=self.states,
        )
        return signals
