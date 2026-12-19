from pathlib import Path

import pygame

from entities.controllers.player_controller_2d import PlayerController2D
from entities.area_2d import Area2D
from entities.node_2d import Node2D


class Victory(Area2D):
    """Zona de victoria."""

    def __init__(self, rect):
        super().__init__(rect)
        self.visual = Node2D(position=rect.topleft, surf=self._build_surface(rect.size))
        self.save_surf(self.visual.surf.copy())
        self.rect = self.image.get_rect(topleft=rect.topleft)
        self.bind(self.visual)

    def _build_surface(self, size):
        sprite_path = Path("resources/images/victory.png")
        if sprite_path.exists():
            image = pygame.image.load(str(sprite_path))
            if pygame.display.get_surface() is not None:
                image = image.convert_alpha()
            return pygame.transform.smoothscale(image, size)

        surf = pygame.Surface(size, pygame.SRCALPHA)
        pygame.draw.rect(surf, (90, 220, 120, 120), surf.get_rect(), border_radius=6)
        pygame.draw.rect(surf, (120, 255, 160), surf.get_rect(), 2, border_radius=6)
        return surf

    def is_won_by(self, persons):
        for person in self.update_detection(persons):
            controller = getattr(person, "controller", None)
            if isinstance(controller, PlayerController2D) and not person.dead:
                return True
        return False
