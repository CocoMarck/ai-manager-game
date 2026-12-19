from entities.node_2d import Node2D


class UsingItem(Node2D):
    """Item en uso (en manos)."""

    def __init__(self, owner=None, dropped_item=None, color=(220, 220, 220)):
        super().__init__(position=(0, 0), size=(18, 6), color=color)
        self.owner = owner
        self.dropped_item = dropped_item

    def sync_to_owner(self):
        if self.owner is None:
            return
        offset_x = 16 * getattr(self.owner, "facing", 1)
        self.rect.center = (self.owner.rect.centerx + offset_x, self.owner.rect.centery + 4)

    def drop(self):
        # Al soltar, devuelve item dropeado y se elimina.
        if self.dropped_item is not None:
            self.dropped_item.set_grabbed(False)
            self.dropped_item.rect.midbottom = self.owner.rect.midbottom
        self.kill()
        return self.dropped_item
