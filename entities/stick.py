from entities.dropped_item import DroppedItem
from entities.item import Item
from entities.using_item import UsingItem
from settings import ATTACK_COOLDOWN, ATTACK_DAMAGE, ATTACK_HEIGHT, ATTACK_RANGE, HURTBOX_LIFETIME


class Stick(Item):
    """Item basico de golpe."""

    def __init__(self):
        super().__init__("stick", using_factory=self._make_using, dropped_factory=self._make_dropped)

    def _make_using(self, owner):
        # El dano escala ligeramente con el peso del portador.
        bonus = max(0, int((owner.weight - 1.0) * 5))
        base_damage = getattr(owner, "attack_damage", ATTACK_DAMAGE)
        cooldown = getattr(owner, "attack_cooldown_base", ATTACK_COOLDOWN)
        reach = getattr(owner, "attack_reach", ATTACK_RANGE)
        height = getattr(owner, "attack_height", ATTACK_HEIGHT)
        duration = getattr(owner, "hurtbox_lifetime", HURTBOX_LIFETIME)
        return UsingItem(
            owner,
            name="stick",
            damage=int(base_damage) + bonus,
            cooldown=float(cooldown),
            duration=float(duration),
            reach=int(reach),
            height=int(height),
        )

    def _make_dropped(self, x, y):
        return DroppedItem(x, y, item_factory=Stick, width=24, height=10, color=(170, 120, 60), weight=0.5)
