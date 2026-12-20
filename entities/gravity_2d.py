import pygame

from core.physics.physics import Physics
from core.physics.physics_stats import PhysicsStats
from entities.node_2d import Node2D
from helpers.frame.vertical_force_signals import VerticalForceSignals
from settings import GRAVITY, MAX_FALL_SPEED, TILE_SIZE


class Gravity2D(Node2D):
    """Objeto con gravedad y colision contra solidos."""

    def __init__(self, x, y, width, height, color, weight=1.0, max_vertical_force=MAX_FALL_SPEED):
        surf = pygame.Surface((width, height))
        surf.fill(color)
        super().__init__(position=(x, y), surf=surf)
        self.physics_stats = PhysicsStats(
            gravity=GRAVITY,
            max_fall_speed=max_vertical_force,
            weight=weight,
            tile_size=TILE_SIZE,
        )
        self.weight = weight
        self.velocity = pygame.Vector2(0, 0)
        self._max_vertical_force = max_vertical_force
        self.vertical_force = 0.0
        self.on_ground = False
        self.hitbox = self.rect.copy()
        self.collider = None
        self._physics_accumulator = 0.0
        self._pending_dy = None
        self._last_signals = VerticalForceSignals()

    def bind_collider(self, collider):
        self.collider = collider
        self.bind(collider)
        if self.collider is not None:
            self.collider.sync_to(self.rect)
        return collider

    def run_physics_steps(self, dt, step_fn):
        steps, self._physics_accumulator = Physics.consume(dt, self._physics_accumulator)
        signals = self._last_signals
        for _ in range(steps):
            result = step_fn(Physics.PHYSICS_STEP)
            if result is not None:
                signals = result
        return signals

    def apply_gravity(self, dt):
        self.velocity.y, self._pending_dy = Physics.integrate_vertical(
            self.velocity.y,
            self.physics_stats,
            dt,
        )
        self.vertical_force = self.velocity.y

    def gravity_step(self, dt, solids):
        self.apply_gravity(dt)
        return self.move_and_collide(dt, solids)

    def _iter_solid_rects(self, solids):
        rects = []
        for solid in solids:
            collider = getattr(solid, "collider", None)
            if collider is not None and not getattr(collider, "solid", False):
                continue
            rect = getattr(collider, "rect", None) or getattr(solid, "rect", None)
            if rect is not None:
                rects.append(rect)
        return rects

    def _move_and_collide(self, dx, dy, solids):
        self.on_ground = False
        hit_ceiling = False
        solid_rects = self._iter_solid_rects(solids)

        self.rect.x += int(round(dx))
        self.hitbox = self.rect.copy()
        for rect in solid_rects:
            if self.rect.colliderect(rect):
                if dx > 0:
                    self.rect.right = rect.left
                elif dx < 0:
                    self.rect.left = rect.right
                self.hitbox = self.rect.copy()

        self.rect.y += int(round(dy))
        self.hitbox = self.rect.copy()
        for rect in solid_rects:
            if self.rect.colliderect(rect):
                if dy > 0:
                    self.rect.bottom = rect.top
                    self.velocity.y = 0
                    self.on_ground = True
                elif dy < 0:
                    self.rect.top = rect.bottom
                    self.velocity.y = 0
                    hit_ceiling = True
                self.hitbox = self.rect.copy()

        self.vertical_force = self.velocity.y
        if self.collider is not None:
            self.collider.sync_to(self.rect)
        self._last_signals = VerticalForceSignals(
            on_ground=self.on_ground,
            hit_ceiling=hit_ceiling,
            vertical_force=self.vertical_force,
        )
        return self._last_signals

    def move_and_collide(self, dt, solids):
        dy = self._pending_dy
        self._pending_dy = None
        if dy is None:
            dy = self.velocity.y * dt
        return self._move_and_collide(self.velocity.x * dt, dy, solids)
