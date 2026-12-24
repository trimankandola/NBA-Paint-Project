"""A window of any size. The app paints on a fixed-size view that is scaled to fit."""
import os

# Ask Windows for real pixels, so the picture stays sharp on scaled displays.
os.environ.setdefault("SDL_WINDOWS_DPI_AWARENESS", "permonitorv2")

import pygame as pg  # noqa: E402

from .layout import VIEW  # noqa: E402

MARGIN = (18, 20, 28)


class Window:
    def __init__(self, size=None):
        self.size = size or self.best_size()
        self.fullscreen = False
        pg.display.set_mode(self.size, pg.RESIZABLE)
        pg.display.set_caption("NBA PAINT PROGRAM")

    @staticmethod
    def best_size():
        """As big as fits, leaving room for the title bar and the taskbar."""
        width, height = pg.display.get_desktop_sizes()[0]
        scale = min(width * 0.95 / VIEW[0], height * 0.85 / VIEW[1])
        return int(VIEW[0] * scale), int(VIEW[1] * scale)

    def toggle_fullscreen(self):
        self.fullscreen = not self.fullscreen
        if self.fullscreen:
            self.size = pg.display.get_window_size()
            pg.display.set_mode(pg.display.get_desktop_sizes()[0], pg.FULLSCREEN)
        else:
            pg.display.set_mode(self.size, pg.RESIZABLE)

    @staticmethod
    def placement():
        """Where the view goes in the window: centred, keeping its shape."""
        width, height = pg.display.get_surface().get_size()
        scale = min(width / VIEW[0], height / VIEW[1])
        size = max(1, round(VIEW[0] * scale)), max(1, round(VIEW[1] * scale))
        return pg.Rect(((width - size[0]) // 2, (height - size[1]) // 2), size)

    def show(self, view):
        surface = pg.display.get_surface()
        place = self.placement()
        if place.size == VIEW:
            surface.blit(view, place)
        else:
            if place.size != surface.get_size():
                surface.fill(MARGIN)
            pg.transform.smoothscale(view, place.size, surface.subsurface(place))
        pg.display.flip()

    def to_view(self, pos):
        place = self.placement()
        return ((pos[0] - place.x) * VIEW[0] // place.width,
                (pos[1] - place.y) * VIEW[1] // place.height)
