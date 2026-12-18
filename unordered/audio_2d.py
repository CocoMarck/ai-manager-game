import pygame


class Audio2D(pygame.sprite.Sprite):
    """Sprite invisible que reproduce sonido con volumen segun posicion en pantalla."""

    def __init__(self, sound=None, camera=None, source=None):
        super().__init__()
        self.image = pygame.Surface((1, 1), pygame.SRCALPHA)
        self.rect = self.image.get_rect()
        self.sound = sound
        self.camera = camera
        self.source = source
        self.base_volume = 1.0
        self.active = True
        self.visible = False

    def set_sound(self, sound):
        self.sound = sound

    def set_source(self, source):
        self.source = source

    def _resolve_position(self):
        # Usa source si existe, sino su propio rect.
        if self.source is not None and hasattr(self.source, "rect"):
            self.rect.center = self.source.rect.center
        return self.rect.center

    def _compute_volume(self):
        # Maximo en el centro de pantalla, nulo fuera de pantalla.
        if not self.active:
            return 0.0
        if self.camera is None:
            return self.base_volume
        x, y = self._resolve_position()
        screen_rect = pygame.Rect(0, 0, self.camera.viewport_width, self.camera.viewport_height)
        point = self.camera.apply_rect(pygame.Rect(x, y, 1, 1))
        if not screen_rect.collidepoint(point.centerx, point.centery):
            return 0.0
        center_x = self.camera.viewport_width / 2
        center_y = self.camera.viewport_height / 2
        dx = abs(point.centerx - center_x) / max(1.0, center_x)
        dy = abs(point.centery - center_y) / max(1.0, center_y)
        distance_factor = max(dx, dy)
        volume = (1.0 - distance_factor) * self.base_volume
        return max(0.0, min(1.0, volume))

    def play(self, sound=None):
        # Reproduce el sonido con volumen espacial.
        selected = sound if sound is not None else self.sound
        if selected is None:
            return None
        volume = self._compute_volume()
        if volume <= 0.0:
            return None
        selected.set_volume(volume)
        return selected.play()
