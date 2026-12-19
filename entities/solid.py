from pathlib import Path

import pygame

from entities.collider_2d import Collider2D
from entities.node_2d import Node2D
from settings import COLOR_SOLID, COLOR_SOLID_TOP, TILE_SIZE


class Solid(Node2D):
    """Bloque solido del mapa."""

    def __init__(self, x, y, size=TILE_SIZE, roughness=1.0):
        super().__init__(position=(x, y), surf=self._build_surface(size))
        self.roughness = roughness
        self.visual = Node2D(position=(x, y), surf=self.surf.copy())
        self.collider = Collider2D(position=(x, y), size=(size, size), solid=True, parent=self)
        self.collider.sync_to(self.rect)
        self.bind(self.visual)
        self.bind(self.collider)

    def _build_surface(self, size):
        # Usa sprite de recurso si existe; si no usa figura nativa.
        sprite_path = Path("resources/images/solid.png")
        if sprite_path.exists():
            image = pygame.image.load(str(sprite_path))
            if pygame.display.get_surface() is not None:
                image = image.convert_alpha()
            return pygame.transform.smoothscale(image, (size, size))

        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        surf.fill(COLOR_SOLID)
        pygame.draw.rect(surf, COLOR_SOLID_TOP, (0, 0, size, 6))
        return surf
