import pygame

from entities.hurtbox_2d import Hurtbox2D
from entities.person import Person
from entities.stick import DroppedStick
from helpers.fighter_config import FighterConfig
from settings import (
    ATTACK_DURATION,
    COLOR_PLAYER,
    MAX_SHIELD,
    PLAYER_MAX_HP,
    PLAYER_SPEED,
    SHIELD_DRAIN_DEFEND,
    SHIELD_DRAIN_PER_HIT,
    SHIELD_HIT_COOLDOWN,
    SHIELD_REGEN,
)


class Fighter(Person):
    """Personaje que puede atacar y defender."""

    def __init__(self, x, y, width=28, height=44, color=COLOR_PLAYER, speed=PLAYER_SPEED, max_hp=PLAYER_MAX_HP, weight=1.0, config=None):
        super().__init__(x, y, width, height, color=color, speed=speed, max_hp=max_hp, weight=weight)
        self._attack = False
        self._defend = False
        self._max_shield_percentage = MAX_SHIELD
        self._shield_percentage = MAX_SHIELD
        self.attack_cooldown = 0.0
        self.attack_timer = 0.0
        self.shield_hit_cooldown = 0.0
        self.attack_damage = 20
        self.attack_reach = 28
        self.attack_height = 24
        self.attack_cooldown_base = 0.35
        self.hurtbox_lifetime = 0.08
        self.vision_range = 320
        self.attack_distance = 40
        self.current_item = DroppedStick(0, 0)
        self.using_item = self.current_item.create_using_item(self)
        self.config = config
        if config is not None:
            self.apply_fighter_config(config)

    def apply_fighter_config(self, config):
        # Aplica configuracion de nivel/entidad al fighter.
        if not isinstance(config, FighterConfig):
            return
        self._max_hp = int(config.max_hp)
        self.hp = self._max_hp
        self._spawned_hp = self._max_hp
        self.physics_stats = config.to_person_physics_stats()
        self.speed = self.physics_stats.speed
        self.weight = self.physics_stats.weight
        self.jump_force = self.physics_stats.jump_force
        self._max_shield_percentage = float(config.max_shield_percentage)
        self._shield_percentage = self._max_shield_percentage
        self.contact_damage = int(config.contact_damage)
        self.attack_damage = int(config.attack_damage)
        self.attack_cooldown_base = float(config.attack_cooldown)
        self.attack_reach = int(config.attack_reach)
        self.attack_height = int(config.attack_height)
        self.hurtbox_lifetime = float(config.hurtbox_lifetime)
        self.vision_range = int(config.vision_range)
        self.attack_distance = int(config.attack_distance)
        self.step_interval = float(config.step_interval)
        self._respawn_delay = float(config.respawn_delay)

    def collect_controller_input(self):
        super().collect_controller_input()
        if self.controller is None:
            return
        input_map = self.controller.get_input_map(self._last_frame)
        self._attack = input_map.attack
        self._defend = input_map.defend and self._shield_percentage > 0 and self.knockout_timer <= 0
        if self._defend:
            # Mientras se usa el escudo no se puede mover.
            self._move_left = False
            self._move_right = False
            self._move_up = False
            self._jump = False
            self._walk = False
            self._grab = False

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
                # Escudo roto: castigo knockout.
                self.knockout_timer = 10.0
                self._defend = False
            return False
        return super().receive_damage(amount, knockback)

    def make_attack_hurtbox(self):
        # Genera hurtbox de ataque melee (o del item equipado).
        if self.using_item is None:
            self.using_item = self.current_item.create_using_item(self)
        if hasattr(self.using_item, "sync_to_owner"):
            self.using_item.sync_to_owner()
        if hasattr(self.using_item, "make_hurtbox"):
            hurtbox = self.using_item.make_hurtbox(self.facing)
        else:
            width = self.attack_reach
            height = self.attack_height
            x = self.rect.right if self.facing >= 0 else self.rect.left - width
            y = self.rect.centery - height // 2
            hurtbox = Hurtbox2D(pygame.Rect(x, y, width, height), parent=self, damage=self.attack_damage, lifetime=self.hurtbox_lifetime)
        hurtbox.parent = self
        if hasattr(self, "attack_damage"):
            hurtbox.damage = self.attack_damage
        if hasattr(self, "hurtbox_lifetime"):
            hurtbox.lifetime = self.hurtbox_lifetime
        return hurtbox

    def try_grab(self, dropped_items=None, persons=None):
        # Fighter tambien puede agarrar y arrojar Person.
        if not self._grab:
            self._grab_pressed = False
            return None
        if self._grab_pressed:
            return None
        self._grab_pressed = True

        if self.grabbed_person is not None:
            person = self.grabbed_person
            person.throw_self((self.facing * 420.0, -260.0))
            self.grabbed_person = None
            return person

        if self.grabbed_item is not None:
            item = self.grabbed_item
            item.throw(self.facing)
            self.grabbed_item = None
            return item

        reach = self.rect.inflate(24, 10)
        if persons is not None:
            for person in persons:
                if person is self or person.dead:
                    continue
                if reach.colliderect(person.rect):
                    self.grabbed_person = person
                    return person

        if dropped_items is not None:
            for item in dropped_items:
                if item.grabbed:
                    continue
                if reach.colliderect(item.rect):
                    item.set_grabbed(True)
                    self.grabbed_item = item
                    self.play_sound("pickup")
                    return item
        return None

    def _select_animation_name(self):
        states = self.states
        if getattr(states, "knockout", False):
            return "knockout"
        if getattr(states, "taking_damage", False):
            return "air_taking_damage" if getattr(states, "in_air", False) else "taking_damage"
        if self._defend and self._shield_percentage > 0:
            return "defend"
        if self.attack_timer > 0:
            return "attack"
        return super()._select_animation_name()

    def draw_shield(self, surface, camera):
        # Dibuja escudo traslucido mientras se defiende.
        if not self._defend or self._shield_percentage <= 0 or self.dead:
            return
        rect = camera.apply_rect(self.rect.inflate(14, 10))
        shield = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        alpha = 60 + int(90 * (self._shield_percentage / self._max_shield_percentage))
        pygame.draw.ellipse(shield, (90, 180, 255, alpha), shield.get_rect())
        pygame.draw.ellipse(shield, (180, 230, 255, min(220, alpha + 40)), shield.get_rect(), 2)
        surface.blit(shield, rect.topleft)

    def update(self, dt, solids, dropped_items=None, hurtboxes=None, persons=None):
        if self.dead:
            if self._pending_respawn:
                self._respawn_timer -= dt
                if self._respawn_timer <= 0:
                    self.respawn()
            return None
        if self.attack_cooldown > 0:
            self.attack_cooldown -= dt
        if self.attack_timer > 0:
            self.attack_timer -= dt
        if self.shield_hit_cooldown > 0:
            self.shield_hit_cooldown -= dt

        signals = super().update(dt, solids, dropped_items=dropped_items, persons=persons)

        # Si carga una persona, la mantiene cerca.
        if self.grabbed_person is not None:
            if self.grabbed_person.dead:
                self.grabbed_person = None
            else:
                offset_x = 16 * self.facing
                self.grabbed_person.rect.center = (self.rect.centerx + offset_x, self.rect.centery - 6)

        # Gestion de escudo.
        defending = self._defend and self._shield_percentage > 0 and self.knockout_timer <= 0
        if defending:
            # Mientras se usa el escudo no se puede mover.
            self.velocity.x = 0
            self._shield_percentage = max(0.0, self._shield_percentage - SHIELD_DRAIN_DEFEND * dt)
            if self._shield_percentage <= 0:
                self.knockout_timer = 10.0
                self._defend = False
        elif self.shield_hit_cooldown <= 0:
            self._shield_percentage = min(self._max_shield_percentage, self._shield_percentage + SHIELD_REGEN * dt)

        # Ataque.
        if self._attack and self.attack_cooldown <= 0 and not defending and self.knockout_timer <= 0:
            cooldown = getattr(self, "attack_cooldown_base", 0.35)
            self.attack_cooldown = cooldown
            self.attack_timer = ATTACK_DURATION
            self.play_sound("hit")
            if hurtboxes is not None:
                hurtboxes.add(self.make_attack_hurtbox())

        return signals
