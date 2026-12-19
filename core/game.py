import sys
from pathlib import Path

import pygame

from entities.controllers.npc_controller_2d import NpcController2D
from entities.controllers.player_controller_2d import PlayerController2D
from core.map_loader import GameMap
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
    MUSIC_FILE,
    PLAYER_LIVES,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    SFX_DIR,
    TILE_SIZE,
    TITLE,
)
from unordered.sound_manager import sound_manager


class Game:
    """Juego principal."""

    def __init__(self):
        pygame.init()
        sound_manager.init()
        sound_manager.load_sfx(SFX_DIR)
        pygame.display.set_caption(TITLE)
        icon_path = "resources/images/icon.png"
        if Path(icon_path).exists():
            pygame.display.set_icon(pygame.image.load(icon_path))
        self.window = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.RESIZABLE)
        self.screen = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 28)
        self.big_font = pygame.font.Font(None, 56)
        self.running = True
        self.state = "playing"  # playing | victory | game_over
        self.camera = None
        self.background = self._load_background()
        self.load_world()
        sound_manager.play_music(MUSIC_FILE)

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
        sound_manager.play_music(MUSIC_FILE)

    def handle_events(self):
        for event in pygame.event.get():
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
            # Al perder todas las vidas, reiniciar juego.
            self.reset_for_game_over()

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
                sound_manager.stop_music()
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
        # HUD basico.
        hp_text = self.font.render(f"HP: {max(0, int(self.player.hp))}", True, COLOR_TEXT)
        lives_text = self.font.render(f"Vidas: {self.player.lives}", True, COLOR_TEXT)
        controls = self.font.render("Mover: A/D o Flechas  Saltar: W/Space  Agacharse: S  Atacar: J  Defender: K  Agarrar: E", True, COLOR_TEXT)
        self.screen.blit(hp_text, (16, 12))
        self.screen.blit(lives_text, (16, 36))
        self.screen.blit(controls, (16, SCREEN_HEIGHT - 28))

        if self.state == "victory":
            msg = self.big_font.render("VICTORIA", True, COLOR_VICTORY)
            sub = self.font.render("Presiona R para reiniciar o ESC para salir", True, COLOR_TEXT)
            self.screen.blit(msg, msg.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 20)))
            self.screen.blit(sub, sub.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 24)))
        elif self.state == "game_over":
            msg = self.big_font.render("GAME OVER", True, (255, 100, 100))
            sub = self.font.render("Reiniciando...", True, COLOR_TEXT)
            self.screen.blit(msg, msg.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 20)))
            self.screen.blit(sub, sub.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 24)))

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
