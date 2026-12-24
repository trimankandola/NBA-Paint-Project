"""The system's save and open windows."""
import tkinter
from tkinter import filedialog

PICTURES = [("Pictures", "*.png *.jpg *.jpeg *.bmp"), ("All files", "*.*")]
ENDINGS = (".png", ".jpg", ".jpeg", ".bmp")

_root = None


def _parent():
    global _root
    if _root is None:
        _root = tkinter.Tk()
        _root.withdraw()
        _root.attributes("-topmost", True)
    return _root


def ask_save():
    """Returns None if the user cancelled."""
    path = filedialog.asksaveasfilename(
        parent=_parent(), title="Save the image as...", filetypes=PICTURES)
    if not path:
        return None
    return path if path.lower().endswith(ENDINGS) else path + ".png"


def ask_open():
    return filedialog.askopenfilename(
        parent=_parent(), title="Open Image:", filetypes=PICTURES) or None
