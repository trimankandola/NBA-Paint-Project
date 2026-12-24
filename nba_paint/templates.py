"""Blank things to design on, drawn in the team's colours.

Every area has hard edges and one flat colour, so the fill tool works well on them.
"""
from math import cos, pi, sin

from pygame import Rect, Surface, draw

from .layout import CANVAS

WHITE, BLACK = (255, 255, 255), (20, 20, 20)
WOOD = (222, 178, 118)
FOOT = 10  # pixels


def thick_line(surface, colour, points, width):
    draw.lines(surface, colour, False, points, width)
    for p in points:
        draw.circle(surface, colour, p, width // 2)


def court(primary, secondary):
    """A full court: 94 by 50 feet."""
    surface = Surface(CANVAS.size)
    surface.fill(primary)
    floor = Rect(30, 100, 94 * FOOT, 50 * FOOT)
    surface.fill(WOOD, floor)
    surface.set_clip(floor)
    middle = floor.centery
    draw.circle(surface, secondary, floor.center, 6 * FOOT)
    draw.circle(surface, WHITE, floor.center, 6 * FOOT, 4)
    draw.line(surface, WHITE, (floor.centerx, floor.top), (floor.centerx, floor.bottom), 4)
    for side in (1, -1):
        def x(feet):
            return round((floor.left if side == 1 else floor.right) + side * feet * FOOT)
        key = Rect(min(x(0), x(19)), middle - 80, 190, 160)
        draw.circle(surface, WHITE, (x(19), middle), 60, 4)
        surface.fill(primary, key)
        draw.rect(surface, WHITE, key, 4)
        # Three-point line: straight in the corners, then an arc around the hoop.
        arc = []
        for step in range(-68, 69):
            angle = step * pi / 180
            arc.append((x(5.25 + 23.75 * cos(angle)), round(middle + 237.5 * sin(angle))))
        thick_line(surface, WHITE, [(x(0), arc[0][1])] + arc + [(x(0), arc[-1][1])], 4)
        draw.line(surface, WHITE, (x(4), middle - 30), (x(4), middle + 30), 5)
        draw.circle(surface, (240, 90, 30), (x(5.25), middle), 9, 4)
    draw.rect(surface, WHITE, floor, 4)
    surface.set_clip(None)
    return surface


def curve(start, bend, end, steps=40):
    """Points on a curve from start to end that is pulled towards bend."""
    return [tuple(round((1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * c)
                  for a, b, c in zip(start, bend, end))
            for t in (i / steps for i in range(steps + 1))]


def jersey(primary, secondary):
    """The front of a jersey."""
    surface = Surface(CANVAS.size)
    surface.fill(WHITE)

    def mirror(points):
        return [(CANVAS.width - x, y) for x, y in points]

    neck = curve((500, 190), (575, 190), (590, 50))
    arm = curve((660, 50), (650, 230), (750, 270))
    side = curve((750, 270), (735, 450), (750, 660))
    right = neck + arm + side
    outline = right + mirror(right)[::-1]
    body = (245, 245, 240)
    draw.polygon(surface, body, outline)
    # A panel down each side, then the trim: the wide colour first, the narrow one on top.
    inner = curve((700, 262), (690, 450), (700, 660))
    for flip in (list, mirror):
        draw.polygon(surface, primary, flip(side + inner[::-1]))
        thick_line(surface, secondary, flip(inner), 7)
    for colour, width in ((primary, 34), (secondary, 14)):
        for flip in (list, mirror):
            for edge in (neck, arm):
                thick_line(surface, colour, flip(edge), width)
    # Wipe the trim that fell outside, then outline the jersey.
    outside = Surface(CANVAS.size)
    outside.fill(WHITE)
    draw.polygon(outside, (255, 0, 255), outline)
    outside.set_colorkey((255, 0, 255))
    surface.blit(outside, (0, 0))
    thick_line(surface, BLACK, outline + outline[:1], 5)
    return surface
