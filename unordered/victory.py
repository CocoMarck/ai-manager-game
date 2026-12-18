from unordered.area import Area


class Victory(Area):
    """Area de victoria para un Person controlado por PlayerController."""

    def is_won_by(self, candidates):
        # Gana si un Person con PlayerController esta dentro.
        from controllers.player_controller import PlayerController
        from entities.person import Person

        for obj in self.update_detection(candidates):
            if not isinstance(obj, Person):
                continue
            if isinstance(obj.controller, PlayerController):
                return True
        return False
