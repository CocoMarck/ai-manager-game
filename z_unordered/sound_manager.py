import random
from pathlib import Path

import pygame

from core.audio.music_state import MusicState
from settings import AMBIENT_CHANNEL, MUSIC_CHANNEL, RESERVED_AUDIO_CHANNELS


class SoundManager:
    """Carga SFX, expone canales y adapta la API de musica antigua."""

    def __init__(self):
        self.enabled = False
        self.sounds = {}
        self.music_loaded = False
        self.camera = None
        self.music_channel = None
        self.ambient_channel = None
        self.music = None
        self.ambient = None

    def init(self):
        if self.enabled:
            return
        if pygame.mixer.get_init() is None:
            pygame.mixer.init()
        pygame.mixer.set_reserved(RESERVED_AUDIO_CHANNELS)
        self.music_channel = pygame.mixer.Channel(MUSIC_CHANNEL)
        self.ambient_channel = pygame.mixer.Channel(AMBIENT_CHANNEL)
        self.enabled = True

    def bind_backgrounds(self, music=None, ambient=None):
        self.music = music
        self.ambient = ambient

    def load_sfx(self, base_dir="resources/audio/sfx"):
        if not self.enabled:
            return
        base = Path(base_dir)
        if not base.exists():
            return
        for path in base.glob("*.wav"):
            self.sounds[path.stem] = pygame.mixer.Sound(str(path))

    def set_camera(self, camera):
        self.camera = camera

    def get_sound(self, name):
        return self.sounds.get(name)

    def resolve_sound_name(self, name):
        if name in self.sounds:
            return name
        prefix = f"{name}_"
        variants = sorted(key for key in self.sounds.keys() if key.startswith(prefix))
        if not variants:
            return name
        return random.choice(variants)

    def create_audio_stack(self, source=None, names=None, base_volume=1.0):
        from entities.audio.audio_stack_2d import AudioStack2D

        stack = AudioStack2D(camera=self.camera, source=source)
        selected = list(names) if names is not None else list(self.sounds.keys())
        for name in selected:
            sound = self.sounds.get(name)
            if sound is not None:
                stack.add(name, sound, base_volume=base_volume)
                continue
            prefix = f"{name}_"
            for key, variant in self.sounds.items():
                if key.startswith(prefix):
                    stack.add(key, variant, base_volume=base_volume)
        return stack

    def play(self, name, volume=0.7, source=None):
        if not self.enabled:
            return
        resolved_name = self.resolve_sound_name(name)
        sound = self.sounds.get(resolved_name)
        if sound is None:
            return
        final_volume = volume
        if source is not None and self.camera is not None and hasattr(source, "rect"):
            screen_rect = pygame.Rect(0, 0, self.camera.viewport_width, self.camera.viewport_height)
            point = self.camera.apply_rect(source.rect)
            if not screen_rect.colliderect(point):
                return
            center_x = self.camera.viewport_width / 2
            center_y = self.camera.viewport_height / 2
            dx = abs(point.centerx - center_x) / max(1.0, center_x)
            dy = abs(point.centery - center_y) / max(1.0, center_y)
            distance_factor = max(dx, dy)
            final_volume = max(0.0, min(1.0, volume * (1.0 - distance_factor)))
        sound.set_volume(final_volume)
        sound.play()

    def play_music(self, path, volume=0.45, loops=-1):
        if self.music is None:
            return
        self.music.set_volume(volume)
        self.music.set_state(MusicState.EXPLORE)

    def stop_music(self):
        if self.music is None:
            return
        self.music.stop()

    def pause_music(self):
        if self.music is None:
            return
        self.music.set_state(MusicState.PAUSE)

    def resume_music(self):
        if self.music is None:
            return
        self.music.set_state(MusicState.EXPLORE)


sound_manager = SoundManager()
