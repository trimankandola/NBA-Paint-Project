"""The buttons, the mouse, the keyboard and the main loop."""
import os
from functools import lru_cache

import pygame as pg

from . import dialogs, layout, teams, templates
from .floating import TextBox, prepare
from .history import History
from .layout import ASSETS, CANVAS
from .tools import WHITE, Stamp, make_tools, paste
from .window import Window

FPS = 60
BIGGEST_BRUSH = 80
BLUE, RED = (0, 107, 182), (237, 23, 76)  # the NBA logo's colours
HIGHLIGHT = (255, 230, 0)
MESSAGE_SECONDS = 3


def load(*path):
    return pg.image.load(ASSETS.joinpath(*path))


@lru_cache(maxsize=None)
def tool_icon(name):
    return load("tools", name + ".png").convert_alpha()


def highlight(view, box, radius=8):
    """A yellow ring with a dark edge, so it shows on every team's colour."""
    pg.draw.rect(view, (0, 0, 0), box.inflate(2, 2), 5, border_radius=radius)
    pg.draw.rect(view, HIGHLIGHT, box, 3, border_radius=radius)


def ui_font(size):
    return pg.font.SysFont("arialblack,arial", size)


# ---- the two opening screens ----

def splash_view(name):
    """The splash screen in the middle, with a blurry copy of it behind."""
    image = load("ui", name).convert()
    tiny = pg.transform.smoothscale(image, (16, 12))
    view = pg.transform.smoothscale(tiny, layout.VIEW)
    view.fill((110, 110, 110), special_flags=pg.BLEND_MULT)
    view.blit(pg.transform.smoothscale(image, layout.SPLASH.size), layout.SPLASH)
    return view


def choose_team(window, clock, skip_title=False):
    """Returns None if the window was closed, or if Esc was pressed."""
    title = None if skip_title else splash_view("splashscreen.png")
    picker = splash_view("splashscreen2.png")
    hover = None
    while True:
        for e in pg.event.get():
            if e.type == pg.QUIT:
                pg.event.post(e)  # so the main loop closes too
                return None
            if e.type == pg.KEYDOWN and e.key == pg.K_ESCAPE:
                return None
            if e.type == pg.KEYDOWN and e.key == pg.K_F11:
                window.toggle_fullscreen()
            if e.type in (pg.MOUSEMOTION, pg.MOUSEBUTTONDOWN):
                pos = window.to_view(e.pos)
                hover = next((t for t, r in layout.TEAM_BUTTONS.items() if r.collidepoint(pos)), None)
            if e.type == pg.MOUSEBUTTONDOWN and e.button == 1:
                if title:
                    title = None
                elif hover:
                    return hover
        view = (title or picker).copy()
        if hover and not title:
            highlight(view, layout.TEAM_BUTTONS[hover], 12)
        window.show(view)
        clock.tick(FPS)


class PaintApp:
    def __init__(self, window, clock, team):
        self.window, self.clock = window, clock
        self.view = pg.Surface(layout.VIEW).convert()
        self.canvas = pg.Surface(CANVAS.size).convert()
        self.canvas.fill(WHITE)
        self.history = History(self.canvas)
        self.colour = (0, 0, 0)
        self.thickness = 4
        self.floating = None     # a stamp or text that is not stuck down yet
        self.mouse = (0, 0)      # in the view
        self.doing = None        # what the held mouse button is doing
        self.needs_draw = False  # the tool has something to draw this frame
        self.changed = True      # the window needs repainting
        self.message, self.message_until = "", 0
        self.running = True
        self.small_font, self.big_font = ui_font(13), ui_font(18)
        self.actions = {"save": self.save, "open": self.open, "undo": self.undo,
                        "redo": self.redo, "team": self.change_team}
        self.set_team(team)
        self.select("pencil")

    # ---- the look of a team ----

    def set_team(self, team):
        self.team = team
        backgrounds = [pg.image.load(f) for f in layout.background_files(team)]
        stamps = [prepare(pg.image.load(f)) for f in layout.stamp_files(team)]
        blanks = [make(*teams.colours_of(team)[:2]) for make in (templates.court, templates.jersey)]
        self.swatches = teams.swatches(team)
        self.swatch_boxes = layout.team_colour_boxes(self.swatches)

        self.tools = make_tools()
        self.buttons = dict(layout.TOOL_BUTTONS)
        for kind, images, boxes in (("background", backgrounds, layout.BACKGROUND_BUTTONS),
                                    ("template", blanks, layout.TEMPLATE_BUTTONS),
                                    ("stamp", stamps, layout.STAMP_BUTTONS)):
            for i, (image, box) in enumerate(zip(images, boxes)):
                tool = Stamp(image) if kind == "stamp" else paste(image.convert())
                self.tools[f"{kind}{i}"] = (tool, "drawpic")
                self.buttons[f"{kind}{i}"] = box
        self.panels = self.draw_panels(team, backgrounds, blanks, stamps)

    def draw_panels(self, team, backgrounds, blanks, stamps):
        """Everything around the canvas that never changes while painting."""
        panels = pg.Surface(layout.VIEW).convert()
        frame = load("teams", team, "Back.png").convert()
        panels.fill(frame.get_at((3, 895)))
        panels.blit(frame, layout.TEAM_LOGO, ((990, 700), layout.TEAM_LOGO.size))
        panels.blit(load("ui", "NBALogo.png"), (0, 0))
        panels.blit(load("ui", "page1.png"), (0, 157))
        panels.blit(load("ui", "colours.png"), layout.PALETTE)

        # The strip keeps the look of the original bottom panel: blue, white, red.
        strip = layout.STRIP
        panels.fill(RED, (strip.topleft, (268, strip.height)))
        panels.fill(WHITE, (268, strip.y, 6, strip.height))
        panels.fill(BLUE, (274, strip.y, strip.width - 274, strip.height))
        original = load("ui", "bottompage.png").convert()
        for name, corner in (("save", (650, 10)), ("open", (710, 10)),
                             ("undo", (650, 100)), ("redo", (710, 100))):
            panels.blit(original, layout.ACTIONS[name], (corner, (60, 75)))
        panels.fill(RED, (layout.ACTIONS["undo"].topleft, (14, 10)))  # part of the player
        panels.blit(pg.transform.smoothscale(tool_icon("text"),
                                             layout.TOOL_BUTTONS["text"].size), layout.TOOL_BUTTONS["text"])
        pg.draw.rect(panels, WHITE, layout.ACTIONS["team"], border_radius=10)
        for i, line in enumerate(("CHANGE", "TEAM")):
            text = self.big_font.render(line, True, BLUE)
            panels.blit(text, text.get_rect(center=(layout.ACTIONS["team"].centerx, 735 + 22 * i)))
        captions = [("Save", 42), ("Open", 104), ("Undo", 166), ("Redo", 228), ("Text", 315),
                    ("Team colours", 738), ("Court", 926), ("Jersey", 1018), (team, 1130)]
        for text, x in captions:
            image = self.small_font.render(text, True, WHITE)
            panels.blit(image, image.get_rect(center=(x, layout.CAPTION_Y)))

        pg.draw.rect(panels, WHITE, layout.STAMP_PANEL)
        for images, boxes in ((stamps, layout.STAMP_BUTTONS),
                              (backgrounds, layout.BACKGROUND_BUTTONS),
                              (blanks, layout.TEMPLATE_BUTTONS)):
            for image, box in zip(images, boxes):
                if images is stamps:  # keep their shape
                    w, h = image.get_size()
                    scale = min(box.width / w, box.height / h)
                    small = pg.transform.smoothscale(image, (int(w * scale), int(h * scale)))
                    panels.blit(small, small.get_rect(center=box.center),
                                special_flags=pg.BLEND_PREMULTIPLIED)
                else:
                    panels.blit(pg.transform.smoothscale(image.convert(), box.size), box)
        return panels

    def render(self):
        """Put together what the window shows."""
        view = self.view
        view.blit(self.panels, (0, 0))
        view.blit(tool_icon(self.icon), layout.TOOL_ICON)
        pg.draw.ellipse(view, self.colour, layout.COLOUR_SWATCH)
        if self.selected in self.buttons:
            highlight(view, self.buttons[self.selected])
        self.render_controls(view)

        view.set_clip(CANVAS)
        view.blit(self.canvas, CANVAS)
        if self.floating:
            layer = view.subsurface(CANVAS)
            self.floating.paint(layer)
            self.floating.paint_handles(view, CANVAS.topleft)
        elif self.tool.shows_size and (CANVAS.collidepoint(self.mouse) or self.doing == "slider"):
            centre = CANVAS.center if self.doing == "slider" else self.mouse
            pg.draw.circle(view, WHITE, centre, self.thickness + 2, 1)
            pg.draw.circle(view, (0, 0, 0), centre, self.thickness + 1, 1)
        if self.message:
            text = self.big_font.render(self.message, True, WHITE)
            box = text.get_rect(midbottom=(CANVAS.centerx, CANVAS.bottom - 16))
            pg.draw.rect(view, (30, 34, 46), box.inflate(28, 14), border_radius=10)
            view.blit(text, box)
        view.set_clip(None)

    def render_controls(self, view):
        slider = layout.SLIDER
        y = slider.centery
        x = slider.x + 10 + (slider.width - 20) * (self.thickness - 1) // (BIGGEST_BRUSH - 1)
        pg.draw.line(view, (170, 205, 235), (slider.x + 10, y), (slider.right - 10, y), 6)
        pg.draw.line(view, WHITE, (slider.x + 10, y), (x, y), 6)
        pg.draw.circle(view, WHITE, (x, y), 13)
        pg.draw.circle(view, RED, (x, y), 9)
        text = self.small_font.render(f"Brush size {self.thickness}", True, WHITE)
        view.blit(text, text.get_rect(center=(slider.centerx, layout.CAPTION_Y)))
        for colour, box in zip(self.swatches, self.swatch_boxes):
            pg.draw.rect(view, colour, box, border_radius=6)
            pg.draw.rect(view, WHITE, box, 2, border_radius=6)
            if self.colour == colour:
                highlight(view, box, 6)

    # ---- things you can do ----

    def select(self, name):
        self.settle()
        self.selected = name
        self.tool, self.icon = self.tools[name]

    def set_colour(self, colour):
        self.colour = tuple(colour)[:3]
        if isinstance(self.floating, TextBox):
            self.floating.set_colour(self.colour)

    def set_thickness(self, thickness):
        self.thickness = max(1, min(BIGGEST_BRUSH, thickness))

    def slide(self, pos):
        slider = layout.SLIDER
        part = (pos[0] - slider.x - 10) / (slider.width - 20)
        self.set_thickness(1 + round(part * (BIGGEST_BRUSH - 1)))

    def say(self, message):
        self.message = message
        self.message_until = pg.time.get_ticks() + MESSAGE_SECONDS * 1000

    def settle(self):
        """Stick the floating stamp or text onto the canvas."""
        if self.floating:
            self.floating.paint(self.canvas)
            self.floating = None
            self.history.commit()

    def undo(self):
        if self.floating:
            self.floating = None
        else:
            self.history.undo()

    def redo(self):
        if not self.floating:
            self.history.redo()

    def save(self):
        self.settle()
        path = dialogs.ask_save()
        if path:
            try:
                pg.image.save(self.canvas, path)
                self.say("Saved " + os.path.basename(path))
            except (pg.error, OSError):
                self.say("Could not save there")

    def open(self):
        path = dialogs.ask_open()
        if path:
            try:
                image = prepare(pg.image.load(path))
            except (pg.error, OSError):
                self.say("That file is not a picture I can open")
                return
            self.settle()
            self.tool, self.icon, self.selected = Stamp(image), "drawpic", None
            self.say("Click or drag on the canvas to place your picture")

    def change_team(self):
        """Your picture stays, only the theme changes."""
        self.settle()
        team = choose_team(self.window, self.clock, skip_title=True)
        if team:
            self.set_team(team)
        self.select("pencil")

    # ---- the mouse ----

    def press(self, pos):
        if CANVAS.collidepoint(pos):
            here = self.on_canvas(pos)
            if self.floating and self.floating.grab(here):
                self.doing = "floating"
                return
            if self.floating:  # a click somewhere else sticks it down
                self.settle()
                return
            self.tool.begin(self, here)
            if self.floating:
                self.doing = "floating"
            else:
                self.doing = "stroke"
                self.tool.move(self, here, here)
                self.needs_draw = True
        elif layout.PALETTE.collidepoint(pos):
            self.doing = "palette"
            self.set_colour(self.panels.get_at(pos))
        elif layout.SLIDER.collidepoint(pos):
            self.doing = "slider"
            self.slide(pos)
        else:
            for name, box in layout.ACTIONS.items():
                if box.collidepoint(pos):
                    self.doing = name  # happens when the button is let go
            for name, box in self.buttons.items():
                if box.collidepoint(pos):
                    self.select(name)
            for colour, box in zip(self.swatches, self.swatch_boxes):
                if box.collidepoint(pos):
                    self.set_colour(colour)

    def move(self, pos):
        if self.doing == "stroke":
            self.tool.move(self, self.on_canvas(self.mouse), self.on_canvas(pos))
            self.needs_draw = True
        elif self.doing == "floating":
            self.floating.drag(self.on_canvas(pos), self.shift_held())
        elif self.doing == "palette" and layout.PALETTE.collidepoint(pos):
            self.set_colour(self.panels.get_at(pos))
        elif self.doing == "slider":
            self.slide(pos)

    def release(self, pos):
        doing, self.doing = self.doing, None
        if doing == "stroke":
            self.finish_drawing()
            self.history.commit()
        elif doing == "floating":
            self.floating.let_go()
        elif doing in self.actions and layout.ACTIONS[doing].collidepoint(pos):
            self.actions[doing]()

    def finish_drawing(self):
        if self.needs_draw:
            self.tool.draw(self)
            self.needs_draw = False

    @staticmethod
    def on_canvas(pos):
        return pos[0] - CANVAS.x, pos[1] - CANVAS.y

    # ---- the keyboard ----

    @staticmethod
    def shift_held():
        return bool(pg.key.get_mods() & pg.KMOD_SHIFT)

    def key(self, key, mods):
        if key == pg.K_F11:
            self.window.toggle_fullscreen()
        elif key in (pg.K_LSHIFT, pg.K_RSHIFT):
            self.needs_draw = self.doing == "stroke"
        elif self.doing:
            return
        elif mods & (pg.KMOD_CTRL | pg.KMOD_META):
            if key == pg.K_z:
                self.redo() if mods & pg.KMOD_SHIFT else self.undo()
            elif key == pg.K_y:
                self.redo()
            elif key == pg.K_s:
                self.save()
            elif key == pg.K_o:
                self.open()
        elif self.floating and key in (pg.K_RETURN, pg.K_KP_ENTER):
            self.settle()
        elif self.floating and key in (pg.K_ESCAPE, pg.K_DELETE):
            self.floating = None
        elif isinstance(self.floating, TextBox):
            if key == pg.K_BACKSPACE:
                self.floating.backspace()
        elif key == pg.K_LEFTBRACKET:
            self.set_thickness(self.thickness - 1)
        elif key == pg.K_RIGHTBRACKET:
            self.set_thickness(self.thickness + 1)

    # ---- main loop ----

    def handle(self, e):
        self.changed = True
        if e.type == pg.QUIT:
            self.running = False
        elif e.type == pg.MOUSEMOTION:
            pos = self.window.to_view(e.pos)
            self.move(pos)
            self.mouse = pos
        elif e.type == pg.MOUSEBUTTONDOWN and e.button == 1:
            self.mouse = self.window.to_view(e.pos)
            self.press(self.mouse)
        elif e.type == pg.MOUSEBUTTONDOWN and e.button in (4, 5):
            self.set_thickness(self.thickness + (1 if e.button == 4 else -1))
        elif e.type == pg.MOUSEBUTTONUP and e.button == 1:
            self.release(self.window.to_view(e.pos))
        elif e.type in (pg.KEYDOWN, pg.KEYUP) and e.key in (pg.K_LSHIFT, pg.K_RSHIFT):
            self.key(e.key, e.mod)
        elif e.type == pg.KEYDOWN:
            self.key(e.key, e.mod)
        elif e.type == pg.TEXTINPUT and isinstance(self.floating, TextBox):
            self.floating.type(e.text)

    def run(self):
        while self.running:
            for e in pg.event.get():
                self.handle(e)
            self.finish_drawing()
            if self.doing == "stroke":
                self.tool.tick(self, self.on_canvas(self.mouse))
                self.changed = True
            if self.message and pg.time.get_ticks() > self.message_until:
                self.message, self.changed = "", True
            if self.changed:  # an idle window costs almost nothing
                self.render()
                self.window.show(self.view)
                self.changed = False
            self.clock.tick(FPS)


def main(size=None):
    pg.display.init()
    pg.font.init()
    window = Window(size)
    clock = pg.time.Clock()
    team = choose_team(window, clock)
    if team:
        PaintApp(window, clock, team).run()
    pg.quit()
