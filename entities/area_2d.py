from entities.node_2d import Node2D


class Area2D(Node2D):
    """Area de deteccion: guarda en cache objetos que entran y salen."""

    def __init__(self, rect, parent=None):
        super().__init__(position=rect.topleft, size=rect.size, color=(0, 0, 0, 0))
        self.rect = rect.copy()
        self.parent = parent
        self.cached = set()

    def update_detection(self, candidates):
        # Actualiza cache con los candidatos que intersectan.
        current = set()
        for obj in candidates:
            if obj is self or obj is self.parent:
                continue
            rect = getattr(obj, "rect", None)
            if rect is None:
                continue
            if self.rect.colliderect(rect):
                current.add(obj)
        self.cached = current
        return self.cached
