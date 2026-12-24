"""Check that the tools still paint exactly what the 2019 original painted.

    python -m unittest discover tests

Pictures that are different on purpose are listed in CHANGED, with the reason.
On any other mismatch, the pictures are saved so you can look at them.
"""
import json
import os
import sys
import tempfile
import unittest
from concurrent.futures import ProcessPoolExecutor

os.environ.update(SDL_VIDEODRIVER="dummy", PYGAME_HIDE_SUPPORT_PROMPT="1")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import scenarios as s  # noqa: E402
from nba_paint import app, layout  # noqa: E402

CHANGED = {
    name: reason
    for reason, names in {
        "strokes now include their last point, so a click paints a dot, "
        "and they carry on past the edge of the canvas":
            "brush brush_leaving_canvas drag_from_toolbar eraser line thin_line",
        "the highlighter now reaches the bottom of the canvas": "highlighter_twice",
        "outlined ovals dragged upwards are no longer solid": "drawoval_1 drawoval_8 drawoval_30",
        "outlined rectangles no longer have stray lines": "drawrect_1 drawrect_8 drawrect_30",
        "shapes follow the mouse outside the canvas": "shape_off_canvas",
        "stamps and pictures can be moved before they stick":
            "all_stamps stamp_again_without_reselecting stamp_reselected uploaded saved_file",
        "only a press on the palette picks a colour": "colour_changes_when_dragged_over_palette",
        "undo skips clicks that changed nothing": "undo_after_eyedropper released_off_canvas",
        "11 pixels are one shade off": "team_03_back2",
    }.items()
    for name in names.split()
}

with open(os.path.join(HERE, "original.json")) as f:
    ORIGINAL = json.load(f)
JOBS = {f.__name__: (f.__name__, None) for f in s.SCENARIOS}
JOBS.update({f"team_{team}": ("teams", i) for i, team in enumerate(layout.TEAMS)})

# Where the buttons are now.
s.TOOL.update({name: box.center for name, box in layout.TOOL_BUTTONS.items()})
s.TOOL.update({name: box.center for name, box in layout.ACTIONS.items()}, upload=layout.ACTIONS["open"].center)
s.TOOL.update({f"back{i + 1}": box.center for i, box in enumerate(layout.BACKGROUND_BUTTONS)})
s.STAMPS[:] = [box.center for box in layout.STAMP_BUTTONS]
s.COLOURS.update({name: (x + layout.PALETTE.x, y - 700 + layout.PALETTE.y)
                  for name, (x, y) in s.COLOURS.items()})


def play(m, scenario):
    """Run the current app at full size, so window and view positions are the same."""
    class Spy(app.PaintApp):
        def __init__(self, *args):
            super().__init__(*args)
            self.thickness = 1  # like the original
            m.app, m.get_canvas = self, lambda: self.canvas

    m.assets = {"NBALogo.png": layout.ASSETS / "ui" / "NBALogo.png"}
    m.on_splash = lambda pos: (round(pos[0] * 0.9) + layout.SPLASH.x, round(pos[1] * 0.9))
    real, app.PaintApp = app.PaintApp, Spy
    try:
        return s.play(m, scenario, lambda: app.main(layout.VIEW))
    finally:
        app.PaintApp = real


def find_differences(job):
    """Runs in its own process. Returns (number of pictures, different ones, folder)."""
    name, team = job
    m = s.Mouse()
    scenario = getattr(s, name) if team is None else lambda m: s.teams(m, [team])
    shots = play(m, scenario)
    different = [name for name in shots if shots[name] != ORIGINAL[name] and name not in CHANGED]
    folder = tempfile.mkdtemp(prefix="nba_paint_") if different else None
    m.save_pictures(folder, different)
    return len(shots), different, folder


class MatchesOriginal(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pool = ProcessPoolExecutor(max_workers=min(8, os.cpu_count()))
        cls.results = {name: cls.pool.submit(find_differences, job) for name, job in JOBS.items()}

    @classmethod
    def tearDownClass(cls):
        cls.pool.shutdown()

    def check(self, name):
        count, different, folder = self.results[name].result()
        self.assertGreater(count, 0)
        self.assertEqual(different, [], f"pictures are in {folder}")


for name in JOBS:
    setattr(MatchesOriginal, "test_" + name, lambda self, name=name: self.check(name))

if __name__ == "__main__":
    unittest.main()
