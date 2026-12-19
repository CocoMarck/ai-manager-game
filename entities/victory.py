import pygame

from entities.area_2d import Area2D
from controllers.player_controller import PlayerController


class Victory(Area2D):
    """Zona de victoria."""

    def __init__(self, rect):
        super().__init__(rect)
        self.image = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        pygame.draw.rect(self.image, (90, 220, 120, 120), self.image.get_rect(), border_radius=6)
        pygame.draw.rect(self.image, (120, 255, 160), self.image.get_rect(), 2, border_radius=6)
        self.rect = self.image.get_rect(topleft=rect.topleft)

    def is_won_by(self, persons):
        for person in self.update_detection(persons):
            controller = getattr(person, "controller", None)
            if isinstance(controller, PlayerController) and not person.dead:
                return True
        return False
