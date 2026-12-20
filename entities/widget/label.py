import pygame

from entities.widget.widget import Widget


class Label(Widget):
    """Texto simple dibujado en su propia superficie."""

    def __init__(self, text, position=(0, 0), font=None, color=(240, 240, 240), size=24):
        self.font = font if font is not None else pygame.font.Font(None, size)
        self.color = color
        self._text = ""
        surf = self._render("")
        super().__init__(position=position, surf=surf)
        self.set_text(text)

    def _render(self, text):
        return self.font.render(str(text), True, self.color)

    @property
    def text(self):
        return self._text

    def set_text(self, text):
        value = str(text)
        if value == self._text:
            return self
        self._text = value
        self.save_surf(self._render(value))
        return self

    def set_color(self, color):
        if color == self.color:
            return self
        self.color = color
        self.save_surf(self._render(self._text))
        return self
