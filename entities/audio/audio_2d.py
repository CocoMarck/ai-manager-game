import pygame

from entities.node_2d import Node2D


class Audio2D(Node2D):
    """Audio posicional 2D ligado a una fuente/camara."""

    def __init__(self, sound, camera=None, source=None, base_volume=1.0):
        super().__init__(position=(0, 0), size=(1, 1), color=(0, 0, 0, 0))
        self.sound = sound
        self.camera = camera
        self.source = source
        self.base_volume = base_volume
        self.visible = False  # no se dibuja

    def set_source(self, source):
        self.source = source

    def _compute_volume(self):
        # Volumen maximo al centro de pantalla, nulo fuera de pantalla.
        if self.camera is None or self.source is None or not hasattr(self.source, "rect"):
            return max(0.0, min(1.0, self.base_volume))
        screen_rect = pygame.Rect(0, 0, self.camera.viewport_width, self.camera.viewport_height)
        projected = self.camera.apply_rect(self.source.rect)
        if not screen_rect.colliderect(projected):
            return 0.0
        center_x = self.camera.viewport_width / 2
        center_y = self.camera.viewport_height / 2
        dx = abs(projected.centerx - center_x) / max(1.0, center_x)
        dy = abs(projected.centery - center_y) / max(1.0, center_y)
        distance_factor = max(dx, dy)
        return max(0.0, min(1.0, self.base_volume * (1.0 - distance_factor)))

    def play(self):
        if self.sound is None:
            return
        volume = self._compute_volume()
        if volume <= 0.0:
            return
        self.sound.set_volume(volume)
        self.sound.play()
