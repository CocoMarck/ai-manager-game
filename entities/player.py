from pathlib import Path

from entities.controllers.player_controller_2d import PlayerController2D
from entities.fighter import Fighter
from settings import COLOR_PLAYER, PLAYER_LIVES, PLAYER_MAX_HP, PLAYER_SPEED


class Player(Fighter):
    """Jugador controlable."""

    def __init__(self, x, y, config=None):
        super().__init__(x, y, width=28, height=44, color=COLOR_PLAYER, speed=PLAYER_SPEED, max_hp=PLAYER_MAX_HP, weight=1.0, config=config)
        self.lives = PLAYER_LIVES
        # Controller se asigna desde el cargador/juego.
        sprite_path = Path("resources/images/player.png")
        if sprite_path.exists():
            self.load_sprite(sprite_path)
