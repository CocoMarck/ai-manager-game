from controllers.npc_controller import NpcController
from entities.fighter import Fighter
from settings import COLOR_ENEMY, ENEMY_HP


class Npc(Fighter):
    """Person con controlador NPC."""

    def __init__(self, x, y, width=28, height=42, color=COLOR_ENEMY, speed=120.0, max_hp=ENEMY_HP, weight=1.0, config=None):
        super().__init__(x, y, width=width, height=height, color=color, speed=speed, max_hp=max_hp, weight=weight, config=config)
        self.set_controller(NpcController(self))
