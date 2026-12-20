import pygame

from entities.widget.widget import Widget


class Canvas2D(Widget):
    """Canvas de interfaz que dibuja widgets encima del mundo."""

    def __init__(self, size=(1280, 720), position=(0, 0)):
        surf = pygame.Surface(size, pygame.SRCALPHA)
        super().__init__(position=position, surf=surf)
        self._widgets = []

    def bind_widget(self, widget):
        self.bind(widget)
        self._widgets.append(widget)
        return widget

    def remove_widget(self, widget):
        self.unbind(widget)
        if widget in self._widgets:
            self._widgets.remove(widget)
        return widget

    def clear(self):
        for widget in list(self._widgets):
            self.unbind(widget)
        self._widgets.clear()

    def handle_event(self, event, mouse_pos):
        if not self.enabled or not self.visible:
            return False
        super().handle_event(event, mouse_pos)
        for widget in reversed(self._widgets):
            if not widget.enabled or not widget.visible:
                continue
            if not hasattr(widget, "handle_event"):
                continue
            if widget.handle_event(event, mouse_pos):
                return True
        return False

    def update(self, dt):
        for widget in self._widgets:
            if hasattr(widget, "update"):
                widget.update(dt)

    def draw(self, surface):
        if not self.visible:
            return
        self.image.fill((0, 0, 0, 0))
        for widget in self._widgets:
            if widget.visible and hasattr(widget, "draw"):
                widget.draw(self.image)
        surface.blit(self.image, self.rect)
