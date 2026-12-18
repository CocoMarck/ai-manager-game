from entities.fighter import Fighter
from settings import COLOR_ENEMY, CONTACT_DAMAGE, ENEMY_HP


class Enemy(Fighter):
    """Enemigo base."""

    def __init__(self, x, y):
        super().__init__(x, y, width=28, height=42, color=COLOR_ENEMY, speed=120.0, max_hp=ENEMY_HP, weight=1.0)
        self.contact_damage = CONTACT_DAMAGE
