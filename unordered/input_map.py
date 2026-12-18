from dataclasses import dataclass


@dataclass
class InputMap:
    # Mapa de entradas logicas para un personaje.
    move_right: bool = False
    move_left: bool = False
    move_down: bool = False
    move_up: bool = False
    walk: bool = False
    jump: bool = False
    grab: bool = False
    attack: bool = False
    defend: bool = False
