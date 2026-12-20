import random
from pathlib import Path

import pygame

from core.audio.sound_info import SoundInfo


class BackgroundSound:
    """Sonido de fondo con canal dedicado y control por delta time."""

    def __init__(self, directory, channel, sounds, volume=1.0):
        self.volume = volume
        self._dir = Path(directory)
        self.sounds = {name: list(files) for name, files in sounds.items()}
        self._channel = channel
        self._entries = []
        self._ranges = {}
        for name, files in self.sounds.items():
            start = len(self._entries)
            for file_name in files:
                self._entries.append((name, file_name))
            self._ranges[name] = (start, len(self._entries))
        if not self._entries:
            raise Exception("No hay sonidos de fondo")
        self._sound_index = 0
        self._sound_info = None
        self._sound = None
        self._cache = {}
        self._count = 0.0
        self._silence_left = 0.0
        self._selected = False
        self._playing = False
        self._channel.set_volume(self.volume)

    def _current_range(self):
        for start, end in self._ranges.values():
            if start <= self._sound_index < end:
                return start, end
        return 0, len(self._entries)

    def _sound_path(self, index):
        return self._dir / self._entries[index][1]

    def _get_sound(self, index=None):
        index = self._sound_index if index is None else index
        name = self._entries[index][1]
        if name not in self._cache:
            self._cache[name] = pygame.mixer.Sound(str(self._sound_path(index)))
        return self._cache[name]

    def _get_sound_info(self, index=None):
        index = self._sound_index if index is None else index
        return SoundInfo(duration=self._get_sound(index).get_length(), name=self._entries[index][1])

    def current_name(self):
        return self._entries[self._sound_index][0]

    def current_file(self):
        return self._entries[self._sound_index][1]

    def set_volume(self, volume):
        self.volume = max(0.0, min(1.0, float(volume)))
        self._channel.set_volume(self.volume)

    def _reset_selection(self):
        self._channel.stop()
        self._playing = False
        self._selected = True
        self._sound_info = None
        self._count = 0.0
        self._silence_left = 0.0

    def set(self, name):
        if name not in self._ranges:
            raise Exception(f"Sonido de fondo desconocido: {name}")
        self._reset_selection()
        self._sound_index = self._ranges[name][0]
        return self._sound_index

    def sequential_set(self):
        start, end = self._current_range()
        self._reset_selection()
        if end - start > 1 and self._sound_index + 1 < end:
            self._sound_index += 1
        else:
            self._sound_index = start
        return self._sound_index

    def random_set(self):
        start, end = self._current_range()
        candidates = [index for index in range(start, end) if index != self._sound_index]
        if not candidates:
            candidates = list(range(start, end))
        self._reset_selection()
        self._sound_index = random.choice(candidates)
        return self._sound_index

    def stop(self):
        self._channel.stop()
        self._playing = False
        self._selected = False
        self._sound_info = None
        self._count = 0.0

    def silence(self, duration):
        self.stop()
        self._silence_left = max(0.0, float(duration))

    def _play_current(self):
        self._sound = self._get_sound()
        self._channel.set_volume(self.volume)
        self._channel.play(self._sound, loops=0)
        self._sound_info = self._get_sound_info()
        self._count = 0.0
        self._playing = bool(self._channel.get_busy())

    def _finish(self):
        self.stop()
        self.on_finished()

    def on_finished(self):
        return None

    def on_silence_end(self):
        return None

    def update(self, dt):
        if self._silence_left > 0.0:
            self._silence_left -= dt
            if self._silence_left <= 0.0:
                self._silence_left = 0.0
                self.on_silence_end()
            return
        if not self._selected:
            return
        if not self._playing:
            self._play_current()
            return
        self._count += dt
        info = self._sound_info
        if info is None or self._count >= info.duration or not self._channel.get_busy():
            self._finish()
