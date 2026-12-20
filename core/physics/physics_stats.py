from dataclasses import dataclass


@dataclass(frozen=True)
class PhysicsStats:
    gravity: float = 1800.0
    max_fall_speed: float = 1000.0
    weight: float = 1.0
    tile_size: float = 32.0
