from enum import Enum


class MusicState(Enum):
    PAUSE = "pause"
    EXPLORE = "explore"
    FIGHT = "fight"
    VICTORY = "victory"
    DEATH = "death"
    ESCAPE = "escape"
