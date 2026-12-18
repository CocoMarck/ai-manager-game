from entities.gravity_object import GravityObject
from helpers.frame.vertical_force_signals import VerticalForceSignals
from settings import COLOR_ITEM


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
