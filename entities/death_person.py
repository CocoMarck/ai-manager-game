from entities.gravity_object import GravityObject


class DeathPerson(GravityObject):
    """Cuerpo temporal al morir."""

    def __init__(self, x, y, facing=1, life_time=10.0):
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
