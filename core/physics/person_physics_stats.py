from dataclasses import dataclass

from core.physics.physics_stats import PhysicsStats


@dataclass(frozen=True)
class PersonPhysicsStats(PhysicsStats):
    speed: float = 220.0
    accel_ground: float = 1800.0
    accel_air: float = 900.0
    friction: float = 1600.0
    air_friction: float = 200.0
    jump_force: float = -720.0
    width: float = 28.0
    height: float = 44.0
