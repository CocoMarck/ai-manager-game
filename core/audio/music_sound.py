import random

from core.audio.background_sound import BackgroundSound
from core.audio.music_config import MusicConfig
from core.audio.music_state import MusicState
from settings import MUSIC_DIR, MUSIC_VOLUME

EXPLICIT_STATES = (MusicState.PAUSE, MusicState.DEATH, MusicState.VICTORY)


class MusicSound(BackgroundSound):
    """Decide que musica reproducir segun estado y vida del jugador."""

    def __init__(self, channel, config=None, volume=MUSIC_VOLUME):
        if config is None:
            config = MusicConfig.from_toml()
        super().__init__(MUSIC_DIR, channel, config.as_sounds(), volume)
        self.state = MusicState.EXPLORE
        self.hp_ratio = 1.0
        self._active_state = None
        self._last_requested_state = None
        self._last_band = None

    def set_state(self, state):
        if isinstance(state, str):
            state = MusicState(state)
        self.state = state

    def _hp_band(self):
        if self.hp_ratio <= 0.5:
            return "escape"
        if self.hp_ratio <= 0.8:
            return "low"
        return "normal"

    def _choose_state(self, band):
        if self.state in EXPLICIT_STATES:
            return self.state
        if band == "escape":
            return MusicState.ESCAPE
        if band == "low" and random.random() < 0.5:
            return MusicState.FIGHT
        return MusicState.EXPLORE

    def _activate(self, state):
        if state == self._active_state and self._selected:
            return
        self._active_state = state
        key = MusicConfig.key_for(state)
        self.set(key)
        start, end = self._ranges[key]
        if end - start > 1:
            self.random_set()

    def _sync_state(self):
        band = self._hp_band()
        changed = self.state != self._last_requested_state or band != self._last_band
        self._last_requested_state = self.state
        self._last_band = band
        if changed or self._active_state is None:
            self._activate(self._choose_state(band))

    def update(self, dt, hp_ratio=None):
        if hp_ratio is not None:
            self.hp_ratio = max(0.0, min(1.0, float(hp_ratio)))
        self._sync_state()
        super().update(dt)

    def on_finished(self):
        if self._active_state in EXPLICIT_STATES:
            self._activate(self._active_state)
            return
        chance = random.random()
        if chance < 0.5:
            self._activate(self._choose_state(self._hp_band()))
        elif chance < 0.8:
            self.silence(random.uniform(30.0, 60.0))
        else:
            self.silence(random.uniform(60.0, 120.0))

    def on_silence_end(self):
        self._activate(self._choose_state(self._hp_band()))
