"""Scripted mouse sessions, used to check that the app still paints the same picture.

Each scenario is a generator. Every `yield` is one frame of the app and hands it
a list of events. `m.shot(name)` fingerprints the window at that moment.
The same scripts drive the 2019 original (record_original.py) and the current
version (test_matches_original.py), which moves the buttons in TOOL, STAMPS and
COLOURS to where they are now.
"""
import hashlib
import os
import tempfile

import pygame as pg

CANVAS = pg.Rect(200, 0, 1000, 700)
LAKERS = (390, 550)
TOOL = dict(
    pencil=(25, 210), eraser=(75, 210), filloval=(125, 210), fillrect=(175, 210),
    brush=(25, 262), spray=(75, 262), drawoval=(125, 262), drawrect=(175, 262),
    line=(25, 318), fill=(75, 318), highlighter=(125, 318), eyedropper=(175, 318),
    clear=(50, 410), backcolour=(150, 410), invert=(50, 470), pixelate=(150, 470),
    greyscale=(50, 530), sepia=(150, 530),
    save=(885, 750), upload=(945, 750), undo=(885, 840), redo=(945, 840),
    back1=(50, 672), back2=(150, 672), back3=(50, 617), back4=(150, 617),
)
STAMPS = [(215 + 89 * (i % 5) + 44, (715 if i < 5 else 800) + 42) for i in range(10)]
COLOURS = dict(lime=(60, 760), blue=(140, 820), red=(15, 800))


class Mouse:
    """Fakes the mouse and the file dialogs, and records fingerprints."""

    def __init__(self):
        self.pos, self.buttons = (600, 300), (0, 0, 0)
        self.shots, self.pictures = {}, {}
        self.save_path = self.open_path = ""
        self.on_splash = lambda pos: pos
        self.get_canvas = lambda: pg.display.get_surface().subsurface(CANVAS)

    def shot(self, name):
        area = self.get_canvas().copy()
        self.shots[name] = hashlib.sha256(pg.image.tobytes(area, "RGB")).hexdigest()
        self.pictures[name] = area

    def save_pictures(self, folder, names):
        for name in names:
            if name in self.pictures:
                pg.image.save(self.pictures[name], os.path.join(folder, name + ".png"))

    def move(self, pos):
        self.pos = pos
        yield [pg.event.Event(pg.MOUSEMOTION, pos=pos, rel=(0, 0), buttons=self.buttons)]

    def press(self):
        self.buttons = (1, 0, 0)
        yield [pg.event.Event(pg.MOUSEBUTTONDOWN, pos=self.pos, button=1)]

    def release(self):
        self.buttons = (0, 0, 0)
        yield [pg.event.Event(pg.MOUSEBUTTONUP, pos=self.pos, button=1)]
        yield []

    def click(self, pos, hold=1):
        yield from self.move(pos)
        yield from self.press()
        for _ in range(hold):
            yield []
        yield from self.release()

    def drag(self, *points):
        yield from self.move(points[0])
        yield from self.press()
        for p in points[1:]:
            yield from self.move(p)
        yield []
        yield from self.release()

    def wheel(self, notches):
        for _ in range(abs(notches)):
            button = 4 if notches > 0 else 5
            yield [pg.event.Event(pg.MOUSEBUTTONDOWN, pos=self.pos, button=button)]
            yield [pg.event.Event(pg.MOUSEBUTTONUP, pos=self.pos, button=button)]

    def start(self, team=LAKERS):
        yield []
        yield from self.click(self.on_splash((600, 100)))
        yield from self.click(self.on_splash(team), hold=0)
        yield []


def freehand(m):
    yield from m.start()
    m.shot("blank")
    yield from m.click(COLOURS["lime"])
    yield from m.click(TOOL["pencil"])
    yield from m.drag((230, 30), (300, 90), (380, 30), (381, 31))
    yield from m.click((400, 400))
    m.shot("pencil")
    yield from m.wheel(12)
    yield from m.wheel(-3)
    yield from m.click(TOOL["brush"])
    yield from m.drag((430, 40), (560, 120), (700, 40), (705, 300))
    yield from m.click((800, 400))
    m.shot("brush")
    yield from m.drag((900, 300), (1100, 500), (1100, 800), (300, 650), (100, 500), (400, 500))
    m.shot("brush_leaving_canvas")
    yield from m.drag((175, 262), (260, 600), (300, 600))
    m.shot("drag_from_toolbar")
    yield from m.click(TOOL["eraser"])
    yield from m.drag((430, 80), (720, 90), (720, 400))
    m.shot("eraser")
    yield from m.click(COLOURS["blue"])
    yield from m.click(TOOL["line"])
    yield from m.drag((730, 40), (800, 100), (900, 220))
    yield from m.drag((1000, 340), (900, 20))
    yield from m.click((1100, 100))
    m.shot("line")
    yield from m.wheel(-40)
    yield from m.drag((210, 690), (1190, 640))
    m.shot("thin_line")


def highlighter(m):
    yield from m.start()
    yield from m.click(TOOL["back1"])
    yield from m.click((700, 300))
    yield from m.click(COLOURS["lime"])
    yield from m.wheel(14)
    yield from m.click(TOOL["highlighter"])
    yield from m.drag((230, 330), (500, 330), (700, 400), (300, 300))
    m.shot("highlighter_once")
    yield from m.drag((230, 300), (1100, 660), (300, 695))
    m.shot("highlighter_twice")


def shapes(m):
    yield from m.start()
    yield from m.click(COLOURS["blue"])
    for thickness in (1, 8, 30):
        for tool in ("filloval", "fillrect", "drawoval", "drawrect"):
            yield from m.click(TOOL["clear"])
            yield from m.click((700, 300))
            yield from m.click(TOOL[tool])
            yield from m.drag((230, 30), (300, 60), (400, 180))
            yield from m.drag((700, 180), (600, 60), (480, 20))
            yield from m.drag((730, 300), (800, 200), (900, 40))
            yield from m.drag((1190, 20), (1100, 60), (950, 200))
            yield from m.drag((230, 600), (300, 400), (330, 590))
            yield from m.drag((400, 680), (390, 640), (380, 600))
            yield from m.drag((500, 400), (560, 450), (500, 500))
            yield from m.click((650, 450))
            m.shot(f"{tool}_{thickness}")
        yield from m.wheel(7 if thickness == 1 else 22)


def shape_off_canvas(m):
    yield from m.start()
    yield from m.click(TOOL["fillrect"])
    yield from m.drag((900, 500), (1100, 650), (1150, 790))
    m.shot("shape_off_canvas")


def stamps(m):
    yield from m.start()
    for i, button in enumerate(STAMPS):
        x, y = 210 + 195 * (i % 5), 20 + 340 * (i // 5)
        yield from m.click(button)
        if i % 2:
            yield from m.drag((x, y), (x + 60, y + 90), (x + 180, y + 300))
        else:
            yield from m.drag((x + 180, y + 300), (x + 90, y + 90), (x, y))
    m.shot("all_stamps")
    yield from m.drag((900, 500), (700, 300), (600, 200))
    m.shot("stamp_again_without_reselecting")
    yield from m.click(STAMPS[2])
    yield from m.drag((900, 500), (1000, 300), (1100, 200))
    m.shot("stamp_reselected")


def backgrounds(m):
    yield from m.start()
    for i in range(1, 5):
        yield from m.click(TOOL[f"back{i}"])
        yield from m.click((700, 300), hold=0)
        m.shot(f"background_{i}")
    yield from m.click(COLOURS["red"])
    yield from m.click(TOOL["backcolour"])
    yield from m.click((700, 300))
    m.shot("background_colour")
    yield from m.click(TOOL["clear"])
    yield from m.click((700, 300))
    m.shot("cleared")


def filters(m):
    yield from m.start()
    for name in ("invert", "pixelate", "greyscale", "sepia"):
        for back in (1, 4):
            yield from m.click(TOOL[f"back{back}"])
            yield from m.click((700, 300))
            yield from m.click(TOOL[name])
            yield from m.click((700, 300), hold=0)
            m.shot(f"{name}_on_background_{back}")


def fill(m):
    yield from m.start()
    yield from m.click(COLOURS["blue"])
    yield from m.click(TOOL["pencil"])
    yield from m.drag((210, 10), (900, 350), (300, 640), (210, 10))
    yield from m.drag((201, 500), (600, 699))
    yield from m.click(COLOURS["lime"])
    yield from m.click(TOOL["fill"])
    yield from m.click((400, 300), hold=0)
    m.shot("fill_inside_thin_outline")
    yield from m.click(COLOURS["red"])
    yield from m.click(TOOL["fill"])
    yield from m.click((1100, 600), hold=0)
    m.shot("fill_outside")
    yield from m.click(TOOL["back2"])
    yield from m.click((700, 300))
    yield from m.click(TOOL["fill"])
    for p in ((210, 10), (1190, 690), (600, 200), (700, 350)):
        yield from m.click(p, hold=0)
    m.shot("fill_on_photo")


def undo(m):
    yield from m.start()
    yield from m.click(TOOL["fillrect"])
    for i in range(4):
        yield from m.drag((230 + i * 200, 100), (300 + i * 200, 150), (380 + i * 200, 250))
    for i in range(3):
        yield from m.click(TOOL["undo"])
        m.shot(f"undo_{i + 1}")
    for i in range(5):
        yield from m.click(TOOL["redo"])
    m.shot("redo_all")
    yield from m.click(TOOL["undo"])
    yield from m.click(COLOURS["blue"])
    yield from m.drag((230, 400), (500, 500))
    yield from m.click(TOOL["redo"])
    m.shot("drawing_clears_redo")
    yield from m.click(TOOL["eyedropper"])
    yield from m.click((300, 200))
    yield from m.click(TOOL["undo"])
    m.shot("undo_after_eyedropper")
    yield from m.wheel(9)
    yield from m.click(TOOL["brush"])
    yield from m.drag((900, 500), (1000, 600), (1000, 750))
    m.shot("released_off_canvas")
    yield from m.click(TOOL["undo"])
    m.shot("undo_released_off_canvas")
    for _ in range(9):
        yield from m.click(TOOL["undo"])
    m.shot("undo_everything")


def colours(m):
    yield from m.start()
    yield from m.wheel(9)
    yield from m.click(TOOL["back1"])
    yield from m.click((700, 300))
    yield from m.click(TOOL["eyedropper"])
    yield from m.click((700, 480))
    yield from m.click(TOOL["fillrect"])
    yield from m.drag((230, 30), (400, 200))
    m.shot("eyedropper_colour")
    yield from m.drag((210, 650), (100, 850), (150, 750), (300, 600), (900, 400))
    m.shot("colour_changes_when_dragged_over_palette")


def files(m):
    folder = tempfile.mkdtemp()
    yield from m.start()
    m.open_path = os.path.abspath(m.assets["NBALogo.png"])
    yield from m.click(TOOL["upload"])
    yield from m.drag((230, 30), (400, 200), (800, 500))
    yield from m.drag((1100, 600), (900, 300))
    m.shot("uploaded")
    m.save_path = os.path.join(folder, "picture")
    yield from m.click(TOOL["save"])
    saved = pg.image.load(m.save_path + ".png")
    m.shots["saved_file"] = hashlib.sha256(pg.image.tobytes(saved, "RGB")).hexdigest()


SCENARIOS = [freehand, highlighter, shapes, shape_off_canvas, stamps, backgrounds, filters, fill, undo, colours, files]
TEAM_BUTTONS = [(250 + 140 * (i % 6), 270 + 140 * (i // 6)) for i in range(30)]


def teams(m, only=range(30)):
    """One team per run: each team's own backgrounds."""
    i = only[0]
    yield from m.start(TEAM_BUTTONS[i])
    for back in ("back1", "back2"):
        yield from m.click(TOOL[back])
        yield from m.click((700, 300), hold=40)  # Bulls: see-through until redrawn a few times
        m.shot(f"team_{i + 1:02}_{back}")


def play(m, scenario, run_app):
    """Run `run_app()` with the fake mouse until the scenario is over."""
    import tkinter
    import tkinter.filedialog as dialogs

    class NoClock:
        def tick(self, *_):
            return 0

    class NoTk:
        def withdraw(self): pass
        def attributes(self, *_): pass
        def update(self): pass

    script = scenario(m)

    def next_events(*_):
        try:
            return next(script)
        except StopIteration:
            return [pg.event.Event(pg.QUIT)]

    patches = [
        (pg.event, "get", next_events),
        (pg.mouse, "get_pos", lambda: m.pos),
        (pg.mouse, "get_pressed", lambda *_: m.buttons),
        (pg.time, "Clock", NoClock),
        (tkinter, "Tk", NoTk),
        (dialogs, "asksaveasfilename", lambda **_: m.save_path),
        (dialogs, "askopenfilename", lambda **_: m.open_path),
    ]
    old = [getattr(owner, name) for owner, name, _ in patches]
    for owner, name, new in patches:
        setattr(owner, name, new)
    try:
        run_app()
    finally:
        for (owner, name, _), value in zip(patches, old):
            setattr(owner, name, value)
    return m.shots
