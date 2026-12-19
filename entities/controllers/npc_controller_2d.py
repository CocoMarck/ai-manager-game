from entities.area_2d import Area2D
from entities.controllers.person_controller_2d import PersonController2D
from helpers.input_map import InputMap
from settings import ENEMY_ATTACK_RANGE, ENEMY_VISION_RANGE


class NpcController2D(PersonController2D):
    """IA simple: patrulla, persigue y ataca."""

    def __init__(self, person=None):
        self.direction = 1
        self.patrol_timer = 0.0
        self.target = None
        self.dt = 0.0
        self.vision = None
        super().__init__(person)
        if self.vision is None:
            self.vision = Area2D(self.rect.copy(), parent=self)
            self.bind(self.vision)
        if person is not None:
            self.sync_to_person()

    def attach_person(self, person):
        super().attach_person(person)
        self.sync_to_person()

    def sync_to_person(self):
        person = self.person
        if person is None:
            return
        if self.vision is None:
            self.vision = Area2D(person.rect.copy(), parent=self)
            self.bind(self.vision)
        vision_range = getattr(person, "vision_range", ENEMY_VISION_RANGE)
        self.vision.rect = person.rect.inflate(vision_range, 120)
        self.vision.rect.center = person.rect.center
        self.rect.center = person.rect.center

    def get_input_map(self, frame=None):
        self._ensure_person()
        input_map = InputMap()
        person = self.person
        target = self.target
        dt = self.dt
        if person.dead:
            return input_map

        self.sync_to_person()
        on_ground = frame.on_ground if frame is not None else person.on_ground
        attack_range = getattr(person, "attack_distance", ENEMY_ATTACK_RANGE)

        # Usa vision (Area2D) cuando hay target.
        if target is not None and not getattr(target, "dead", False):
            visible = target in self.vision.update_detection([target])
            if visible:
                dx = target.rect.centerx - person.rect.centerx
                dy = abs(target.rect.centery - person.rect.centery)
                distance = abs(dx)
                if distance > 10:
                    input_map.move_left = dx < 0
                    input_map.move_right = dx > 0
                if distance <= attack_range and dy < 90:
                    input_map.attack = True
                # Salto simple si el jugador esta arriba.
                if target.rect.centery < person.rect.centery - 40 and on_ground:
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


# Compatibilidad con nombre anterior.
NpcController = NpcController2D
