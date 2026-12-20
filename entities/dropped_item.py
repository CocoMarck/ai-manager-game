import pygame

from entities.gravity_2d import Gravity2D


class DroppedItem(Gravity2D):
    """Item en el suelo que puede agarrarse."""

    def __init__(self, x, y, width, height, color, weight=1.0, using_item_factory=None):
        super().__init__(x, y, width, height, color, weight=weight)
        self.using_item_factory = using_item_factory
        self.grabbed = False
        self.sprite_path = None
        self._base_image = self.image.copy()

    def load_sprite(self, path):
        # Carga sprite PNG para el item.
        self.sprite_path = str(path)
        image = pygame.image.load(self.sprite_path)
        if pygame.display.get_surface() is not None:
            image = image.convert_alpha()
        self._base_image = pygame.transform.smoothscale(image, (self.rect.width, self.rect.height))
        self.save_surf(self._base_image.copy())

    def set_grabbed(self, value):
        self.grabbed = bool(value)

    def create_using_item(self, owner):
        # Retorna instancia de UsingItem asociada.
        if self.using_item_factory is None:
            return None
        return self.using_item_factory(owner, self)

    def throw(self, direction, speed=320.0):
        # Se lanza y vuelve a ser item fisico.
        self.grabbed = False
        self.velocity.x = direction * speed
        self.velocity.y = -220.0

    def update(self, dt, solids):
        if self.grabbed:
            return
        self.run_physics_steps(dt, lambda step: self.gravity_step(step, solids))
        if self.on_ground:
            self.velocity.x *= 0.85
        self.sync_binds()
