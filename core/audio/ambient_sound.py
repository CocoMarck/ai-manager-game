import random

from core.audio.background_sound import BackgroundSound
from settings import AMBIENT_DIR, AMBIENT_VOLUME


class AmbientSound(BackgroundSound):
    """Sonido ambiental con silencios largos ocasionales."""

    def __init__(self, channel, sounds=None, volume=AMBIENT_VOLUME):
        if sounds is None:
            sounds = {"wind": ["wind.wav"]}
        super().__init__(AMBIENT_DIR, channel, sounds, volume)
        self.ambient = "wind"
        self.set(self.ambient)

    @property
    def climate(self):
        return self.ambient

    @climate.setter
    def climate(self, value):
        self.set_ambient(value)

    def set_ambient(self, name):
        if name not in self.sounds:
            raise Exception(f"Ambiente desconocido: {name}")
        self.ambient = name
        self.set(name)

    def on_finished(self):
        if random.random() < 0.8:
            start, end = self._ranges[self.ambient]
            if end - start > 1:
                self.random_set()
            else:
                self.set(self.ambient)
        else:
            self.silence(random.uniform(100.0, 120.0))

    def on_silence_end(self):
        self.set(self.ambient)
