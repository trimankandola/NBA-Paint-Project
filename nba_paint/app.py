"""The window, the buttons and the main loop."""
import pygame as pg

from . import dialogs, layout
from .history import History
from .layout import ASSETS, CANVAS
from .tools import WHITE, Picture, make_tools

FPS = 60


def load(*path):
    return pg.image.load(ASSETS.joinpath(*path))


def choose_team(screen, clock):
    """Show the two splash screens. Returns None if the window was closed."""
    screen.blit(load("ui", "splashscreen.png"), (0, 0))
    while True:
        for e in pg.event.get():
            if e.type == pg.QUIT:
                return None
            if e.type == pg.MOUSEBUTTONDOWN:
                screen.blit(load("ui", "splashscreen2.png"), (0, 0))
                for team, button in layout.TEAM_BUTTONS.items():
                    if button.collidepoint(e.pos):
                        return team
        pg.display.flip()
        clock.tick(FPS)


class PaintApp:
    def __init__(self, screen, clock, team):
        self.screen, self.clock = screen, clock
        backgrounds = [pg.image.load(f) for f in layout.background_files(team)]
        stamps = [pg.image.load(f) for f in layout.stamp_files(team)]
        self.tools = make_tools([b.convert() for b in backgrounds], stamps)
        self.buttons = dict(layout.TOOL_BUTTONS)
        self.buttons.update((f"background{i}", r) for i, r in enumerate(layout.BACKGROUND_BUTTONS))
        self.buttons.update((f"stamp{i}", r) for i, r in enumerate(layout.STAMP_BUTTONS))
        self.draw_window(team, backgrounds, stamps)
        self.behind_icon = screen.subsurface(layout.TOOL_ICON).copy()

        self.canvas = screen.subsurface(CANVAS)
        self.canvas.fill(WHITE)
        self.history = History(self.canvas)
        self.colour = (0, 0, 0)
        self.thickness = 1
        self.last = (0, 0)           # latest mouse position, in the window
        self.held = False            # left button is down
        self.stroke_started = False  # this stroke has reached the canvas
        self.needs_draw = False
        self.needs_commit = False
        self.pressed_button = None   # save and upload act when the button is let go
        self.select("pencil")

    def draw_window(self, team, backgrounds, stamps):
        self.screen.blit(load("teams", team, "Back.png"), (0, 0))
        self.screen.blit(load("ui", "NBALogo.png"), (0, 0))
        self.screen.blit(load("ui", "page1.png"), (0, 157))
        self.screen.blit(load("ui", "colours.png"), layout.PALETTE)
        self.screen.blit(load("ui", "bottompage.png"), (205, 705))
        for images, buttons in ((stamps, layout.STAMP_BUTTONS),
                                (backgrounds, layout.BACKGROUND_BUTTONS)):
            for image, button in zip(images, buttons):
                self.screen.blit(pg.transform.scale(image, button.size), button)

    # ---- choosing things ----

    def select(self, name):
        self.tool, icon = self.tools[name]
        self.tool.select(self)
        self.show_icon(icon)

    def show_icon(self, icon):
        self.screen.blit(self.behind_icon, layout.TOOL_ICON)
        self.screen.blit(load("tools", icon + ".png"), layout.TOOL_ICON)

    def set_colour(self, colour):
        self.colour = colour
        pg.draw.ellipse(self.screen, colour, layout.COLOUR_SWATCH)

    def save(self):
        pg.image.save(self.canvas, dialogs.ask_save() + ".png")

    def upload(self):
        path = dialogs.ask_open()
        if path:
            self.tool = Picture(pg.image.load(path))
            self.show_icon("drawpic")

    # ---- the mouse ----

    def press(self, pos):
        self.held, self.stroke_started = True, False
        self.pressed_button = None
        self.last = pos
        if CANVAS.collidepoint(pos):
            self.needs_commit = True
        elif layout.UNDO.collidepoint(pos):
            self.history.undo()
        elif layout.REDO.collidepoint(pos):
            self.history.redo()
        elif layout.SAVE.collidepoint(pos):
            self.pressed_button = layout.SAVE
        elif layout.UPLOAD.collidepoint(pos):
            self.pressed_button = layout.UPLOAD
        else:
            for name, button in self.buttons.items():
                if button.collidepoint(pos):
                    self.select(name)
        self.stroke_to(pos)

    def move(self, pos):
        if self.held:
            self.stroke_to(pos)
        self.last = pos

    def stroke_to(self, pos):
        if layout.PALETTE.collidepoint(pos):
            self.set_colour(self.screen.get_at(pos))
        elif CANVAS.collidepoint(pos):
            here = self.on_canvas(pos)
            if not self.stroke_started:
                self.stroke_started = True
                self.tool.begin(self, here)
            self.tool.move(self, self.on_canvas(self.last), here)
            self.needs_draw = True

    def release(self, pos):
        self.finish_drawing()
        self.held = False
        # PLAN 2: letting go outside the canvas should save an undo step too.
        if self.needs_commit and CANVAS.collidepoint(pos):
            self.history.commit()
            self.needs_commit = False
        if self.pressed_button and self.pressed_button.collidepoint(pos):
            self.save() if self.pressed_button == layout.SAVE else self.upload()
        self.pressed_button = None

    def finish_drawing(self):
        if self.needs_draw:
            self.tool.draw(self)
            self.needs_draw = False

    @staticmethod
    def on_canvas(pos):
        return pos[0] - CANVAS.x, pos[1] - CANVAS.y

    # ---- main loop ----

    def run(self):
        while True:
            for e in pg.event.get():
                if e.type == pg.QUIT:
                    return
                if e.type == pg.MOUSEMOTION:
                    self.move(e.pos)
                elif e.type == pg.MOUSEBUTTONDOWN:
                    if e.button == 1:
                        self.press(e.pos)
                    elif e.button == 4:
                        self.thickness += 1
                    elif e.button == 5:
                        self.thickness = max(1, self.thickness - 1)
                elif e.type == pg.MOUSEBUTTONUP and e.button == 1 and self.held:
                    self.release(e.pos)
            self.finish_drawing()
            if self.held and CANVAS.collidepoint(self.last):
                self.tool.tick(self, self.on_canvas(self.last))
            pg.display.flip()
            self.clock.tick(FPS)


def main():
    pg.display.init()
    screen = pg.display.set_mode(layout.WINDOW)
    pg.display.set_caption("NBA PAINT PROGRAM")
    clock = pg.time.Clock()
    team = choose_team(screen, clock)
    if team:
        PaintApp(screen, clock, team).run()
    pg.quit()
