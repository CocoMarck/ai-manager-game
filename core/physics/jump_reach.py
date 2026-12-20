from dataclasses import dataclass


@dataclass(frozen=True)
class JumpReach:
    max_height_tiles: float
    max_gap_tiles: float
    air_time: float
