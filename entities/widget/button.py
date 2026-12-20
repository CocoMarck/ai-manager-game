import pygame

from entities.widget.label import Label
from entities.widget.widget import Widget


class Button(Widget):
    """Boton con Label bindeado y callback de click."""

    def __init__(self, text, position=(0, 0), font=None, color=(240, 240, 240), size=24, padding=(12, 6)):
        self._padding = tuple(padding)
        self._label = Label(text, position=(0, 0), font=font, color=color, size=size)
        width = self._label.rect.width + self._padding[0] * 2
        height = self._label.rect.height + self._padding[1] * 2
        surf = pygame.Surface((max(1, width), max(1, height)), pygame.SRCALPHA)
        super().__init__(position=position, surf=surf)
        self.bind(self._label)
        self._using_by_click = []
        self._was_pressed = False
        self._pressed = False
        self._base_color = (45, 45, 60, 220)
        self._hover_color = (70, 70, 95, 230)
        self._border_color = (180, 180, 200, 255)
        self._draw_background()

    @property
    def label(self):
        return self._label

    def _draw_background(self):
        color = self._hover_color if self.hover else self._base_color
        self.image.fill(color)
        pygame.draw.rect(self.image, self._border_color, self.image.get_rect(), 1)

    def connect(self, function):
        self._using_by_click.append(function)
        return function

    def set_text(self, text):
        self._label.set_text(text)
        width = self._label.rect.width + self._padding[0] * 2
        height = self._label.rect.height + self._padding[1] * 2
        self.save_surf(pygame.Surface((max(1, width), max(1, height)), pygame.SRCALPHA))
        self._draw_background()
        return self

    def handle_event(self, event, mouse_pos):
        inside = bool(self.rect.collidepoint(mouse_pos))
        if inside != self.hover:
            self.hover = inside
            self._draw_background()
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and inside:
            self._pressed = True
            self._was_pressed = True
            return True
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self._pressed and inside:
                self._was_pressed = False
                for function in list(self._using_by_click):
                    function()
                self._pressed = False
                return True
            self._pressed = False
        return False

    def update(self, dt):
        return None

    def draw(self, surface):
        if not self.visible:
            return
        surface.blit(self.image, self.rect)
        self._label.rect.topleft = (self.rect.x + self._padding[0], self.rect.y + self._padding[1])
        self._label.draw(surface)
