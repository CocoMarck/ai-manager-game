from pathlib import Path

from entities.npc import Npc
from settings import COLOR_ENEMY, CONTACT_DAMAGE, ENEMY_HP


class Enemy(Npc):
    """Enemigo base enfocado a danar al player."""

    def __init__(self, x, y, config=None):
        super().__init__(x, y, width=28, height=42, color=COLOR_ENEMY, speed=120.0, max_hp=ENEMY_HP, weight=1.0, config=config)
        self.contact_damage = CONTACT_DAMAGE
        if config is not None:
            self.apply_fighter_config(config)
        sprite_path = Path("resources/images/enemy.png")
        if sprite_path.exists():
            self.load_sprite(sprite_path)
