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


class Hurtbox(Area):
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
