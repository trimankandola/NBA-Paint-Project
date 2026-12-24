"""Stamps, uploaded pictures and text that can be moved and resized before they stick."""
import pygame as pg

HANDLE = 9        # half the size of a corner handle, in canvas pixels
SMALLEST = 8
LARGEST_IMAGE = 1400


def prepare(image):
    """Shrink huge pictures and get them ready for smooth scaling."""
    image = image.convert_alpha()
    scale = LARGEST_IMAGE / max(image.get_size())
    if scale < 1:
        image = pg.transform.scale(image, [max(1, int(n * scale)) for n in image.get_size()])
    return image.premul_alpha()


class Floating:
    """A picture on top of the canvas."""

    def __init__(self, image, pos):
        self.image = image
        self.rect = pg.Rect(pos, (0, 0))
        self.anchor = pos      # the corner that stays put while stretching
        self.grip = None       # while moving: where it was grabbed
        self.scaled = None

    # ---- the mouse ----

    def corners(self):
        r = self.rect
        return [r.topleft, r.topright, r.bottomright, r.bottomleft]

    def grab(self, pos):
        """Start dragging it. Returns False if pos is somewhere else."""
        for i, (x, y) in enumerate(self.corners()):
            if abs(pos[0] - x) <= HANDLE + 3 and abs(pos[1] - y) <= HANDLE + 3:
                self.anchor, self.grip = self.corners()[i - 2], None
                return True
        if self.rect.collidepoint(pos):
            self.grip = pos[0] - self.rect.x, pos[1] - self.rect.y
            return True
        return False

    def drag(self, pos, keep_shape):
        if self.grip:
            self.rect.topleft = pos[0] - self.grip[0], pos[1] - self.grip[1]
        else:
            self.stretch(pos, keep_shape)

    def stretch(self, pos, keep_shape):
        (ax, ay), (x, y) = self.anchor, pos
        width, height = abs(x - ax), abs(y - ay)
        if keep_shape:
            w, h = self.image.get_size()
            scale = max(width / w, height / h)
            width, height = round(w * scale), round(h * scale)
        self.rect = pg.Rect(ax if x >= ax else ax - width, ay if y >= ay else ay - height,
                            width, height)

    def let_go(self):
        """A click without dragging gives it a sensible size around the mouse."""
        if self.rect.width < SMALLEST or self.rect.height < SMALLEST:
            w, h = self.image.get_size()
            scale = min(220 / w, 220 / h)
            centre = self.rect.center
            self.rect.size = max(1, round(w * scale)), max(1, round(h * scale))
            self.rect.center = centre

    # ---- painting ----

    def paint(self, surface):
        if self.rect.width and self.rect.height:
            if self.scaled is None or self.scaled.get_size() != self.rect.size:
                self.scaled = pg.transform.smoothscale(self.image, self.rect.size)
            surface.blit(self.scaled, self.rect, special_flags=pg.BLEND_PREMULTIPLIED)

    def paint_handles(self, surface, offset):
        box = self.rect.move(offset)
        pg.draw.rect(surface, (255, 255, 255), box.inflate(2, 2), 1)
        pg.draw.rect(surface, (0, 110, 230), box.inflate(4, 4), 1)
        for x, y in self.corners():
            handle = pg.Rect(0, 0, HANDLE * 2, HANDLE * 2)
            handle.center = x + offset[0], y + offset[1]
            pg.draw.rect(surface, (255, 255, 255), handle, border_radius=4)
            pg.draw.rect(surface, (0, 110, 230), handle, 2, border_radius=4)


class TextBox(Floating):
    """Words being typed. Dragging a corner changes the letter size."""

    def __init__(self, pos, colour, size=64):
        self.text, self.colour, self.size = "", colour, size
        super().__init__(None, pos)
        self.render()
        self.rect.midleft = pos
        self.grip = pos[0] - self.rect.x, pos[1] - self.rect.y

    def render(self):
        font = pg.font.SysFont("impact,haettenschweiler,arialblack,arial", self.size)
        self.image = font.render(self.text or " ", True, self.colour).convert_alpha().premul_alpha()
        self.scaled = None
        self.rect.size = self.image.get_size()

    def type(self, text):
        self.text += text
        self.render()

    def backspace(self):
        self.text = self.text[:-1]
        self.render()

    def set_colour(self, colour):
        self.colour = colour
        self.render()

    def stretch(self, pos, keep_shape):
        (ax, ay), (x, y) = self.anchor, pos
        right, below = x >= ax, y >= ay
        self.size = max(12, min(500, round(self.size * abs(y - ay) / self.rect.height)))
        self.render()
        self.rect.x = ax if right else ax - self.rect.width
        self.rect.y = ay if below else ay - self.rect.height

    def let_go(self):
        pass

    def paint_handles(self, surface, offset):
        super().paint_handles(surface, offset)
        x, top, bottom = self.rect.right + offset[0], self.rect.top + offset[1], self.rect.bottom + offset[1]
        pg.draw.line(surface, (0, 110, 230), (x, top + 14), (x, bottom - 14), 2)
