from entities.node_2d import Node2D


class Animation2D(Node2D):
    """Nodo visual animado."""

    def __init__(self, animation_controller, default_name, position=(0, 0)):
        self.animation_controller = animation_controller
        self.default_name = default_name
        frame = self.animation_controller.play(0.0, default_name)
        super().__init__(position=position, surf=frame)

    def play(self, dt, name=None):
        # Actualiza frame actual segun animacion.
        frame = self.animation_controller.play(dt, name or self.default_name)
        self.save_surf(frame)
        return frame
