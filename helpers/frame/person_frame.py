from dataclasses import dataclass


@dataclass
class PersonFrame:
    """Informacion relevante de un personaje para el controlador/NPC."""

    x: float
    y: float
    hp: int
    max_hp: int
    on_ground: bool
    facing: int
    velocity_x: float
    velocity_y: float
