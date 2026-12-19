from entities.fighter import Fighter
from entities.area_2d import Area2D


class Npc(Fighter):
    """NPC controlado por IA."""

    def __init__(self, x, y, width=28, height=42, color=(220, 80, 80), speed=120.0, max_hp=60, weight=1.0, config=None):
        super().__init__(x, y, width=width, height=height, color=color, speed=speed, max_hp=max_hp, weight=weight, config=config)
        # Vision simple como Area2D (se sincroniza al rect en update externo).
        self.vision = Area2D(self.rect.inflate(getattr(self, "vision_range", 320), 120), parent=self)
        self.bind(self.vision)
