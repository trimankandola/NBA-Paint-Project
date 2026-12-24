"""Where everything is: files on disk and rectangles in the window."""
from pathlib import Path

from pygame import Rect

ASSETS = Path(__file__).resolve().parent.parent / "assets"

WINDOW = (1200, 900)
CANVAS = Rect(200, 0, 1000, 700)
PALETTE = Rect(0, 700, 200, 200)

# Top left corner: the selected tool and the selected colour.
TOOL_ICON = Rect(40, 90, 60, 45)
COLOUR_SWATCH = Rect(102, 90, 58, 47)

SAVE = Rect(855, 715, 60, 75)
UPLOAD = Rect(915, 715, 60, 75)
UNDO = Rect(855, 805, 60, 75)
REDO = Rect(915, 805, 60, 75)

# In the order they appear on the team screen, six per row.
TEAMS = [
    "76ers", "Bucks", "Bulls", "Cavaliers", "Celtics", "Clippers",
    "Grizzlies", "Hawks", "Heat", "Hornets", "Jazz", "Kings",
    "Knicks", "Lakers", "Magic", "Mavericks", "Nets", "Nuggets",
    "Pacers", "Pelicans", "Pistons", "Raptors", "Rockets", "Spurs",
    "Suns", "Thunder", "Timberwolves", "Trailblazers", "Warriors", "Wizards",
]
TEAM_BUTTONS = {
    team: Rect(180 + 140 * (i % 6), 200 + 140 * (i // 6), 140, 140)
    for i, team in enumerate(TEAMS)
}

TOOL_BUTTONS = {
    "pencil": Rect(0, 188, 50, 45),
    "eraser": Rect(50, 188, 50, 45),
    "filloval": Rect(100, 188, 50, 45),
    "fillrect": Rect(150, 188, 50, 45),
    "brush": Rect(0, 241, 50, 45),
    "spray": Rect(50, 241, 50, 45),
    "drawoval": Rect(100, 241, 50, 45),
    "drawrect": Rect(150, 241, 50, 45),
    "line": Rect(0, 296, 50, 45),
    "fill": Rect(50, 296, 50, 45),
    "highlighter": Rect(100, 296, 50, 45),
    "eyedropper": Rect(150, 296, 50, 45),
    "clear": Rect(0, 380, 100, 60),
    "backcolour": Rect(100, 380, 100, 60),
    "invert": Rect(0, 440, 100, 60),
    "pixelate": Rect(100, 440, 100, 60),
    "greyscale": Rect(0, 500, 100, 60),
    "sepia": Rect(100, 500, 100, 60),
}

# Two team backgrounds on the bottom row, two shared ones above them.
BACKGROUND_BUTTONS = [
    Rect(0, 645, 100, 55), Rect(100, 645, 100, 55),
    Rect(0, 590, 100, 55), Rect(100, 590, 100, 55),
]
# Four team stamps and six shared ones, five per row.
STAMP_BUTTONS = [
    Rect(215 + 89 * (i % 5), 715 + 85 * (i // 5), 89, 85) for i in range(10)
]


def background_files(team):
    folder = ASSETS / "teams" / team
    shared = ASSETS / "backgrounds"
    return [folder / "BP1.png", folder / "BP2.png", shared / "BP3.png", shared / "BP4.png"]


def stamp_files(team):
    folder = ASSETS / "teams" / team
    return ([folder / f"Pic{i}.png" for i in range(1, 5)]
            + [ASSETS / "stamps" / f"Pic{i}.png" for i in range(5, 11)])
