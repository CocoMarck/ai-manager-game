import pygame

from unordered.hurtbox import Hurtbox
from settings import KNOCKBACK_X, KNOCKBACK_Y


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
            exception_class_type=(type(self.owner),),
        )
