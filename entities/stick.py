import pygame

from entities.dropped_item import DroppedItem
from entities.hurtbox_2d import Hurtbox2D
from entities.using_item import UsingItem
from settings import ATTACK_DAMAGE, ATTACK_HEIGHT, ATTACK_RANGE, COLOR_ITEM, HURTBOX_LIFETIME


class DroppedStick(DroppedItem):
    """Palo en el suelo."""

    def __init__(self, x, y):
        super().__init__(x, y, 24, 8, COLOR_ITEM, weight=0.5, using_item_factory=UsingStick)
        self.name = "stick"
        self.load_sprite("resources/images/stick.png")


class UsingStick(UsingItem):
    """Palo equipado."""

    def __init__(self, owner=None, dropped_item=None):
        super().__init__(owner=owner, dropped_item=dropped_item, color=COLOR_ITEM)
        self.name = "stick"
        self.damage = ATTACK_DAMAGE
        self.cooldown = 0.35
        self.reach = ATTACK_RANGE
        self.hurtbox_lifetime = HURTBOX_LIFETIME

    def make_hurtbox(self, facing):
        # Crea hurtbox frente al usuario.
        owner = self.owner
        width = self.reach
        height = ATTACK_HEIGHT
        if facing >= 0:
            x = owner.rect.right
        else:
            x = owner.rect.left - width
        y = owner.rect.centery - height // 2
        return Hurtbox2D(pygame.Rect(x, y, width, height), parent=owner, damage=self.damage, lifetime=self.hurtbox_lifetime)
