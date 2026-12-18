from dataclasses import dataclass, field

from helpers.frame.person_states import PersonStates
from helpers.frame.vertical_force_signals import VerticalForceSignals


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
    vertical_signals: VerticalForceSignals = field(default_factory=VerticalForceSignals)
    states: PersonStates = field(default_factory=PersonStates)
