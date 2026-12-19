import pygame


class CameraFollow:
    """Camara que sigue a un objetivo dentro de limites."""

    def __init__(self, viewport_size, world_size):
        self.viewport_width = viewport_size[0]
        self.viewport_height = viewport_size[1]
        self.world_width = world_size[0]
        self.world_height = world_size[1]
        self.target = None
        self.offset = pygame.Vector2(0, 0)
        self.limits_xy = (0, 0, self.world_width, self.world_height)

    def set_target(self, target):
        self.target = target

    def set_limits(self, min_x, min_y, max_x, max_y):
        self.limits_xy = (min_x, min_y, max_x, max_y)

    def update(self):
        # Centra el objetivo y limita al mundo.
        if self.target is None:
            return
        min_x, min_y, max_x, max_y = self.limits_xy
        target_x = self.target.rect.centerx - self.viewport_width // 2
        target_y = self.target.rect.centery - self.viewport_height // 2

        max_offset_x = max(min_x, max_x - self.viewport_width)
        max_offset_y = max(min_y, max_y - self.viewport_height)
        self.offset.x = max(min_x, min(target_x, max_offset_x))
        self.offset.y = max(min_y, min(target_y, max_offset_y))

    def apply_rect(self, rect):
        return rect.move(-int(self.offset.x), -int(self.offset.y))

    def apply(self, sprite):
        return self.apply_rect(sprite.rect)
