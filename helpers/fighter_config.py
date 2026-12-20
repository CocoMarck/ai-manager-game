import tomllib
from dataclasses import dataclass
from pathlib import Path

from core.physics.person_physics_stats import PersonPhysicsStats
from settings import (
    ATTACK_COOLDOWN,
    ATTACK_DAMAGE,
    ATTACK_HEIGHT,
    ATTACK_RANGE,
    CONTACT_DAMAGE,
    ENEMY_ATTACK_RANGE,
    ENEMY_VISION_RANGE,
    GRAVITY,
    HURTBOX_LIFETIME,
    MAX_FALL_SPEED,
    MAX_SHIELD,
    PLAYER_ACCEL_AIR,
    PLAYER_ACCEL_GROUND,
    PLAYER_AIR_FRICTION,
    PLAYER_FRICTION,
    PLAYER_JUMP_FORCE,
    PLAYER_MAX_HP,
    PLAYER_SPEED,
    RESPAWN_DELAY,
    STEP_INTERVAL,
    TILE_SIZE,
)


@dataclass
class FighterConfig:
    """Configuracion cargada desde TOML para Fighter/Npc/Player."""

    max_hp: int = PLAYER_MAX_HP
    speed: float = PLAYER_SPEED
    weight: float = 1.0
    jump_force: float = PLAYER_JUMP_FORCE
    max_shield_percentage: float = MAX_SHIELD
    contact_damage: int = CONTACT_DAMAGE
    attack_damage: int = ATTACK_DAMAGE
    attack_cooldown: float = ATTACK_COOLDOWN
    attack_reach: int = ATTACK_RANGE
    attack_height: int = ATTACK_HEIGHT
    hurtbox_lifetime: float = HURTBOX_LIFETIME
    vision_range: int = ENEMY_VISION_RANGE
    attack_distance: int = ENEMY_ATTACK_RANGE
    step_interval: float = STEP_INTERVAL
    respawn_delay: float = RESPAWN_DELAY

    @classmethod
    def from_toml(cls, path):
        path = Path(path)
        with path.open("rb") as file:
            data = tomllib.load(file)

        if not isinstance(data, dict):
            raise Exception("Config TOML invalida")
        if "fighter" in data:
            data = data["fighter"]
        if not isinstance(data, dict):
            raise Exception("Seccion fighter invalida")

        allowed = {
            "max_hp": int,
            "speed": (int, float),
            "weight": (int, float),
            "jump_force": (int, float),
            "max_shield_percentage": (int, float),
            "contact_damage": int,
            "attack_damage": int,
            "attack_cooldown": (int, float),
            "attack_reach": int,
            "attack_height": int,
            "hurtbox_lifetime": (int, float),
            "vision_range": int,
            "attack_distance": int,
            "step_interval": (int, float),
            "respawn_delay": (int, float),
        }

        config = cls()
        for key, value in data.items():
            if key not in allowed:
                raise Exception(f"Clave de config desconocida: {key}")
            expected = allowed[key]
            if not isinstance(value, expected) or isinstance(value, bool):
                raise Exception(f"Tipo invalido para {key}")
            setattr(config, key, value)
        return config

    def to_person_physics_stats(self):
        return PersonPhysicsStats(
            gravity=GRAVITY,
            max_fall_speed=MAX_FALL_SPEED,
            weight=self.weight,
            tile_size=TILE_SIZE,
            speed=self.speed,
            accel_ground=PLAYER_ACCEL_GROUND,
            accel_air=PLAYER_ACCEL_AIR,
            friction=PLAYER_FRICTION,
            air_friction=PLAYER_AIR_FRICTION,
            jump_force=self.jump_force,
        )
