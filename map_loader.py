import pygame

from area import Area
from entities import Enemy, Player, Solid, Stick
from settings import MAP_FILE, TILE_SIZE


class GameMap:
    """Carga el mapa desde un archivo .map y crea entidades."""

    def __init__(self, map_file=MAP_FILE):
        self.map_file = map_file
        self.solids = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.items = pygame.sprite.Group()
        self.victory_areas = pygame.sprite.Group()
        self.player = None
        self.width = 0
        self.height = 0
        self.spawn_x = TILE_SIZE
        self.spawn_y = TILE_SIZE

    def load(self):
        # Lee el mapa como texto UTF-8.
        with open(self.map_file, "r", encoding="utf-8") as file:
            lines = [line.rstrip("\n") for line in file]

        self.height = len(lines) * TILE_SIZE
        self.width = max((len(line) for line in lines), default=0) * TILE_SIZE

        for row, line in enumerate(lines):
            for col, char in enumerate(line):
                x = col * TILE_SIZE
                y = row * TILE_SIZE
                # Solo caracteres aceptados cuentan; el resto se ignora.
                if char == "s":
                    self.solids.add(Solid(x, y, TILE_SIZE))
                elif char == "p":
                    self.spawn_x = x
                    self.spawn_y = y
                    self.player = Player(x, y)
                elif char == "e":
                    self.enemies.add(Enemy(x, y))
                elif char == "i":
                    self.items.add(Stick().create_dropped(x + 6, y + 10))
                elif char == "v":
                    area = Area(pygame.Rect(x, y, TILE_SIZE, TILE_SIZE))
                    area.kind = "victory"
                    self.victory_areas.add(area)
                else:
                    continue

        if self.player is None:
            self.player = Player(self.spawn_x, self.spawn_y)

        # Limites para muerte por caida/salida.
        limits = (-TILE_SIZE * 2, -TILE_SIZE * 4, self.width + TILE_SIZE * 2, self.height + TILE_SIZE * 4)
        self.player.limits = limits
        self.player._spawned_xy = (self.spawn_x, self.spawn_y)
        for enemy in self.enemies:
            enemy.limits = limits
            enemy._spawned_xy = (enemy.rect.x, enemy.rect.y)

        return self
