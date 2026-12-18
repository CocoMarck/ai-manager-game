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
        return UsingItem(
            owner,
            name="stick",
            damage=ATTACK_DAMAGE + bonus,
            cooldown=ATTACK_COOLDOWN,
            duration=HURTBOX_LIFETIME,
            reach=ATTACK_RANGE,
            height=ATTACK_HEIGHT,
        )

    def _make_dropped(self, x, y):
        return DroppedItem(x, y, item_factory=Stick, width=24, height=10, color=(170, 120, 60), weight=0.5)
