"""Where everything is: files on disk and rectangles in the view.

The view is always 1440 x 810 (widescreen). window.py scales it to the window.

    +-------+----------------------+--------+
    | tools |                      |  logo  |
    |       |        canvas        | stamps |
    |       |                      |        |
    +-------+----------------------+ colours|
    |        control strip         |        |
    +------------------------------+--------+
"""
from pathlib import Path

from pygame import Rect

ASSETS = Path(__file__).resolve().parent.parent / "assets"

VIEW = (1440, 810)
CANVAS = Rect(200, 0, 1000, 700)
STRIP = Rect(0, 702, 1200, 108)
TEAM_LOGO = Rect(1215, 0, 210, 200)
STAMP_PANEL = Rect(1208, 200, 224, 396)
PALETTE = Rect(1220, 604, 200, 200)

# Top left corner: the selected tool and the selected colour.
TOOL_ICON = Rect(40, 90, 60, 45)
COLOUR_SWATCH = Rect(102, 90, 58, 47)

# The control strip.
ACTIONS = {
    "save": Rect(12, 708, 60, 75),
    "open": Rect(74, 708, 60, 75),
    "undo": Rect(136, 708, 60, 75),
    "redo": Rect(198, 708, 60, 75),
    "team": Rect(1072, 716, 116, 60),
}
SLIDER = Rect(372, 716, 218, 60)
TEAM_COLOURS = Rect(612, 722, 252, 48)
TEMPLATE_BUTTONS = [Rect(884, 716, 84, 59), Rect(976, 716, 84, 59)]
CAPTION_Y = 795

# In the order they appear on the team screen, six per row.
TEAMS = [
    "76ers", "Bucks", "Bulls", "Cavaliers", "Celtics", "Clippers",
    "Grizzlies", "Hawks", "Heat", "Hornets", "Jazz", "Kings",
    "Knicks", "Lakers", "Magic", "Mavericks", "Nets", "Nuggets",
    "Pacers", "Pelicans", "Pistons", "Raptors", "Rockets", "Spurs",
    "Suns", "Thunder", "Timberwolves", "Trailblazers", "Warriors", "Wizards",
]
# The 1200 x 900 splash screens are shown at 90% size, in the middle.
SPLASH = Rect(180, 0, 1080, 810)
TEAM_BUTTONS = {
    team: Rect(SPLASH.x + 162 + 126 * (i % 6), 180 + 126 * (i // 6), 126, 126)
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
    "text": Rect(280, 720, 70, 52),
}

# Two team backgrounds on the bottom row, two shared ones above them.
BACKGROUND_BUTTONS = [
    Rect(0, 645, 100, 55), Rect(100, 645, 100, 55),
    Rect(0, 590, 100, 55), Rect(100, 590, 100, 55),
]
# Four team stamps and six shared ones, two per row.
STAMP_BUTTONS = [
    Rect(1212 + 108 * (i % 2), 204 + 78 * (i // 2), 108, 76) for i in range(10)
]


def background_files(team):
    folder = ASSETS / "teams" / team
    shared = ASSETS / "backgrounds"
    return [folder / "BP1.png", folder / "BP2.png", shared / "BP3.png", shared / "BP4.png"]


def stamp_files(team):
    folder = ASSETS / "teams" / team
    return ([folder / f"Pic{i}.png" for i in range(1, 5)]
            + [ASSETS / "stamps" / f"Pic{i}.png" for i in range(5, 11)])


def team_colour_boxes(colours):
    """One square for each colour, side by side."""
    width = min(48, TEAM_COLOURS.width // len(colours))
    left = TEAM_COLOURS.centerx - width * len(colours) // 2
    return [Rect(left + i * width + 2, TEAM_COLOURS.centery - width // 2 + 2, width - 4, width - 4)
            for i in range(len(colours))]
