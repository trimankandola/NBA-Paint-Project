"""Undo and redo. Each step keeps only the part of the canvas that changed."""
import numpy as np
from pygame import Rect, surfarray

MAX_BYTES = 200 * 1024 * 1024  # forget the oldest steps past this


class History:
    def __init__(self, canvas):
        self.canvas = canvas
        self.saved = canvas.copy()  # the canvas as of the last step
        self.undo_steps = []        # (rect, pixels before, pixels after)
        self.redo_steps = []
        self.bytes = 0

    def commit(self):
        """Remember the canvas as a new step, if anything changed."""
        area = self._changed_area()
        if not area:
            return
        step = (area, self.saved.subsurface(area).copy(), self.canvas.subsurface(area).copy())
        self.saved.blit(step[2], area)
        self.undo_steps.append(step)
        self.redo_steps.clear()
        self.bytes = sum(self._size(s) for s in self.undo_steps)
        while self.bytes > MAX_BYTES:
            self.bytes -= self._size(self.undo_steps.pop(0))

    def undo(self):
        if self.undo_steps:
            step = self.undo_steps.pop()
            self.redo_steps.append(step)
            self._restore(step[0], step[1])

    def redo(self):
        if self.redo_steps:
            step = self.redo_steps.pop()
            self.undo_steps.append(step)
            self._restore(step[0], step[2])

    def _restore(self, area, pixels):
        self.saved.blit(pixels, area)
        self.canvas.blit(self.saved, (0, 0))

    def _changed_area(self):
        r, g, b, _ = self.canvas.get_masks()
        changed = (surfarray.pixels2d(self.canvas) ^ surfarray.pixels2d(self.saved)) & (r | g | b) != 0
        xs = np.flatnonzero(changed.any(axis=1))
        ys = np.flatnonzero(changed.any(axis=0))
        if not len(xs):
            return Rect(0, 0, 0, 0)
        return Rect(int(xs[0]), int(ys[0]), int(xs[-1] - xs[0]) + 1, int(ys[-1] - ys[0]) + 1)

    @staticmethod
    def _size(step):
        return 2 * step[0].width * step[0].height * 4
