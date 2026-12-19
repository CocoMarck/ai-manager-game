from dataclasses import dataclass


@dataclass
class PersonStates:
    """Estados de animacion/logica de un Person."""

    idle: bool = False
    moving: bool = False
    walk: bool = False
    run: bool = False
    taking_damage: bool = False
    on_ground: bool = False
    in_air: bool = False
    air_moving: bool = False
    falling: bool = False
    raising: bool = False
    jumping: bool = False
    air_taking_damage: bool = False
    knockout: bool = False

    def reset(self):
        # Reinicia flags para recalcular el frame actual.
        for name in (
            "idle",
            "moving",
            "walk",
            "run",
            "taking_damage",
            "on_ground",
            "in_air",
            "air_moving",
            "falling",
            "raising",
            "jumping",
            "air_taking_damage",
            "knockout",
        ):
            setattr(self, name, False)
