from entities.node_2d import Node2D


class Collider2D(Node2D):
    """Collider basico con flag solid."""

    def __init__(self, position=(0, 0), surf=None, size=(32, 32), solid=False, parent=None):
        super().__init__(position=position, surf=surf, size=size, color=(0, 0, 0, 0))
        self.solid = solid
        self.parent = parent
        self.last_collisions = []

    def sync_to(self, rect):
        self.rect = rect.copy()

    def detect(self, candidates):
        # Detecta colisiones contra candidatos.
        self.last_collisions = []
        for obj in candidates:
            if obj is self or obj is self.parent:
                continue
            rect = getattr(obj, "rect", None)
            if rect is None:
                continue
            if self.rect.colliderect(rect):
                self.last_collisions.append(obj)
        return self.last_collisions
