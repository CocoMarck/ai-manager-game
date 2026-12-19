import pygame

from controllers.person_controller import PersonController
from helpers.input_map import InputMap


class PlayerController(PersonController):
    """Controlador por teclado."""

    def __init__(self, person=None):
        super().__init__(person)

    def get_input_map(self, frame=None):
        self._ensure_person()
        keys = pygame.key.get_pressed()
        return InputMap(
            move_right=keys[pygame.K_RIGHT] or keys[pygame.K_d],
            move_left=keys[pygame.K_LEFT] or keys[pygame.K_a],
            move_down=keys[pygame.K_DOWN] or keys[pygame.K_s],
            move_up=keys[pygame.K_UP] or keys[pygame.K_w],
            walk=keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT],
            jump=keys[pygame.K_SPACE] or keys[pygame.K_w] or keys[pygame.K_UP],
            grab=keys[pygame.K_e],
            attack=keys[pygame.K_j],
            defend=keys[pygame.K_k],
        )
