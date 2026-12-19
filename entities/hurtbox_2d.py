from entities.area_2d import Area2D


class Hurtbox2D(Area2D):
    """Area para hacer dano."""

    def __init__(self, rect, parent=None, damage=0, knockback=(0, 0), lifetime=0.1, exception_class_type=None):
        super().__init__(rect, parent=parent)
        self.damage = damage
        self.knockback = knockback
        self.lifetime = lifetime
        self.age = 0.0
        self.hit_targets = set()
        self.exception_class_type = tuple(exception_class_type or [])

    def is_ignored(self, obj):
        if obj is self.parent:
            return True
        if self.exception_class_type and isinstance(obj, self.exception_class_type):
            return True
        return False

    def tick(self, dt):
        # Controla el tiempo de vida de la hurtbox.
        self.age += dt
        if self.age >= self.lifetime:
            self.kill()

    def get_targets(self, candidates):
        # Retorna objetivos validos que aun no fueron golpeados.
        targets = []
        for obj in self.update_detection(candidates):
            if self.is_ignored(obj):
                continue
            if obj in self.hit_targets:
                continue
            targets.append(obj)
        return targets
