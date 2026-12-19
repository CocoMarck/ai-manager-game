from helpers.input_map import InputMap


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

    def get_input_map(self, frame=None):
        self._ensure_person()
        return InputMap()
