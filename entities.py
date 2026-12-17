import pygame

from area import Area, Hurtbox
from input_map import InputMap
from settings import (
    ATTACK_COOLDOWN,
    ATTACK_DAMAGE,
    ATTACK_DURATION,
    ATTACK_HEIGHT,
    ATTACK_RANGE,
    COLOR_ENEMY,
    COLOR_ITEM,
    COLOR_PLAYER,
    COLOR_SOLID,
    COLOR_SOLID_TOP,
    CONTACT_DAMAGE,
    ENEMY_HP,
    GRAVITY,
    HURTBOX_LIFETIME,
    INVULN_TIME,
    KNOCKBACK_X,
    KNOCKBACK_Y,
    MAX_FALL_SPEED,
    MAX_SHIELD,
    PLAYER_ACCEL_AIR,
    PLAYER_ACCEL_GROUND,
    PLAYER_AIR_FRICTION,
    PLAYER_FRICTION,
    PLAYER_JUMP_FORCE,
    PLAYER_MAX_HP,
    PLAYER_SPEED,
    SHIELD_DRAIN_DEFEND,
    SHIELD_DRAIN_PER_HIT,
    SHIELD_HIT_COOLDOWN,
    SHIELD_REGEN,
    TILE_SIZE,
)
from signals import VerticalForceSignals


class Solid(pygame.sprite.Sprite):
    """Bloque solido del mapa."""

    def __init__(self, x, y, size=TILE_SIZE, roughness=1.0):
        super().__init__()
        self.image = pygame.Surface((size, size))
        self.image.fill(COLOR_SOLID)
        pygame.draw.rect(self.image, COLOR_SOLID_TOP, (0, 0, size, 6))
        self.rect = self.image.get_rect(topleft=(x, y))
        self.roughness = roughness


class GravityObject(pygame.sprite.Sprite):
    """Objeto con gravedad y colision vertical/horizontal contra solidos."""

    def __init__(self, x, y, width, height, color, weight=1.0, max_vertical_force=MAX_FALL_SPEED):
        super().__init__()
        self.image = pygame.Surface((width, height))
        self.image.fill(color)
        self.rect = self.image.get_rect(topleft=(x, y))
        self.weight = weight
        self.velocity = pygame.Vector2(0, 0)
        self._max_vertical_force = max_vertical_force
        self.vertical_force = 0.0
        self.on_ground = False
        self.hitbox = self.rect.copy()

    def apply_gravity(self, dt):
        # Aplica gravedad limitada por velocidad maxima de caida.
        self.velocity.y += GRAVITY * dt
        if self.velocity.y > self._max_vertical_force:
            self.velocity.y = self._max_vertical_force
        self.vertical_force = self.velocity.y

    def move_and_collide(self, dt, solids):
        # Mueve en X y luego en Y para resolver colisiones de forma estable.
        self.on_ground = False
        hit_ceiling = False

        self.rect.x += int(round(self.velocity.x * dt))
        self.hitbox = self.rect.copy()
        for solid in solids:
            if self.rect.colliderect(solid.rect):
                if self.velocity.x > 0:
                    self.rect.right = solid.rect.left
                elif self.velocity.x < 0:
                    self.rect.left = solid.rect.right
                self.hitbox = self.rect.copy()

        self.rect.y += int(round(self.velocity.y * dt))
        self.hitbox = self.rect.copy()
        for solid in solids:
            if self.rect.colliderect(solid.rect):
                if self.velocity.y > 0:
                    self.rect.bottom = solid.rect.top
                    self.velocity.y = 0
                    self.on_ground = True
                elif self.velocity.y < 0:
                    self.rect.top = solid.rect.bottom
                    self.velocity.y = 0
                    hit_ceiling = True
                self.hitbox = self.rect.copy()

        self.vertical_force = self.velocity.y
        return VerticalForceSignals(
            on_ground=self.on_ground,
            hit_ceiling=hit_ceiling,
            vertical_force=self.vertical_force,
        )


class DroppedItem(GravityObject):
    """Item en el suelo que puede ser agarrado y lanzado."""

    def __init__(self, x, y, item_factory, width=20, height=20, color=COLOR_ITEM, weight=0.8):
        super().__init__(x, y, width, height, color, weight=weight)
        self._grabbed = False
        self.item_factory = item_factory
        self.returned = item_factory
        self.throw_cooldown = 0.0

    @property
    def grabbed(self):
        return self._grabbed

    def set_grabbed(self, value):
        self._grabbed = value
        if value:
            self.velocity.x = 0
            self.velocity.y = 0

    def throw(self, direction, power=420.0):
        # Lanza el item como proyectil simple.
        self._grabbed = False
        self.velocity.x = direction * power
        self.velocity.y = -220.0
        self.throw_cooldown = 0.15

    def update(self, dt, solids):
        if self.throw_cooldown > 0:
            self.throw_cooldown -= dt
        if self._grabbed:
            return VerticalForceSignals(on_ground=False, hit_ceiling=False, vertical_force=0.0)
        self.apply_gravity(dt)
        self.velocity.x *= 0.95
        return self.move_and_collide(dt, solids)


class UsingItem:
    """Representa un item siendo usado por un personaje."""

    def __init__(self, owner, name="item", damage=15, cooldown=0.35, duration=0.1, reach=28, height=20):
        self.owner = owner
        self.name = name
        self.damage = damage
        self.cooldown = cooldown
        self.duration = duration
        self.reach = reach
        self.height = height

    def make_hurtbox(self, facing):
        # Crea una hurtbox frente al usuario.
        if facing >= 0:
            x = self.owner.rect.right
        else:
            x = self.owner.rect.left - self.reach
        y = self.owner.rect.centery - self.height // 2
        rect = pygame.Rect(x, y, self.reach, self.height)
        return Hurtbox(
            rect,
            parent=self.owner,
            damage=self.damage,
            knockback=(KNOCKBACK_X * facing, KNOCKBACK_Y),
            lifetime=self.duration,
            exception_class_type=(DroppedItem,),
        )


class Item:
    """Manager entre estado dropped y using."""

    def __init__(self, name, using_factory, dropped_factory=None):
        self.name = name
        self.using_factory = using_factory
        self.dropped_factory = dropped_factory

    def create_using(self, owner):
        return self.using_factory(owner)

    def create_dropped(self, x, y):
        if self.dropped_factory is None:
            raise Exception("Este item no tiene forma dropped")
        return self.dropped_factory(x, y)


class Stick(Item):
    """Item basico de golpe."""

    def __init__(self):
        super().__init__("stick", using_factory=self._make_using, dropped_factory=self._make_dropped)

    def _make_using(self, owner):
        # El dano escala ligeramente con el peso del portador.
        bonus = max(0, int((owner.weight - 1.0) * 5))
        return UsingItem(owner, name="stick", damage=ATTACK_DAMAGE + bonus, cooldown=ATTACK_COOLDOWN, duration=HURTBOX_LIFETIME, reach=ATTACK_RANGE, height=ATTACK_HEIGHT)

    def _make_dropped(self, x, y):
        return DroppedItem(x, y, item_factory=Stick, width=24, height=10, color=(170, 120, 60), weight=0.5)


class PersonFrame:
    """Informacion relevante de un personaje para el controlador/NPC."""

    def __init__(self, person, vertical_signals):
        self.x = person.rect.centerx
        self.y = person.rect.centery
        self.hp = person.hp
        self.max_hp = person._max_hp
        self.on_ground = vertical_signals.on_ground
        self.facing = person.facing
        self.velocity_x = person.velocity.x
        self.velocity_y = person.velocity.y


class DeathPerson(GravityObject):
    """Cuerpo temporal al morir."""

    def __init__(self, x, y, facing=1, life_time=1.5):
        super().__init__(x, y, 28, 14, (140, 140, 140), weight=1.0)
        self.life_time = life_time
        self.age = 0.0
        self.velocity.x = -120 * facing
        self.velocity.y = -260

    def update(self, dt, solids):
        self.age += dt
        self.apply_gravity(dt)
        self.move_and_collide(dt, solids)
        if self.life_time > 0 and self.age >= self.life_time:
            self.kill()


class Person(GravityObject):
    """Personaje base con movimiento, dano y spawn."""

    def __init__(self, x, y, width=28, height=44, color=COLOR_ENEMY, speed=PLAYER_SPEED, max_hp=PLAYER_MAX_HP, weight=1.0):
        super().__init__(x, y, width, height, color, weight=weight)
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
        self.facing = 1

        self._move_left = False
        self._move_right = False
        self._move_down = False
        self._move_up = False
        self._jump = False
        self._grab = False

        self.controller = None
        self._last_frame = None
        self.invuln_timer = 0.0
        self.knockback_timer = 0.0
        self.dead = False
        self.grabbed_item = None
        self._grab_pressed = False
        self.limits = None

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
        self._jump = input_map.jump
        self._grab = input_map.grab

    def set_controller(self, controller):
        self.controller = controller
        if controller is not None:
            controller.person = self

    def receive_damage(self, amount, knockback=(0, 0)):
        # Aplica dano con invulnerabilidad temporal.
        if self.dead or self.invuln_timer > 0:
            return False
        self.hp -= amount
        self.invuln_timer = INVULN_TIME
        self.knockback_timer = 0.12
        self.velocity.x = knockback[0]
        self.velocity.y = knockback[1]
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
        self.death_body = DeathPerson(self.rect.x, self.rect.y, facing=self.facing, life_time=1.5)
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
        self._last_frame = None
        self.grabbed_item = None

    def _update_horizontal(self, dt):
        # Movimiento horizontal con aceleracion/friccion.
        accel = self.accel_ground if self.on_ground else self.accel_air
        friction = self.friction if self.on_ground else self.air_friction
        move_dir = 0
        if self._move_left and not self._move_right:
            move_dir = -1
        elif self._move_right and not self._move_left:
            move_dir = 1

        if move_dir != 0:
            self.velocity.x += move_dir * accel * dt
            self.facing = move_dir
            if abs(self.velocity.x) > self.speed:
                self.velocity.x = self.speed * move_dir
        else:
            if self.velocity.x > 0:
                self.velocity.x = max(0, self.velocity.x - friction * dt)
            elif self.velocity.x < 0:
                self.velocity.x = min(0, self.velocity.x + friction * dt)

    def _update_jump(self):
        if self._jump and self.on_ground:
            self.velocity.y = self.jump_force
            self.on_ground = False

    def _check_limits(self):
        # Si sale de limites, muere.
        if self.limits is None:
            return False
        min_x, min_y, max_x, max_y = self.limits
        if self.rect.right < min_x or self.rect.left > max_x or self.rect.top > max_y or self.rect.bottom < min_y:
            self.die()
            return True
        return False

    def try_grab(self, dropped_items):
        # Agarra o lanza un item cercano (edge trigger).
        if not self._grab:
            self._grab_pressed = False
            return None
        if getattr(self, "_grab_pressed", False):
            return None
        self._grab_pressed = True

        if self.grabbed_item is not None:
            item = self.grabbed_item
            item.throw(self.facing)
            self.grabbed_item = None
            return item

        reach = self.rect.inflate(24, 10)
        for item in dropped_items:
            if item.grabbed:
                continue
            if reach.colliderect(item.rect):
                item.set_grabbed(True)
                self.grabbed_item = item
                return item
        return None

    def update(self, dt, solids, dropped_items=None):
        if self.dead:
            return None
        if self.invuln_timer > 0:
            self.invuln_timer -= dt
        if self.knockback_timer > 0:
            self.knockback_timer -= dt

        self.collect_controller_input()
        if self.knockback_timer <= 0:
            self._update_horizontal(dt)
            self._update_jump()

        self.apply_gravity(dt)
        signals = self.move_and_collide(dt, solids)

        if self.grabbed_item is not None:
            # El item agarrado sigue a la mano del personaje.
            offset_x = 18 * self.facing
            self.grabbed_item.rect.center = (self.rect.centerx + offset_x, self.rect.centery - 4)

        if dropped_items is not None:
            self.try_grab(dropped_items)
        elif not self._grab:
            self._grab_pressed = False

        self._check_limits()
        self._last_frame = PersonFrame(self, signals)
        return signals


class Fighter(Person):
    """Personaje que puede atacar y defender."""

    def __init__(self, x, y, width=28, height=44, color=COLOR_PLAYER, speed=PLAYER_SPEED, max_hp=PLAYER_MAX_HP, weight=1.0):
        super().__init__(x, y, width, height, color=color, speed=speed, max_hp=max_hp, weight=weight)
        self._attack = False
        self._defend = False
        self._max_shield_percentage = MAX_SHIELD
        self._shield_percentage = MAX_SHIELD
        self.attack_cooldown = 0.0
        self.attack_timer = 0.0
        self.shield_hit_cooldown = 0.0
        self.current_item = Stick()
        self.using_item = self.current_item.create_using(self)

    def collect_controller_input(self):
        super().collect_controller_input()
        if self.controller is None:
            return
        input_map = self.controller.get_input_map()
        self._attack = input_map.attack
        self._defend = input_map.defend

    def receive_damage(self, amount, knockback=(0, 0)):
        # La defensa reduce o bloquea dano si hay escudo.
        if self.dead or self.invuln_timer > 0:
            return False
        if self._defend and self._shield_percentage > 0:
            self._shield_percentage = max(0.0, self._shield_percentage - SHIELD_DRAIN_PER_HIT)
            self.shield_hit_cooldown = SHIELD_HIT_COOLDOWN
            self.invuln_timer = 0.15
            self.velocity.x = knockback[0] * 0.35
            if self._shield_percentage <= 0:
                # Escudo roto: recibe dano reducido.
                return super().receive_damage(max(1, amount // 2), (knockback[0] * 0.5, knockback[1] * 0.5))
            return False
        return super().receive_damage(amount, knockback)

    def make_attack_hurtbox(self):
        # Genera hurtbox de ataque melee (o del item equipado).
        if self.using_item is None:
            self.using_item = self.current_item.create_using(self)
        hurtbox = self.using_item.make_hurtbox(self.facing)
        hurtbox.parent = self
        return hurtbox

    def update(self, dt, solids, dropped_items=None, hurtboxes=None):
        if self.dead:
            return None
        if self.attack_cooldown > 0:
            self.attack_cooldown -= dt
        if self.attack_timer > 0:
            self.attack_timer -= dt
        if self.shield_hit_cooldown > 0:
            self.shield_hit_cooldown -= dt

        signals = super().update(dt, solids, dropped_items=dropped_items)

        # Gestion de escudo.
        if self._defend and self._shield_percentage > 0:
            self._shield_percentage = max(0.0, self._shield_percentage - SHIELD_DRAIN_DEFEND * dt)
        elif self.shield_hit_cooldown <= 0:
            self._shield_percentage = min(self._max_shield_percentage, self._shield_percentage + SHIELD_REGEN * dt)

        # Ataque.
        if self._attack and self.attack_cooldown <= 0 and not self._defend:
            self.attack_cooldown = self.using_item.cooldown
            self.attack_timer = ATTACK_DURATION
            if hurtboxes is not None:
                hurtboxes.add(self.make_attack_hurtbox())

        return signals


class Player(Fighter):
    """Jugador controlable."""

    def __init__(self, x, y):
        super().__init__(x, y, width=28, height=44, color=COLOR_PLAYER, speed=PLAYER_SPEED, max_hp=PLAYER_MAX_HP, weight=1.0)
        self.lives = 3


class Enemy(Fighter):
    """Enemigo base."""

    def __init__(self, x, y):
        super().__init__(x, y, width=28, height=42, color=COLOR_ENEMY, speed=120.0, max_hp=ENEMY_HP, weight=1.0)
        self.contact_damage = CONTACT_DAMAGE
