"""Build a version for people without Python: dist/NBA Paint.zip

    python -m pip install pyinstaller pillow
    python build_exe.py
"""
import shutil
from pathlib import Path

import PyInstaller.__main__

HERE = Path(__file__).resolve().parent
NAME = "NBA Paint"

if __name__ == "__main__":
    PyInstaller.__main__.run([
        str(HERE / "main.py"), "--name", NAME, "--windowed", "--noconfirm", "--clean",
        "--add-data", f"{HERE / 'assets'}:assets",
        "--icon", str(HERE / "assets" / "tools" / "text.png"),
        "--exclude-module", "PIL",
        "--distpath", str(HERE / "dist"), "--workpath", str(HERE / "build"),
        "--specpath", str(HERE / "build"),
    ])
    print("Zipping...")
    print("Done:", shutil.make_archive(str(HERE / "dist" / NAME), "zip", HERE / "dist", NAME))
