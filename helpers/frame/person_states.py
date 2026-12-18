from dataclasses import dataclass


@dataclass
class PersonStates:
    """Estados de animacion/logica de un Person."""

    idle: bool = False
    moving: bool = False
    walk: bool = False
    taking_damage: bool = False
    air_moving: bool = False
    falling: bool = False
    raising: bool = False
    jumping: bool = False
    air_taking_damage: bool = False
