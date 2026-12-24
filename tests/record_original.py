"""Record tests/original.json by running the 2019 program, taken from git history.

    python tests/record_original.py [folder for the images]
"""
import concurrent.futures as cf
import contextlib
import io
import json
import os
import subprocess
import sys
import tarfile
import tempfile
import warnings

HERE = os.path.dirname(os.path.abspath(__file__))
ORIGINAL_COMMIT = "d7cc38e"
os.environ.update(SDL_VIDEODRIVER="dummy", PYGAME_HIDE_SUPPORT_PROMPT="1")
sys.path.insert(0, HERE)
import scenarios as s  # noqa: E402


def record(job):
    folder, name, index, images = job
    os.chdir(folder)
    warnings.simplefilter("ignore")
    m = s.Mouse()
    m.assets = {"NBALogo.png": "NBALogo.png"}
    source = open("Triman's_NBA_Paint_Project.py", encoding="utf-8").read()
    scenario = (lambda m: s.teams(m, [index])) if name == "teams" else getattr(s, name)

    def run():
        with contextlib.redirect_stdout(io.StringIO()):
            exec(compile(source, "original", "exec"), {"__name__": "__main__"})

    shots = s.play(m, scenario, run)
    if images:
        m.save_pictures(images, shots)
    return shots


if __name__ == "__main__":
    images = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else None
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        tar = subprocess.run(["git", "archive", ORIGINAL_COMMIT],
                             check=True, capture_output=True, cwd=os.path.dirname(HERE)).stdout
        tarfile.open(fileobj=io.BytesIO(tar)).extractall(folder, filter="data")
        jobs = [(folder, f.__name__, 0, images) for f in s.SCENARIOS]
        jobs += [(folder, "teams", i, images) for i in range(30)]
        shots = {}
        with cf.ProcessPoolExecutor(max_workers=min(8, os.cpu_count())) as pool:
            for result in pool.map(record, jobs):
                shots.update(result)
    with open(os.path.join(HERE, "original.json"), "w", newline="\n") as f:
        json.dump(shots, f, indent=1, sort_keys=True)
    print("recorded", len(shots), "pictures")
