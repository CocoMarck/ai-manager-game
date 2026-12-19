from dataclasses import dataclass, field

import pygame


@dataclass
class Animation:
    """Data de animacion."""

    name: str
    frames: list[pygame.Surface] = field(default_factory=list)
    speed: float = 0.1  # segundos por frame
