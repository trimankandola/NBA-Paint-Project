"""The system's save and open windows."""
import tkinter
from tkinter import filedialog

_root = None


def _parent():
    global _root
    if _root is None:
        _root = tkinter.Tk()
        _root.withdraw()
    return _root


def ask_save():
    return filedialog.asksaveasfilename(parent=_parent(), title="Save the image as...")


def ask_open():
    return filedialog.askopenfilename(parent=_parent(), title="Open Image:")
