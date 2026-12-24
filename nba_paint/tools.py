"""The painting tools. Positions are in canvas coordinates.

A stroke lasts from pressing the mouse button to letting it go:
    begin   the button went down on the canvas
    move    the mouse moved (also called once right after begin)
    draw    once per frame if the mouse moved, for work too slow to do on every move
    tick    every frame while the button is held
"""
from math import atan2, cos, hypot, pi, sin
from random import uniform

from pygame import Rect, Surface, draw

from . import effects
from .floating import Floating, TextBox

WHITE = (255, 255, 255)
MAGENTA = (255, 0, 255)


def trail(surface, colour, start, end, radius):
    """Circles all the way from start to end, so fast strokes have no gaps."""
    dx, dy = end[0] - start[0], end[1] - start[1]
    distance = max(1, int(hypot(dx, dy)))
    for i in range(distance + 1):
        centre = (start[0] + i * dx // distance, start[1] + i * dy // distance)
        draw.circle(surface, colour, centre, radius)


class Tool:
    shows_size = False  # draw a circle the size of the brush around the mouse

    def begin(self, app, pos): pass
    def move(self, app, last, pos): pass
    def draw(self, app): pass
    def tick(self, app, pos): pass


class Pencil(Tool):
    def move(self, app, last, pos):
        draw.line(app.canvas, app.colour, last, pos)


class Brush(Tool):
    shows_size = True

    def move(self, app, last, pos):
        trail(app.canvas, app.colour, last, pos, app.thickness)


class Eraser(Tool):
    shows_size = True

    def move(self, app, last, pos):
        trail(app.canvas, WHITE, last, pos, app.thickness)


class Spray(Tool):
    shows_size = True

    def tick(self, app, pos):
        for _ in range(4 + app.thickness):
            angle, distance = uniform(0, 2 * pi), uniform(0, app.thickness)
            dot = pos[0] + round(distance * cos(angle)), pos[1] + round(distance * sin(angle))
            draw.circle(app.canvas, app.colour, dot, 1)


class Highlighter(Tool):
    """Paints on a see-through layer, so one stroke never darkens itself."""
    shows_size = True

    def begin(self, app, pos):
        self.base = app.canvas.copy()
        self.layer = Surface(app.canvas.get_size()).convert()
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
        if app.canvas.get_rect().collidepoint(pos):
            effects.flood_fill(app.canvas, pos, app.colour)


class Eyedropper(Tool):
    def move(self, app, last, pos):
        if app.canvas.get_rect().collidepoint(pos):
            app.set_colour(app.canvas.get_at(pos))


class Once(Tool):
    """Does one thing to the whole canvas per click."""

    def __init__(self, action):
        self.action = action

    def begin(self, app, pos):
        self.action(app.canvas, app.colour)


class Drag(Tool):
    """Stretches a shape from where the stroke began to the mouse."""

    def begin(self, app, pos):
        self.base = app.canvas.copy()
        self.origin = pos

    def move(self, app, last, pos):
        self.end = pos

    def draw(self, app):
        app.canvas.blit(self.base, (0, 0))
        end = self.straighten(self.origin, self.end) if app.shift_held() else self.end
        self.paint(app, self.origin, end)

    def paint(self, app, origin, end):
        raise NotImplementedError

    @staticmethod
    def straighten(origin, end):
        """With Shift held: make the box a perfect square."""
        dx, dy = end[0] - origin[0], end[1] - origin[1]
        side = max(abs(dx), abs(dy))
        return origin[0] + (side if dx >= 0 else -side), origin[1] + (side if dy >= 0 else -side)

    @staticmethod
    def box(origin, end):
        (ox, oy), (x, y) = origin, end
        if x == ox or y == oy:
            return Rect(x, y, 0, 0)
        return Rect(min(x, ox), min(y, oy), abs(x - ox), abs(y - oy))


class Line(Drag):
    shows_size = True

    @staticmethod
    def straighten(origin, end):
        """With Shift held: flat, upright or diagonal lines only."""
        dx, dy = end[0] - origin[0], end[1] - origin[1]
        angle = round(atan2(dy, dx) / (pi / 4)) * pi / 4
        length = dx * cos(angle) + dy * sin(angle)
        return origin[0] + round(length * cos(angle)), origin[1] + round(length * sin(angle))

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
        box = self.box(origin, end)
        solid = app.thickness * 2 > min(box.size)
        draw.ellipse(app.canvas, app.colour, box, 0 if solid else app.thickness)


class DrawRect(Drag):
    def paint(self, app, origin, end):
        box = self.box(origin, end)
        solid = app.thickness * 2 > min(box.size)
        draw.rect(app.canvas, app.colour, box, 0 if solid else app.thickness)


class Stamp(Tool):
    """Drag to place a picture, or click for the normal size."""

    def __init__(self, image):
        self.image = image

    def begin(self, app, pos):
        app.floating = Floating(self.image, pos)


class Text(Tool):
    def begin(self, app, pos):
        app.floating = TextBox(pos, app.colour)


def make_tools():
    """The tools that are the same for every team, with the file name of their icon."""
    return {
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
        "text": (Text(), "text"),
        "clear": (Once(lambda canvas, colour: canvas.fill(WHITE)), "clear"),
        "backcolour": (Once(lambda canvas, colour: canvas.fill(colour)), "bchanger"),
        "invert": (Once(lambda canvas, colour: effects.invert(canvas)), "inverted"),
        "pixelate": (Once(lambda canvas, colour: effects.pixelate(canvas)), "pixelated"),
        "greyscale": (Once(lambda canvas, colour: effects.greyscale(canvas)), "b&w"),
        "sepia": (Once(lambda canvas, colour: effects.sepia(canvas)), "sepia"),
    }


def paste(image):
    """A tool that covers the whole canvas with a picture."""
    return Once(lambda canvas, colour: canvas.blit(image, (0, 0)))
