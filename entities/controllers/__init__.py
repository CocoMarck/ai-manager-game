from entities.controllers.npc_controller_2d import NpcController2D
from entities.controllers.person_controller_2d import PersonController2D
from entities.controllers.player_controller_2d import PlayerController2D

# Compatibilidad
NpcController = NpcController2D
PlayerController = PlayerController2D
PersonController = PersonController2D

__all__ = [
    "PersonController2D",
    "NpcController2D",
    "PlayerController2D",
    "PersonController",
    "NpcController",
    "PlayerController",
]
