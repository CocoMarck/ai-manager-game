import pygame

from helpers.frame.vertical_force_signals import VerticalForceSignals
from settings import GRAVITY, MAX_FALL_SPEED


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
