import pygame


class Node2D(pygame.sprite.Sprite):
    """Nodo base 2D con superficie, rect y binding de nodos hijos."""

    def __init__(self, position=(0, 0), surf=None, size=(32, 32), color=(255, 0, 255)):
        super().__init__()
        if surf is None:
            surf = pygame.Surface(size, pygame.SRCALPHA)
            surf.fill(color)
        self._surf = surf
        self.rect = self._surf.get_rect(topleft=position)
        self._bind_nodes = []

    @property
    def surf(self):
        return self._surf

    @surf.setter
    def surf(self, value):
        self._surf = value

    @property
    def image(self):
        # Alias de compatibilidad para pygame Sprite.
        return self._surf

    @image.setter
    def image(self, value):
        self._surf = value

    def save_surf(self, surf):
        # Actualiza superficie y rect conservando posicion.
        self._surf = surf
        self._update_rect()

    def _update_rect(self):
        topleft = self.rect.topleft if hasattr(self, "rect") else (0, 0)
        self.rect = self._surf.get_rect(topleft=topleft)

    def bind(self, node):
        if node is None or node in self._bind_nodes:
            return node
        self._bind_nodes.append(node)
        return node

    def unbind(self, node):
        if node in self._bind_nodes:
            self._bind_nodes.remove(node)
        return node

    def get_binds(self):
        return list(self._bind_nodes)

    def sync_binds(self):
        # Sincroniza nodos bindeados a la posicion del padre.
        for node in self._bind_nodes:
            if not hasattr(node, "rect"):
                continue
            node.rect.topleft = self.rect.topleft
