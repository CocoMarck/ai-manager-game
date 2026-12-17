import pygame

from input_map import InputMap
from settings import ENEMY_ATTACK_RANGE, ENEMY_VISION_RANGE


class PersonController:
    """Controlador base de un Person."""

    def __init__(self, person=None):
        self.person = person
        if person is not None:
            person.controller = self

    def _ensure_person(self):
        # Valida que el controlador este asociado a un Person.
        if self.person is None:
            raise Exception("PersonController requiere estar dentro de un Person")

    def get_input_map(self):
        self._ensure_person()
        return InputMap()


class NpcController(PersonController):
    """IA simple: patrulla, persigue y ataca."""

    def __init__(self, person=None):
        super().__init__(person)
        self.direction = 1
        self.patrol_timer = 0.0
        self.target = None
        self.dt = 0.0

    def get_input_map(self):
        self._ensure_person()
        input_map = InputMap()
        person = self.person
        target = self.target
        dt = self.dt
        if person.dead:
            return input_map

        # Si hay objetivo cerca, lo persigue.
        if target is not None and not getattr(target, "dead", False):
            dx = target.rect.centerx - person.rect.centerx
            dy = abs(target.rect.centery - person.rect.centery)
            distance = abs(dx)
            if distance < ENEMY_VISION_RANGE and dy < 120:
                if distance > 10:
                    input_map.move_left = dx < 0
                    input_map.move_right = dx > 0
                if distance <= ENEMY_ATTACK_RANGE:
                    input_map.attack = True
                # Salto simple si el jugador esta arriba.
                if target.rect.centery < person.rect.centery - 40 and person.on_ground:
                    input_map.jump = True
                return input_map

        # Patrulla basica.
        self.patrol_timer -= dt
        if self.patrol_timer <= 0:
            self.direction *= -1
            self.patrol_timer = 1.2
        input_map.move_left = self.direction < 0
        input_map.move_right = self.direction > 0
        return input_map


class PlayerController(PersonController):
    """Controlador por teclado."""

    def __init__(self, person=None):
        super().__init__(person)

    def get_input_map(self):
        self._ensure_person()
        keys = pygame.key.get_pressed()
        return InputMap(
            move_right=keys[pygame.K_RIGHT] or keys[pygame.K_d],
            move_left=keys[pygame.K_LEFT] or keys[pygame.K_a],
            move_down=keys[pygame.K_DOWN] or keys[pygame.K_s],
            move_up=keys[pygame.K_UP] or keys[pygame.K_w],
            jump=keys[pygame.K_SPACE] or keys[pygame.K_w] or keys[pygame.K_UP],
            grab=keys[pygame.K_e],
            attack=keys[pygame.K_j],
            defend=keys[pygame.K_k],
        )
