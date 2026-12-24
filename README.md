# NBA Paint Project

A paint program with an NBA theme, made with Python and pygame. Pick your
favourite team, and the window, stamps and backgrounds change to match.

I wrote the first version in high school in 2019. In 2026 the code was
reorganized and made faster, while painting exactly the same pictures.

## Run it

You need Python 3 (tested with 3.12).

    pip install -r requirements.txt
    python main.py

Click the first screen, then click a team.

## What it can do

- Pencil, brush, eraser, spray can, highlighter, line, fill and eyedropper
- Filled and outlined ovals and rectangles
- Invert, pixelate, black and white, and sepia filters
- Stamps and backgrounds for all 30 teams
- Upload a picture, save your drawing, undo and redo
- Scroll the mouse wheel to change the brush size

## Where things are

| Folder | What is in it |
|---|---|
| `nba_paint/app.py` | The window, the mouse and the main loop |
| `nba_paint/tools.py` | One small class for each tool |
| `nba_paint/effects.py` | The filters and the fill |
| `nba_paint/history.py` | Undo and redo |
| `nba_paint/layout.py` | Teams, buttons and file locations |
| `assets/` | Pictures the program uses |
| `extras/` | The original 2019 code, plus art that is not used |
| `tests/` | Checks that every tool still paints what the original painted |

Run the tests with `python -m unittest discover tests`.

To run the original, use `git checkout d7cc38e` and start
`Triman's_NBA_Paint_Project.py`.
