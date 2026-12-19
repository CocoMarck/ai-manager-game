import random
from pathlib import Path

import pygame

from entities.enemy import Enemy
from entities.player import Player
from entities.solid import Solid
from entities.stick import DroppedStick
from entities.victory import Victory
from helpers.fighter_config import FighterConfig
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

    def _load_fighter_configs(self):
        # Busca configs opcionales junto al mapa.
        base_dir = Path(self.map_file).parent
        npc_configs = []
        for index in range(1, 4):
            path = base_dir / f"npc_{index}.toml"
            if path.exists():
                npc_configs.append(FighterConfig.from_toml(path))

        player_config = None
        player_path = base_dir / "player.toml"
        if player_path.exists():
            player_config = FighterConfig.from_toml(player_path)
        return npc_configs, player_config

    def load(self):
        # Lee el mapa como texto UTF-8.
        with open(self.map_file, "r", encoding="utf-8") as file:
            lines = [line.rstrip("\n") for line in file]

        npc_configs, player_config = self._load_fighter_configs()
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
                    self.player = Player(x, y, config=player_config)
                elif char == "e":
                    config = random.choice(npc_configs) if npc_configs else None
                    self.enemies.add(Enemy(x, y, config=config))
                elif char == "v":
                    area = Victory(pygame.Rect(x, y, TILE_SIZE, TILE_SIZE))
                    self.victory_areas.add(area)
                elif char == "i":
                    self.items.add(DroppedStick(x, y))
                else:
                    continue

        if self.player is None:
            self.player = Player(self.spawn_x, self.spawn_y, config=player_config)

        # Limites para muerte por caida/salida.
        limits = (-TILE_SIZE * 2, -TILE_SIZE * 4, self.width + TILE_SIZE * 2, self.height + TILE_SIZE * 4)
        self.player.limits = limits
        self.player._spawned_xy = (self.spawn_x, self.spawn_y)
        self.player.spawn()
        for enemy in self.enemies:
            enemy.limits = limits
            enemy._spawned_xy = (enemy.rect.x, enemy.rect.y)
            enemy.spawn()

        return self
