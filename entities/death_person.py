import pygame

from entities.gravity_2d import Gravity2D


class DeathPerson(Gravity2D):
    """Cuerpo temporal al morir."""

    def __init__(self, x, y, width=28, height=16, color=(120, 120, 130), facing=1, life_time=10.0):
        super().__init__(x, y, width, height, color, weight=1.0)
        self.velocity.x = -120 * facing
        self.velocity.y = -260
        self.life_time = life_time
        self.age = 0.0

    def update(self, dt, solids):
        # Cae y desaparece luego de un tiempo.
        self.age += dt
        if self.life_time > 0 and self.age >= self.life_time:
            self.kill()
            return
        self.apply_gravity(dt)
        self.move_and_collide(dt, solids)
        self.velocity.x *= 0.95
