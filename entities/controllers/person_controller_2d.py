from entities.node_2d import Node2D
from helpers.input_map import InputMap


class PersonController2D(Node2D):
    """Controlador base de un Person."""

    def __init__(self, person=None):
        super().__init__(position=(0, 0), size=(1, 1), color=(0, 0, 0, 0))
        self._person = None
        if person is not None:
            self.attach_person(person)

    @property
    def person(self):
        return self._person

    @person.setter
    def person(self, value):
        self._person = value

    def attach_person(self, person):
        # Asocia controlador a un Person.
        self._person = person
        if person is not None and hasattr(person, "rect"):
            self.rect.center = person.rect.center

    def _ensure_person(self):
        # Valida que el controlador este asociado a un Person.
        if self._person is None:
            raise Exception("PersonController2D requiere estar dentro de un Person")

    def get_input_map(self, frame=None):
        self._ensure_person()
        return InputMap()


# Compatibilidad con nombre anterior.
PersonController = PersonController2D
