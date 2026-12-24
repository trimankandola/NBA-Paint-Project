"""The painting tools. Positions are in canvas coordinates.

A stroke lasts from pressing the mouse button to letting it go:
    select  the tool was picked in the toolbar
    begin   the stroke reached the canvas
    move    the mouse moved over the canvas (also called once right after begin)
    draw    once per frame if the mouse moved, for work too slow to do on every move
    tick    every frame while the button is held over the canvas

Comments marked PLAN 2 are bugs of the original that are kept for now.
"""
from math import hypot
from random import randint

from pygame import Rect, Surface, draw, transform

from . import effects
from .layout import CANVAS

WHITE = (255, 255, 255)
MAGENTA = (255, 0, 255)


def trail(surface, colour, start, end, radius):
    """Circles all the way from start to end, so fast strokes have no gaps."""
    dx, dy = end[0] - start[0], end[1] - start[1]
    distance = int(hypot(dx, dy))
    for i in range(distance):
        centre = (start[0] + i * dx // distance, start[1] + i * dy // distance)
        draw.circle(surface, colour, centre, radius)


class Tool:
    def select(self, app): pass
    def begin(self, app, pos): pass
    def move(self, app, last, pos): pass
    def draw(self, app): pass
    def tick(self, app, pos): pass


class Pencil(Tool):
    def move(self, app, last, pos):
        draw.line(app.canvas, app.colour, last, pos)


class Brush(Tool):
    def move(self, app, last, pos):
        trail(app.canvas, app.colour, last, pos, app.thickness)


class Eraser(Tool):
    def move(self, app, last, pos):
        trail(app.canvas, WHITE, last, pos, app.thickness)


class Spray(Tool):
    DOT = 0  # PLAN 2: pygame 2 paints nothing for radius 0, it should be 1

    def tick(self, app, pos):
        size = app.thickness
        x, y = randint(-size, size), randint(-size, size)
        if hypot(x, y) < size:
            draw.circle(app.canvas, app.colour, (pos[0] + x, pos[1] + y), self.DOT)


class Highlighter(Tool):
    """Paints on a see-through layer, so one stroke never darkens itself."""

    def begin(self, app, pos):
        self.base = app.canvas.copy()
        self.layer = Surface((CANVAS.width, 675)).convert()  # PLAN 2: should be 700 high
        self.layer.set_alpha(55)
        self.layer.set_colorkey(MAGENTA)
        self.layer.fill(MAGENTA)

    def move(self, app, last, pos):
        trail(self.layer, app.colour, last, pos, app.thickness)

    def draw(self, app):
        app.canvas.blit(self.base, (0, 0))
        app.canvas.blit(self.layer, (0, 0))


class Fill(Tool):
    def move(self, app, last, pos):
        effects.flood_fill(app.canvas, pos, app.colour)


class Eyedropper(Tool):
    def move(self, app, last, pos):
        app.set_colour(app.canvas.get_at(pos))


class Once(Tool):
    """Does one thing to the whole canvas per click."""

    def __init__(self, action):
        self.action = action

    def begin(self, app, pos):
        self.action(app)


class Drag(Tool):
    """Stretches something from where the stroke began to the mouse."""

    def begin(self, app, pos):
        self.base = app.canvas.copy()
        self.origin = pos

    def move(self, app, last, pos):
        self.end = pos

    def draw(self, app):
        app.canvas.blit(self.base, (0, 0))
        self.paint(app, self.origin, self.end)

    def paint(self, app, origin, end):
        raise NotImplementedError

    @staticmethod
    def box(origin, end):
        (ox, oy), (x, y) = origin, end
        if x == ox or y == oy:
            return Rect(x, y, 0, 0)
        return Rect(min(x, ox), min(y, oy), abs(x - ox), abs(y - oy))


class Line(Drag):
    def paint(self, app, origin, end):
        draw.line(app.canvas, app.colour, origin, end)
        trail(app.canvas, app.colour, origin, end, app.thickness)


class FillOval(Drag):
    def paint(self, app, origin, end):
        draw.ellipse(app.canvas, app.colour, self.box(origin, end))


class FillRect(Drag):
    def paint(self, app, origin, end):
        draw.rect(app.canvas, app.colour, self.box(origin, end))


class DrawOval(Drag):
    def paint(self, app, origin, end):
        (ox, oy), (x, y) = origin, end
        # PLAN 2: this mixes up x and y, so ovals dragged upwards come out solid.
        height = max(y, oy) - min(x + CANVAS.x, oy)
        solid = app.thickness * 2 > min(abs(x - ox), height)
        draw.ellipse(app.canvas, app.colour, self.box(origin, end), 0 if solid else app.thickness)


class DrawRect(Drag):
    def paint(self, app, origin, end):
        (ox, oy), (x, y) = origin, end
        size, half = app.thickness, app.thickness // 2
        draw.rect(app.canvas, app.colour, self.box(origin, end), size)
        # PLAN 2: these two lines stick out of the rectangle.
        draw.line(app.canvas, app.colour, (ox - half, oy - half),
                  (ox + abs(x - ox) + half, oy - half), size)
        draw.line(app.canvas, app.colour, (ox - half, y + half), (x + half, y + half), size)


class Picture(Drag):
    """An uploaded picture."""

    def __init__(self, image):
        self.image = image

    def paint(self, app, origin, end):
        box = self.box(origin, end)
        app.canvas.blit(transform.scale(self.image, box.size), box)


class Stamp(Picture):
    placed = False

    def select(self, app):
        self.placed = False

    def begin(self, app, pos):
        # PLAN 2: a second drag resizes the first stamp until it is picked again.
        if not self.placed:
            super().begin(app, pos)
            self.placed = True


def make_tools(backgrounds, stamps):
    """Every tool by name, with the file name of its icon."""
    tools = {
        "pencil": (Pencil(), "pencil"),
        "eraser": (Eraser(), "eraser"),
        "brush": (Brush(), "paintbrush"),
        "spray": (Spray(), "spraypaint"),
        "filloval": (FillOval(), "filloval"),
        "fillrect": (FillRect(), "fillrect"),
        "drawoval": (DrawOval(), "drawoval"),
        "drawrect": (DrawRect(), "drawrect"),
        "line": (Line(), "drawline"),
        "fill": (Fill(), "fill"),
        "highlighter": (Highlighter(), "highlighter"),
        "eyedropper": (Eyedropper(), "eyedropper"),
        "clear": (Once(lambda app: app.canvas.fill(WHITE)), "clear"),
        "backcolour": (Once(lambda app: app.canvas.fill(app.colour)), "bchanger"),
        "invert": (Once(lambda app: effects.invert(app.canvas)), "inverted"),
        "pixelate": (Once(lambda app: effects.pixelate(app.canvas)), "pixelated"),
        "greyscale": (Once(lambda app: effects.greyscale(app.canvas)), "b&w"),
        "sepia": (Once(lambda app: effects.sepia(app.canvas)), "sepia"),
    }
    for i, image in enumerate(backgrounds):
        tools[f"background{i}"] = (Once(lambda app, image=image: app.canvas.blit(image, (0, 0))), "drawpic")
    for i, image in enumerate(stamps):
        tools[f"stamp{i}"] = (Stamp(image), "drawpic")
    return tools
