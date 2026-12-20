from pathlib import Path

import pygame

from entities.gravity_2d import Gravity2D
from entities.node_2d import Node2D


class DeathPerson(Gravity2D):
    """Cuerpo temporal al morir."""

    def __init__(self, x, y, width=28, height=16, color=(120, 120, 130), facing=1, life_time=10.0):
        super().__init__(x, y, width, height, color, weight=1.0)
        self.velocity.x = -120 * facing
        self.velocity.y = -260
        self.life_time = life_time
        self.age = 0.0
        self.visual = Node2D(position=(x, y), surf=self._build_surface(width, height, facing))
        self.save_surf(self.visual.surf.copy())
        self.bind(self.visual)

    def _build_surface(self, width, height, facing):
        sprite_path = Path("resources/images/death_person.png")
        if sprite_path.exists():
            image = pygame.image.load(str(sprite_path))
            if pygame.display.get_surface() is not None:
                image = image.convert_alpha()
            image = pygame.transform.smoothscale(image, (width, height))
            if facing < 0:
                image = pygame.transform.flip(image, True, False)
            return image
        surf = pygame.Surface((width, height), pygame.SRCALPHA)
        surf.fill((120, 120, 130))
        return surf

    def update(self, dt, solids):
        # Cae y desaparece luego de un tiempo.
        self.age += dt
        if self.life_time > 0 and self.age >= self.life_time:
            self.kill()
            return
        self.run_physics_steps(dt, lambda step: self.gravity_step(step, solids))
        self.velocity.x *= 0.95
        self.sync_binds()
