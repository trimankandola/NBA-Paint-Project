"""Check the things the 2019 original could not do, or got wrong."""
import os
import sys
import tempfile
import unittest
from unittest import mock

os.environ.update(SDL_VIDEODRIVER="dummy", PYGAME_HIDE_SUPPORT_PROMPT="1")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pygame as pg  # noqa: E402
from nba_paint import app, dialogs, layout, teams  # noqa: E402
from nba_paint.window import Window  # noqa: E402

WHITE, BLACK = (255, 255, 255), (0, 0, 0)
CENTRE = (500, 350)


class NoClock:
    def tick(self, *_):
        return 0


class Case(unittest.TestCase):
    SIZE = (1100, 640)  # smaller than the view and not the same shape

    @classmethod
    def setUpClass(cls):
        pg.display.init()
        pg.font.init()

    def setUp(self):
        self.window = Window(self.SIZE)
        self.app = app.PaintApp(self.window, NoClock(), "Lakers")

    # Everything goes through real window positions, like a real mouse.
    def to_window(self, pos):
        place = self.window.placement()
        return (place.x + (pos[0] + 0.5) * place.width / layout.VIEW[0],
                place.y + (pos[1] + 0.5) * place.height / layout.VIEW[1])

    def event(self, kind, pos, **more):
        x, y = self.to_window(pos)
        self.app.handle(pg.event.Event(kind, pos=(round(x), round(y)), **more))

    def drag_view(self, *points):
        self.event(pg.MOUSEBUTTONDOWN, points[0], button=1)
        for p in points[1:]:
            self.event(pg.MOUSEMOTION, p, rel=(0, 0), buttons=(1, 0, 0))
        self.app.finish_drawing()
        if self.app.doing == "stroke":
            self.app.tool.tick(self.app, self.app.on_canvas(self.app.mouse))
        self.event(pg.MOUSEBUTTONUP, points[-1], button=1)
        self.app.render()
        self.window.show(self.app.view)

    def drag(self, *points):
        self.drag_view(*[(x + layout.CANVAS.x, y + layout.CANVAS.y) for x, y in points])

    def click(self, box):
        self.drag_view(box.center)

    def key(self, key, mod=0, text=None):
        self.app.handle(pg.event.Event(pg.KEYDOWN, key=key, mod=mod))
        if text:
            self.app.handle(pg.event.Event(pg.TEXTINPUT, text=text))

    def at(self, x, y):
        return tuple(self.app.canvas.get_at((x, y)))[:3]

    def picture(self):
        return pg.image.tobytes(self.app.canvas, "RGB")


class Windows(Case):
    def test_fits_common_screens(self):
        for screen in ((1280, 720), (1366, 768), (1536, 864), (1920, 1080), (1920, 1200),
                       (2560, 1440), (3440, 1440), (3840, 2160), (1024, 768)):
            with mock.patch("pygame.display.get_desktop_sizes", lambda: [screen]):
                width, height = Window.best_size()
            self.assertLessEqual(width, screen[0])
            self.assertLessEqual(height, screen[1] - 80)  # title bar and taskbar
            self.assertAlmostEqual(width / height, 16 / 9, delta=0.01)

    def test_mouse_lands_in_the_right_place_at_any_size(self):
        for size in ((700, 400), (1100, 640), (1440, 810), (900, 900), (2200, 900)):
            self.window = self.app.window = Window(size)
            self.app.canvas.fill(WHITE)
            self.click(layout.TOOL_BUTTONS["fillrect"])
            self.drag((300, 200), (400, 300), (600, 500))
            self.assertEqual(self.at(450, 350), BLACK, size)
            self.assertEqual(self.at(290, 350), WHITE, size)
            self.assertEqual(self.at(610, 350), WHITE, size)

    def test_changing_window_size_keeps_the_picture(self):
        self.click(layout.TOOL_BUTTONS["fillrect"])
        self.drag((300, 200), (600, 500))
        before = self.picture()
        for size in ((640, 360), (900, 520), self.SIZE):
            pg.display.set_mode(size, pg.RESIZABLE)
            self.app.render()
            self.window.show(self.app.view)
        self.assertEqual(self.picture(), before)


class Fixes(Case):
    def test_spray_paints(self):
        self.app.set_thickness(30)
        self.click(layout.TOOL_BUTTONS["spray"])
        blank = self.picture()
        self.drag(CENTRE)
        self.assertNotEqual(self.picture(), blank)

    def test_undo_after_letting_go_outside_the_canvas(self):
        self.click(layout.TOOL_BUTTONS["fillrect"])
        self.drag((100, 100), (200, 200))
        one = self.picture()
        self.drag((800, 500), (900, 760))
        self.assertEqual(self.at(850, 600), BLACK)
        self.click(layout.ACTIONS["undo"])
        self.assertEqual(self.picture(), one)

    def test_filling_with_the_same_colour(self):
        self.app.set_colour(WHITE)
        self.click(layout.TOOL_BUTTONS["fill"])
        self.drag(CENTRE)
        self.assertEqual(self.at(*CENTRE), WHITE)

    def test_outlined_oval_dragged_upwards_is_hollow(self):
        self.click(layout.TOOL_BUTTONS["drawoval"])
        self.drag((300, 500), (600, 200))
        self.assertEqual(self.at(450, 350), WHITE)

    def test_outlined_rectangle_stays_in_its_box(self):
        self.app.set_thickness(12)
        self.click(layout.TOOL_BUTTONS["drawrect"])
        self.drag((600, 500), (300, 200))
        self.assertEqual(self.at(450, 350), WHITE)
        self.app.canvas.fill(WHITE, (298, 198, 305, 305))
        self.assertEqual(set(self.picture()), {255})

    def test_filter_runs_once_while_held(self):
        self.click(layout.TOOL_BUTTONS["invert"])
        self.drag((100, 100), (200, 200), (300, 300))
        self.assertEqual(self.at(*CENTRE), BLACK)

    def test_saving(self):
        folder = tempfile.mkdtemp()
        for typed, expected in (("one", "one.png"), ("two.png", "two.png"), ("three.JPG", "three.JPG"), ("", None)):
            path = os.path.join(folder, typed) if typed else ""
            with mock.patch.object(dialogs, "_parent"), \
                    mock.patch("tkinter.filedialog.asksaveasfilename", lambda **_: path):
                self.click(layout.ACTIONS["save"])
            if expected:
                self.assertTrue(os.path.exists(os.path.join(folder, expected)))
        self.assertEqual(sorted(os.listdir(folder)), ["one.png", "three.JPG", "two.png"])

    def test_opening_something_that_is_not_a_picture(self):
        for path in ("", os.path.abspath(__file__), "missing.png"):
            with mock.patch.object(dialogs, "_parent"), \
                    mock.patch("tkinter.filedialog.askopenfilename", lambda **_: path):
                self.click(layout.ACTIONS["open"])
        self.assertEqual(self.app.selected, "pencil")


class Features(Case):
    def test_shortcuts(self):
        blank = self.picture()
        self.click(layout.TOOL_BUTTONS["fillrect"])
        self.drag((300, 200), (600, 500))
        drawn = self.picture()
        for key, mod, expected in ((pg.K_z, pg.KMOD_LCTRL, blank), (pg.K_y, pg.KMOD_LCTRL, drawn),
                                   (pg.K_z, pg.KMOD_LCTRL, blank),
                                   (pg.K_z, pg.KMOD_LCTRL | pg.KMOD_LSHIFT, drawn)):
            self.key(key, mod)
            self.assertEqual(self.picture(), expected)
        with mock.patch.object(dialogs, "ask_save", return_value=None) as ask:
            self.key(pg.K_s, pg.KMOD_LCTRL)
        ask.assert_called_once()

    def test_brush_size(self):
        slider = layout.SLIDER
        self.drag_view(slider.center, (slider.right + 200, slider.centery))
        self.assertEqual(self.app.thickness, app.BIGGEST_BRUSH)
        self.drag_view((slider.x + 1, slider.centery))
        self.assertEqual(self.app.thickness, 1)
        self.key(pg.K_RIGHTBRACKET)
        self.event(pg.MOUSEBUTTONDOWN, layout.CANVAS.center, button=4)
        self.assertEqual(self.app.thickness, 3)

    def test_team_colours(self):
        self.assertEqual(set(teams.TEAM_COLOURS), set(layout.TEAMS))
        for colour, box in zip(self.app.swatches, self.app.swatch_boxes):
            self.click(box)
            self.assertEqual(self.app.colour, colour)

    def test_text(self):
        self.app.set_colour((200, 0, 0))
        self.click(layout.TOOL_BUTTONS["text"])
        blank = self.picture()
        self.drag((300, 300))
        for letter in "MVPx[":
            self.key(ord(letter.lower()), text=letter)
        self.key(pg.K_BACKSPACE)
        self.key(pg.K_BACKSPACE)
        text = self.app.floating
        self.assertEqual(text.text, "MVP")
        width = text.rect.width
        self.drag(text.rect.bottomright, (text.rect.right + 200, text.rect.bottom + 100))
        self.assertGreater(text.rect.width, width * 1.5)
        self.assertEqual(self.picture(), blank)  # not stuck down yet
        self.key(pg.K_RETURN)
        self.assertIsNone(self.app.floating)
        self.assertNotEqual(self.picture(), blank)
        self.key(pg.K_z, pg.KMOD_LCTRL)
        self.assertEqual(self.picture(), blank)

    def test_stamp_can_be_moved_resized_and_dropped(self):
        blank = self.picture()
        self.click(layout.STAMP_BUTTONS[4])
        self.drag((100, 100), (200, 200), (300, 300))
        stamp = self.app.floating
        self.drag((200, 200), (500, 400))
        self.assertAlmostEqual(stamp.rect.x, 400, delta=3)
        self.drag(stamp.rect.bottomright, (800, 650))
        self.assertAlmostEqual(stamp.rect.right, 800, delta=3)
        self.assertEqual(self.picture(), blank)
        self.drag((50, 50))  # click away
        self.assertIsNone(self.app.floating)
        self.assertNotEqual(self.picture(), blank)
        self.drag((100, 100))  # a plain click gives a normal size
        self.assertEqual(max(self.app.floating.rect.size), 220)
        self.key(pg.K_ESCAPE)
        self.assertIsNone(self.app.floating)

    def test_shift_makes_perfect_shapes(self):
        with mock.patch("pygame.key.get_mods", lambda: pg.KMOD_LSHIFT):
            self.click(layout.TOOL_BUTTONS["fillrect"])
            self.drag((300, 300), (500, 350))
            self.assertEqual(self.at(490, 490), BLACK)
            self.assertEqual(self.at(510, 350), WHITE)
            self.click(layout.TOOL_BUTTONS["line"])
            self.drag((600, 100), (900, 115))
            self.assertEqual(self.at(890, 100), BLACK)
            self.assertEqual(self.at(890, 115), WHITE)
            self.click(layout.STAMP_BUTTONS[0])
            self.drag((100, 100), (400, 130))
            w, h = self.app.floating.rect.size
            iw, ih = self.app.floating.image.get_size()
            self.assertAlmostEqual(w / h, iw / ih, delta=0.02)

    def test_changing_team_keeps_the_picture(self):
        self.click(layout.TOOL_BUTTONS["fillrect"])
        self.drag((300, 200), (600, 500))
        before = self.picture()
        bulls = layout.TEAM_BUTTONS["Bulls"].center
        x, y = self.to_window(bulls)
        click = pg.event.Event(pg.MOUSEBUTTONDOWN, pos=(round(x), round(y)), button=1)
        with mock.patch("pygame.event.get", lambda: [click]):
            self.click(layout.ACTIONS["team"])
        self.assertEqual((self.app.team, self.picture()), ("Bulls", before))
        escape = pg.event.Event(pg.KEYDOWN, key=pg.K_ESCAPE, mod=0)
        with mock.patch("pygame.event.get", lambda: [escape]):
            self.click(layout.ACTIONS["team"])
        self.assertEqual(self.app.team, "Bulls")

    def test_court_and_jersey(self):
        purple = self.app.swatches[0]
        self.click(layout.TEMPLATE_BUTTONS[0])
        self.drag(CENTRE)
        self.assertEqual(self.at(5, 5), purple)
        self.click(layout.TEMPLATE_BUTTONS[1])
        self.drag(CENTRE)
        self.app.set_colour((0, 200, 0))
        self.click(layout.TOOL_BUTTONS["fill"])
        self.drag(CENTRE)
        self.assertEqual(self.at(500, 600), (0, 200, 0))
        self.assertEqual(self.at(30, 30), WHITE)  # the fill stays inside the jersey


if __name__ == "__main__":
    unittest.main()
