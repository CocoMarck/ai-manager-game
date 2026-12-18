from controllers.person_controller import PersonController
from settings import ENEMY_ATTACK_RANGE, ENEMY_VISION_RANGE
from unordered.input_map import InputMap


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

        frame = getattr(person, "_last_frame", None)
        on_ground = frame.on_ground if frame is not None else person.on_ground
        vision_range = getattr(person, "vision_range", ENEMY_VISION_RANGE)
        attack_range = getattr(person, "attack_distance", ENEMY_ATTACK_RANGE)

        # Si hay objetivo cerca, lo persigue.
        if target is not None and not getattr(target, "dead", False):
            dx = target.rect.centerx - person.rect.centerx
            dy = abs(target.rect.centery - person.rect.centery)
            distance = abs(dx)
            if distance < vision_range and dy < 120:
                if distance > 10:
                    input_map.move_left = dx < 0
                    input_map.move_right = dx > 0
                if distance <= attack_range:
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
