import pygame

from entities.node_2d import Node2D


class Widget(Node2D):
    """Nodo basico de interfaz con hover y dibujo sobre una superficie."""

    def __init__(self, position=(0, 0), size=(1, 1), surf=None, color=(0, 0, 0, 0)):
        super().__init__(position=position, surf=surf, size=size, color=color)
        self.enabled = True
        self.hover = False
        self.visible = True

    def set_position(self, position):
        self.rect.topleft = position
        return self

    def center_at(self, position):
        self.rect.center = position
        return self

    def top_right(self, position):
        self.rect.topright = position
        return self

    def handle_event(self, event, mouse_pos):
        if not self.enabled or not self.visible:
            self.hover = False
            return False
        self.hover = bool(self.rect.collidepoint(mouse_pos))
        return False

    def update(self, dt):
        return None

    def draw(self, surface):
        if not self.visible:
            return
        surface.blit(self.image, self.rect)
