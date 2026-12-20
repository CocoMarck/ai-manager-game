from dataclasses import dataclass


@dataclass(frozen=True)
class SoundInfo:
    duration: float
    name: str
