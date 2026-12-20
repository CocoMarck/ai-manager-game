import tomllib
from dataclasses import dataclass
from pathlib import Path

from core.audio.music_state import MusicState

DEFAULT_TRACKS = {
    "menu": ("menu_theme.ogg",),
    "explore": ("explore_theme.ogg",),
    "fight": ("fight_theme.ogg",),
    "escape": ("escape_theme.ogg",),
    "victory": ("victory_theme.ogg",),
    "death": ("death_theme.ogg",),
}

_STATE_KEYS = {
    MusicState.PAUSE: "menu",
    MusicState.EXPLORE: "explore",
    MusicState.FIGHT: "fight",
    MusicState.VICTORY: "victory",
    MusicState.DEATH: "death",
    MusicState.ESCAPE: "escape",
}

_KEY_TO_STATE = {value: key for key, value in _STATE_KEYS.items()}


def _default_tracks():
    return {_KEY_TO_STATE[key]: tuple(files) for key, files in DEFAULT_TRACKS.items()}


@dataclass
class MusicConfig:
    tracks: dict[MusicState, tuple[str, ...]]

    @classmethod
    def from_toml(cls, path=None):
        tracks = _default_tracks()
        if path is None:
            return cls(tracks)
        config_path = Path(path)
        if not config_path.exists():
            return cls(tracks)
        with config_path.open("rb") as file:
            data = tomllib.load(file)
        values = data.get("tracks", data)
        if not isinstance(values, dict):
            raise Exception("Config de musica invalida")
        for key, value in values.items():
            if key not in _KEY_TO_STATE:
                raise Exception(f"Estado de musica desconocido: {key}")
            if isinstance(value, str):
                files = (value,)
            elif isinstance(value, list) and value and all(isinstance(item, str) for item in value):
                files = tuple(value)
            else:
                raise Exception(f"Pistas invalidas para {key}")
            tracks[_KEY_TO_STATE[key]] = files
        return cls(tracks)

    @staticmethod
    def key_for(state):
        return _STATE_KEYS[state]

    def get(self, state):
        return self.tracks.get(state)

    def as_sounds(self):
        return {key: list(self.tracks[state]) for state, key in _STATE_KEYS.items()}
