from pathlib import Path

import pygame


class SoundManager:
    """Carga y reproduce SFX/musica."""

    def __init__(self):
        self.enabled = False
        self.sounds = {}
        self.music_loaded = False

    def init(self):
        # Inicializa mixer; si falla no rompe el juego.
        if self.enabled:
            return
        if pygame.mixer.get_init() is None:
            pygame.mixer.init()
        self.enabled = True

    def load_sfx(self, base_dir="resources/audio/sfx"):
        # Carga efectos por nombre de archivo.
        if not self.enabled:
            return
        base = Path(base_dir)
        if not base.exists():
            return
        for path in base.glob("*.wav"):
            self.sounds[path.stem] = pygame.mixer.Sound(str(path))

    def play(self, name, volume=0.7):
        # Reproduce un SFX si existe.
        if not self.enabled:
            return
        sound = self.sounds.get(name)
        if sound is None:
            return
        sound.set_volume(volume)
        sound.play()

    def play_music(self, path, volume=0.45, loops=-1):
        # Reproduce musica en loop.
        if not self.enabled:
            return
        music_path = Path(path)
        if not music_path.exists():
            return
        pygame.mixer.music.load(str(music_path))
        pygame.mixer.music.set_volume(volume)
        pygame.mixer.music.play(loops)
        self.music_loaded = True

    def stop_music(self):
        if not self.enabled or not self.music_loaded:
            return
        pygame.mixer.music.stop()

    def pause_music(self):
        if not self.enabled or not self.music_loaded:
            return
        pygame.mixer.music.pause()

    def resume_music(self):
        if not self.enabled or not self.music_loaded:
            return
        pygame.mixer.music.unpause()


sound_manager = SoundManager()
