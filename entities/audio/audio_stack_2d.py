from entities.audio.audio_2d import Audio2D
from entities.node_2d import Node2D


class AudioStack2D(Node2D):
    """Pila de Audio2D para un mismo emisor."""

    def __init__(self, camera=None, source=None):
        super().__init__(position=(0, 0), size=(1, 1), color=(0, 0, 0, 0))
        self.camera = camera
        self.source = source
        self._audios = {}

    def add(self, name, sound, base_volume=1.0):
        audio = Audio2D(sound=sound, camera=self.camera, source=self.source, base_volume=base_volume)
        self._audios[name] = audio
        self.bind(audio)
        return audio

    def remove(self, name):
        audio = self._audios.pop(name, None)
        if audio is not None:
            self.unbind(audio)
        return audio

    def get(self, name):
        return self._audios.get(name)

    def play(self, name):
        audio = self._audios.get(name)
        if audio is None:
            # Fallback por prefijo (variantes step_1/2/3).
            import random

            prefix = f"{name}_"
            variants = [key for key in self._audios.keys() if key.startswith(prefix)]
            if variants:
                audio = self._audios.get(random.choice(sorted(variants)))
        if audio is None:
            return None
        audio.set_source(self.source)
        audio.camera = self.camera
        audio.play()
        return audio
