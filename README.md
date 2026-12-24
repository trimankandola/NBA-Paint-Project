# NBA Paint Project

A paint program with an NBA theme, made with Python and pygame. Pick your
favourite team, and the window, stamps and backgrounds change to match.

I wrote the first version in high school in 2019. In 2026 it was reorganized,
made faster, and given new features and a window that fits any screen.

## Run it

You need Python 3 (tested with 3.12).

    pip install -r requirements.txt
    python main.py

Click the first screen, then click a team.

## What it can do

- Pencil, brush, eraser, spray can, highlighter, line, fill, eyedropper and text
- Filled and outlined ovals and rectangles
- Invert, pixelate, black and white, and sepia filters
- Stamps, backgrounds and colours for all 30 teams
- A blank court and jersey to design on, in your team's colours
- Open a picture, save your drawing, undo and redo
- Change team without losing your drawing

The window can be any size. Your drawing is always 1000 x 700 pixels.

**Stamps, pictures and text** can be moved by dragging them, and resized by
dragging a corner. Click somewhere else, or press Enter, to stick them down.

| Key | What it does |
|---|---|
| Ctrl+Z, Ctrl+Y | Undo, redo |
| Ctrl+S, Ctrl+O | Save, open a picture |
| Mouse wheel, `[` and `]` | Brush size |
| Shift while dragging | Perfect squares, circles, straight lines; stamps keep their shape |
| Enter | Stick down the stamp or text |
| Esc or Delete | Throw away the stamp or text |
| F11 | Full screen |

## Where things are

| Folder | What is in it |
|---|---|
| `nba_paint/app.py` | The buttons, the mouse, the keyboard and the main loop |
| `nba_paint/window.py` | Fits the program to any window size |
| `nba_paint/tools.py` | One small class for each tool |
| `nba_paint/floating.py` | Stamps and text that can be moved and resized |
| `nba_paint/templates.py` | Draws the court and the jersey |
| `nba_paint/teams.py` | Team colours |
| `nba_paint/effects.py` | The filters and the fill |
| `nba_paint/history.py` | Undo and redo |
| `nba_paint/layout.py` | Teams, buttons and file locations |
| `assets/` | Pictures the program uses |
| `extras/` | The original 2019 code, plus art that is not used |
| `tests/` | Checks the new features, and that the tools still paint like the original |

Run the tests with `python -m unittest discover tests`.

To make a version for people who do not have Python, see `build_exe.py`.

To run the original, use `git checkout d7cc38e` and start
`Triman's_NBA_Paint_Project.py`.
