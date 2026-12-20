import sys
from pathlib import Path

import pygame

from core.audio.ambient_sound import AmbientSound
from core.audio.music_config import MusicConfig
from core.audio.music_sound import MusicSound
from core.audio.music_state import MusicState
from core.map_loader import GameMap
from entities.controllers.npc_controller_2d import NpcController2D
from entities.controllers.player_controller_2d import PlayerController2D
from entities.widget.canvas_2d import Canvas2D
from entities.widget.label import Label
from helpers.camera_follow import CameraFollow
from settings import (
    BACKGROUND_FILE,
    BACKGROUND_TINT,
    COLOR_BG,
    COLOR_HEALTH,
    COLOR_HEALTH_BG,
    COLOR_SHIELD,
    COLOR_TEXT,
    COLOR_VICTORY,
    FPS,
    MAP_FILE,
    MUSIC_CONFIG_FILE,
    PLAYER_LIVES,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    SFX_DIR,
    TILE_SIZE,
    TITLE,
)
from z_unordered.sound_manager import sound_manager


class Game:
    """Juego principal."""

    def __init__(self):
        pygame.init()
        sound_manager.init()
        sound_manager.load_sfx(SFX_DIR)
        self.music_sound = MusicSound(sound_manager.music_channel, MusicConfig.from_toml(MUSIC_CONFIG_FILE))
        self.ambient_sound = AmbientSound(sound_manager.ambient_channel)
        sound_manager.bind_backgrounds(self.music_sound, self.ambient_sound)
        pygame.display.set_caption(TITLE)
        icon_path = "resources/icons/logo.png"
        if Path(icon_path).exists():
            pygame.display.set_icon(pygame.image.load(icon_path))
        self.window = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.RESIZABLE)
        self.screen = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()
        self.running = True
        self.state = "playing"  # playing | victory | game_over
        self._restart_timer = 0.0
        self._view_scale = 1.0
        self._view_offset = (0, 0)
        self.camera = None
        self.background = self._load_background()
        self.canvas = self._build_hud()
        self.load_world()
        self.music_sound.set_state(MusicState.EXPLORE)

    def _build_hud(self):
        canvas = Canvas2D((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.hud_hp = Label("HP: 0", position=(16, 12), size=24)
        self.hud_lives = Label("Vidas: 0", position=(16, 38), size=24)
        self.hud_music = Label("Musica: explore", position=(SCREEN_WIDTH - 16, 12), size=20)
        self.hud_music.top_right((SCREEN_WIDTH - 16, 12))
        controls_text = "Mover: A/D o Flechas  Saltar: W/Space  Agacharse: S  Atacar: J  Defender: K  Agarrar: E"
        self.hud_controls = Label(controls_text, position=(16, SCREEN_HEIGHT - 26), size=18)
        self.hud_message = Label("", font=pygame.font.Font(None, 56), color=COLOR_VICTORY)
        self.hud_submessage = Label("", font=pygame.font.Font(None, 24), color=COLOR_TEXT)
        self.hud_message.visible = False
        self.hud_submessage.visible = False
        for widget in (
            self.hud_hp,
            self.hud_lives,
            self.hud_music,
            self.hud_controls,
            self.hud_message,
            self.hud_submessage,
        ):
            canvas.bind_widget(widget)
        return canvas

    def _load_background(self):
        # Carga fondo B/N y aplica tinte (por defecto azul cielo clarito).
        path = Path(BACKGROUND_FILE)
        if not path.exists():
            return None
        image = pygame.image.load(str(path))
        if pygame.display.get_surface() is not None:
            image = image.convert_alpha()
        image = pygame.transform.smoothscale(image, (SCREEN_WIDTH, SCREEN_HEIGHT))
        tint = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        tint.fill((*BACKGROUND_TINT, 255))
        image.blit(tint, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        return image

    def load_world(self):
        # Carga mapa y conecta controladores.
        self.game_map = GameMap(MAP_FILE).load()
        self.player = self.game_map.player
        self.player.lives = PLAYER_LIVES
        self.player.spawn()
        self.player.set_controller(PlayerController2D(self.player))

        self.solids = self.game_map.solids
        self.enemies = self.game_map.enemies
        self.dropped_items = self.game_map.items
        self.victory_areas = self.game_map.victory_areas
        self.effects = pygame.sprite.Group()
        self.hurtboxes = pygame.sprite.Group()

        for enemy in self.enemies:
            enemy.set_controller(NpcController2D(enemy))

        world_w = max(self.game_map.width, SCREEN_WIDTH)
        world_h = max(self.game_map.height, SCREEN_HEIGHT)
        self.camera = CameraFollow((SCREEN_WIDTH, SCREEN_HEIGHT), (world_w, world_h))
        self.camera.set_target(self.player)
        self.camera.set_limits(0, -TILE_SIZE * 4, world_w, world_h + TILE_SIZE * 2)
        sound_manager.set_camera(self.camera)
        self.player.bind_audio(sound_manager)
        for enemy in self.enemies:
            enemy.bind_audio(sound_manager)

    def reset_for_game_over(self):
        self.load_world()
        self.state = "playing"
        self._restart_timer = 0.0
        self.music_sound.set_state(MusicState.EXPLORE)

    def _canvas_mouse_pos(self, position):
        x = (position[0] - self._view_offset[0]) / self._view_scale
        y = (position[1] - self._view_offset[1]) / self._view_scale
        return (x, y)

    def handle_events(self):
        mouse_pos = self._canvas_mouse_pos(pygame.mouse.get_pos())
        for event in pygame.event.get():
            self.canvas.handle_event(event, mouse_pos)
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                if event.key == pygame.K_r and self.state in ("victory", "game_over"):
                    self.reset_for_game_over()
                if event.key == pygame.K_F11:
                    # Toggle simple de pantalla completa.
                    is_fullscreen = bool(self.window.get_flags() & pygame.FULLSCREEN)
                    if is_fullscreen:
                        self.window = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.RESIZABLE)
                    else:
                        self.window = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)

    def spawn_player_after_death(self):
        # Maneja vidas y respawn.
        self.player.lives -= 1
        sound_manager.play("death")
        if self.player.lives > 0:
            self.player.spawn()
            self.player.set_controller(PlayerController2D(self.player))
        else:
            self.state = "game_over"
            self._restart_timer = 2.0
            self.music_sound.set_state(MusicState.DEATH)

    def handle_player_death_transition(self, player_was_dead):
        # Detecta muerte nueva del jugador y aplica respawn/vidas.
        if player_was_dead or not self.player.dead:
            return False
        if hasattr(self.player, "death_body") and self.player.death_body is not None:
            self.effects.add(self.player.death_body)
        self.spawn_player_after_death()
        return True

    def process_hurtboxes(self, dt):
        # Aplica dano de hurtboxes activas.
        candidates = [self.player, *[e for e in self.enemies if not e.dead]]
        for hurtbox in list(self.hurtboxes):
            hurtbox.tick(dt)
            if not hurtbox.alive():
                continue
            for target in hurtbox.get_targets(candidates):
                if not hasattr(target, "receive_damage"):
                    continue
                direction = 1 if target.rect.centerx >= hurtbox.rect.centerx else -1
                knockback = (direction * 320.0, -220.0)
                damaged = target.receive_damage(hurtbox.damage, knockback)
                if damaged:
                    hurtbox.hit_targets.add(target)

    def update(self, dt):
        max_hp = getattr(self.player, "_max_hp", 1) or 1
        hp_ratio = max(0.0, min(1.0, self.player.hp / max_hp))
        self.music_sound.update(dt, hp_ratio=hp_ratio)
        self.ambient_sound.update(dt)
        self.canvas.update(dt)
        if self.state == "game_over":
            self._restart_timer -= dt
            if self._restart_timer <= 0.0:
                self.reset_for_game_over()
            return
        if self.state != "playing":
            return

        # Actualiza controladores NPC con contexto.
        for enemy in self.enemies:
            if enemy.controller is not None:
                enemy.controller.target = self.player
                enemy.controller.dt = dt
                if hasattr(enemy.controller, "sync_to_person"):
                    enemy.controller.sync_to_person()

        # Actualiza jugador y enemigos.
        player_was_dead = self.player.dead
        current_enemies = list(self.enemies)
        self.player.update(
            dt,
            self.solids,
            dropped_items=self.dropped_items,
            hurtboxes=self.hurtboxes,
            persons=self.enemies,
        )
        if self.handle_player_death_transition(player_was_dead):
            if self.state != "playing":
                return

        for enemy in current_enemies:
            if enemy.dead:
                if hasattr(enemy, "death_body") and enemy.death_body is not None:
                    self.effects.add(enemy.death_body)
                continue
            enemy.update(dt, self.solids, hurtboxes=self.hurtboxes, persons=[self.player])
            if enemy.dead:
                if hasattr(enemy, "death_body") and enemy.death_body is not None:
                    self.effects.add(enemy.death_body)
                continue
            # Dano por contacto simple.
            if not self.player.dead and enemy.rect.colliderect(self.player.rect):
                player_was_dead = self.player.dead
                direction = 1 if self.player.rect.centerx >= enemy.rect.centerx else -1
                self.player.receive_damage(enemy.contact_damage, (direction * 260.0, -180.0))
                if self.handle_player_death_transition(player_was_dead):
                    if self.state != "playing":
                        return

        # Items y efectos.
        for item in list(self.dropped_items):
            if not item.grabbed:
                item.update(dt, self.solids)
        for effect in list(self.effects):
            if hasattr(effect, "update"):
                effect.update(dt, self.solids)

        # Procesar dano de hurtboxes.
        player_was_dead = self.player.dead
        self.process_hurtboxes(dt)
        if self.handle_player_death_transition(player_was_dead):
            if self.state != "playing":
                return

        # Recoge cadaveres de enemigos muertos (incluye muertes por hurtbox).
        for enemy in current_enemies:
            if enemy.dead and hasattr(enemy, "death_body") and enemy.death_body is not None:
                self.effects.add(enemy.death_body)

        # Victoria.
        for area in self.victory_areas:
            if area.is_won_by([self.player]) and not self.player.dead:
                self.state = "victory"
                self.music_sound.set_state(MusicState.VICTORY)
                sound_manager.play("victory")

        # Limpiar enemigos muertos (sin respawn por ahora).
        for enemy in list(self.enemies):
            if enemy.dead and not getattr(enemy, "_pending_respawn", False):
                self.enemies.remove(enemy)
            elif enemy.dead and getattr(enemy, "_pending_respawn", False):
                # Permite respawn futuro si se reactiva manualmente.
                enemy.update(dt, self.solids)
                if not enemy.dead:
                    self.enemies.add(enemy)

        self.camera.set_target(self.player)
        self.camera.update()

    def draw_world(self):
        if self.background is not None:
            self.screen.blit(self.background, (0, 0))
        else:
            self.screen.fill(COLOR_BG)

        # Solidos.
        for solid in self.solids:
            self.screen.blit(solid.image, self.camera.apply(solid))

        # Areas de victoria.
        for area in self.victory_areas:
            if getattr(area, "image", None) is not None:
                self.screen.blit(area.image, self.camera.apply(area))
            else:
                rect = self.camera.apply_rect(area.rect)
                pygame.draw.rect(self.screen, COLOR_VICTORY, rect, 2)

        # Items.
        for item in self.dropped_items:
            self.screen.blit(item.image, self.camera.apply(item))

        # Efectos (cuerpos de muerte).
        for effect in self.effects:
            self.screen.blit(effect.image, self.camera.apply(effect))

        # Enemigos.
        for enemy in self.enemies:
            self.screen.blit(enemy.image, self.camera.apply(enemy))
            self.draw_person_bar(enemy)
            if hasattr(enemy, "draw_shield"):
                enemy.draw_shield(self.screen, self.camera)

        # Jugador.
        if not self.player.dead:
            self.screen.blit(self.player.image, self.camera.apply(self.player))
            self.player.draw_shield(self.screen, self.camera)
            self.draw_person_bar(self.player)

        # Hurtboxes (debug visual ligero).
        for hurtbox in self.hurtboxes:
            rect = self.camera.apply_rect(hurtbox.rect)
            pygame.draw.rect(self.screen, (255, 90, 90), rect, 1)

    def draw_person_bar(self, person):
        # Barra de vida y escudo.
        rect = self.camera.apply_rect(person.rect)
        width = rect.width
        x = rect.x
        y = rect.y - 10
        hp_ratio = max(0.0, min(1.0, person.hp / person._max_hp))
        pygame.draw.rect(self.screen, COLOR_HEALTH_BG, (x, y, width, 5))
        pygame.draw.rect(self.screen, COLOR_HEALTH, (x, y, int(width * hp_ratio), 5))
        if hasattr(person, "_shield_percentage"):
            shield_ratio = max(0.0, min(1.0, person._shield_percentage / person._max_shield_percentage))
            pygame.draw.rect(self.screen, (40, 40, 60), (x, y - 4, width, 3))
            pygame.draw.rect(self.screen, COLOR_SHIELD, (x, y - 4, int(width * shield_ratio), 3))

    def draw_ui(self):
        self.hud_hp.set_text(f"HP: {max(0, int(self.player.hp))}")
        self.hud_lives.set_text(f"Vidas: {self.player.lives}")
        self.hud_music.set_text(f"Musica: {self.music_sound.current_name()}")
        self.hud_music.top_right((SCREEN_WIDTH - 16, 12))

        if self.state == "victory":
            self.hud_message.set_text("VICTORIA")
            self.hud_message.set_color(COLOR_VICTORY)
            self.hud_submessage.set_text("Presiona R para reiniciar o ESC para salir")
            self.hud_message.center_at((SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 20))
            self.hud_submessage.center_at((SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 24))
            self.hud_message.visible = True
            self.hud_submessage.visible = True
        elif self.state == "game_over":
            self.hud_message.set_text("GAME OVER")
            self.hud_message.set_color((255, 100, 100))
            self.hud_submessage.set_text("Reiniciando...")
            self.hud_message.center_at((SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 20))
            self.hud_submessage.center_at((SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 24))
            self.hud_message.visible = True
            self.hud_submessage.visible = True
        else:
            self.hud_message.visible = False
            self.hud_submessage.visible = False

        self.canvas.draw(self.screen)

    def present(self):
        # Escala manteniendo aspecto 16:9.
        window_w, window_h = self.window.get_size()
        scale = min(window_w / SCREEN_WIDTH, window_h / SCREEN_HEIGHT)
        scale = max(0.1, scale)
        target_w = int(SCREEN_WIDTH * scale)
        target_h = int(SCREEN_HEIGHT * scale)
        scaled = pygame.transform.smoothscale(self.screen, (target_w, target_h))
        self.window.fill((0, 0, 0))
        offset_x = (window_w - target_w) // 2
        offset_y = (window_h - target_h) // 2
        self.window.blit(scaled, (offset_x, offset_y))
        self._view_scale = scale
        self._view_offset = (offset_x, offset_y)
        pygame.display.flip()

    def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            # Evita saltos grandes de delta en arrastres de ventana.
            dt = min(dt, 0.05)
            self.handle_events()
            self.update(dt)
            self.draw_world()
            self.draw_ui()
            self.present()

        pygame.quit()
        sys.exit()
