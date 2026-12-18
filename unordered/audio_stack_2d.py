import pygame

from unordered.audio_2d import Audio2D


class AudioStack2D(pygame.sprite.Sprite):
    """Sprite invisible que administra una pila/cache de Audio2D."""

    def __init__(self, camera=None, source=None):
        super().__init__()
        self.image = pygame.Surface((1, 1), pygame.SRCALPHA)
        self.rect = self.image.get_rect()
        self.camera = camera
        self.source = source
        self._audios = {}

    def set_context(self, camera=None, source=None):
        if camera is not None:
            self.camera = camera
        if source is not None:
            self.source = source
        for audio in self._audios.values():
            audio.camera = self.camera
            audio.source = self.source

    def add(self, name, sound, base_volume=1.0):
        # Guarda o reemplaza un Audio2D en cache.
        audio = Audio2D(sound=sound, camera=self.camera, source=self.source)
        audio.base_volume = base_volume
        self._audios[name] = audio
        return audio

    def remove(self, name):
        self._audios.pop(name, None)

    def get(self, name):
        return self._audios.get(name)

    def play(self, name):
        # Reproduce un audio por nombre.
        audio = self._audios.get(name)
        if audio is None:
            return None
        audio.camera = self.camera
        audio.source = self.source
        return audio.play()

    def clear(self):
        self._audios.clear()
