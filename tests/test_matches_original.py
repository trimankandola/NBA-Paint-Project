"""Check that every tool still paints exactly what the 2019 original painted.

    python -m unittest discover tests

On a mismatch, the pictures are saved so you can look at them.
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

with open(os.path.join(HERE, "original.json")) as f:
    ORIGINAL = json.load(f)
JOBS = {f.__name__: (f.__name__, None) for f in s.SCENARIOS}
JOBS.update({f"team_{team}": ("teams", i) for i, team in enumerate(layout.TEAMS)})


def find_differences(job):
    """Runs in its own process. Returns (number of pictures, different ones, folder)."""
    name, team = job
    m = s.Mouse()
    m.assets = {"NBALogo.png": layout.ASSETS / "ui" / "NBALogo.png"}
    scenario = getattr(s, name) if team is None else lambda m: s.teams(m, [team])
    shots = s.play(m, scenario, app.main)
    different = [name for name in shots if shots[name] != ORIGINAL[name]]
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
