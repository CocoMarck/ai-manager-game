from helpers.animation import Animation


class AnimationController:
    """Controla reproduccion de animaciones por nombre."""

    def __init__(self, animations=None, default_name=None):
        self.animations = {}
        self.default_name = default_name
        self._last_frame_index = 0
        self._last_animation_name = None
        self._count_time = 0.0
        for animation in animations or []:
            self.add(animation)

    def add(self, animation):
        if not isinstance(animation, Animation):
            raise Exception("AnimationController.add espera Animation")
        self.animations[animation.name] = animation
        if self.default_name is None:
            self.default_name = animation.name

    def play(self, dt, name=None):
        # Reproduce animacion; si no existe usa default.
        selected_name = name if name in self.animations else self.default_name
        if selected_name is None or selected_name not in self.animations:
            raise Exception("AnimationController no tiene animaciones")
        animation = self.animations[selected_name]

        if self._last_animation_name != selected_name:
            self._last_animation_name = selected_name
            self._last_frame_index = 0
            self._count_time = 0.0
        else:
            self._count_time += max(0.0, dt)
            frame_duration = animation.speed if animation.speed > 0 else 0.1
            while self._count_time >= frame_duration and len(animation.frames) > 0:
                self._count_time -= frame_duration
                self._last_frame_index = (self._last_frame_index + 1) % len(animation.frames)

        if not animation.frames:
            raise Exception(f"Animation '{selected_name}' no tiene frames")
        index = min(self._last_frame_index, len(animation.frames) - 1)
        return animation.frames[index]
