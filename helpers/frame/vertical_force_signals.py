from dataclasses import dataclass


@dataclass
class VerticalForceSignals:
    """Senales verticales devueltas por GravityObject cada frame."""

    on_ground: bool = False
    hit_ceiling: bool = False
    vertical_force: float = 0.0
