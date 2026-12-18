import pygame


class Area(pygame.sprite.Sprite):
    """Area de deteccion: guarda en cache objetos que entran y salen."""

    def __init__(self, rect, parent=None):
        super().__init__()
        self.image = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        self.rect = self.image.get_rect(topleft=rect.topleft)
        self.parent = parent
        self.cached = set()

    def update_detection(self, candidates):
        # Actualiza cache con los candidatos que intersectan.
        current = set()
        for obj in candidates:
            if obj is self.parent:
                continue
            if self.rect.colliderect(obj.rect):
                current.add(obj)
        self.cached = current
        return self.cached
