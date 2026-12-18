from pathlib import Path

import pygame


class SoundManager:
    """Carga y reproduce SFX/musica."""

    def __init__(self):
        self.enabled = False
        self.sounds = {}
        self.music_loaded = False
        self.camera = None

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

    def set_camera(self, camera):
        # Guarda camara para calculo de audio 2D.
        self.camera = camera

    def get_sound(self, name):
        return self.sounds.get(name)

    def create_audio_stack(self, source=None, names=None, base_volume=1.0):
        # Crea un AudioStack2D con sonidos precargados.
        from unordered.audio_stack_2d import AudioStack2D

        stack = AudioStack2D(camera=self.camera, source=source)
        selected = names if names is not None else self.sounds.keys()
        for name in selected:
            sound = self.sounds.get(name)
            if sound is not None:
                stack.add(name, sound, base_volume=base_volume)
        return stack

    def play(self, name, volume=0.7, source=None):
        # Reproduce un SFX; si hay source+camara usa volumen espacial.
        if not self.enabled:
            return
        sound = self.sounds.get(name)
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
