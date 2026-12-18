import pygame

from settings import COLOR_SOLID, COLOR_SOLID_TOP, TILE_SIZE


class Solid(pygame.sprite.Sprite):
    """Bloque solido del mapa."""

    def __init__(self, x, y, size=TILE_SIZE, roughness=1.0):
        super().__init__()
        self.image = pygame.Surface((size, size))
        self.image.fill(COLOR_SOLID)
        pygame.draw.rect(self.image, COLOR_SOLID_TOP, (0, 0, size, 6))
        self.rect = self.image.get_rect(topleft=(x, y))
        self.roughness = roughness
