"""Effects on the whole canvas. NumPy works on all the pixels at once."""
import numpy as np
from pygame import surfarray

BLOCK = 10  # size of the squares made by pixelate


def invert(canvas):
    pixels = surfarray.pixels3d(canvas)
    pixels[:] = 255 - pixels


def greyscale(canvas):
    pixels = surfarray.pixels3d(canvas)
    pixels[:] = (pixels.sum(axis=2, dtype=np.uint16) // 3)[:, :, None]


def sepia(canvas):
    pixels = surfarray.pixels3d(canvas)
    r, g, b = (pixels[:, :, i].astype(np.float64) for i in range(3))
    pixels[:, :, 0] = np.minimum(r * 0.393 + g * 0.769 + b * 0.189, 255)
    pixels[:, :, 1] = np.minimum(r * 0.349 + g * 0.686 + b * 0.168, 255)
    pixels[:, :, 2] = r * 0.272 + g * 0.534 + b * 0.131


def pixelate(canvas):
    """Give each square the average colour of the square one pixel down and right."""
    pixels = surfarray.pixels3d(canvas)
    columns = (pixels.shape[0] - 1) // BLOCK
    rows = (pixels.shape[1] - 1) // BLOCK
    width, height = columns * BLOCK, rows * BLOCK
    blocks = pixels[1:width + 1, 1:height + 1].reshape(columns, BLOCK, rows, BLOCK, 3)
    average = blocks.sum(axis=(1, 3), dtype=np.uint32) // BLOCK ** 2
    pixels[:width, :height] = average.repeat(BLOCK, axis=0).repeat(BLOCK, axis=1)


def flood_fill(canvas, start, colour):
    """Fill the area of matching colour around `start`, one run of pixels at a time."""
    old = canvas.get_at(start)[:3]
    if old == tuple(colour)[:3]:
        return
    pixels = surfarray.pixels3d(canvas)
    match = (pixels == old).all(axis=2).T  # match[y, x]
    rows = [bytearray(row.tobytes()) for row in match]  # 1 = still to fill
    width, height = canvas.get_size()
    todo = [start]
    while todo:
        x, y = todo.pop()
        row = rows[y]
        if not row[x]:
            continue
        left = row.rfind(0, 0, x) + 1
        right = row.find(0, x)
        if right == -1:
            right = width
        row[left:right] = bytes(right - left)
        for next_y in (y - 1, y + 1):
            if 0 <= next_y < height:
                # Queue one pixel from every run that touches this one.
                other = rows[next_y]
                x = other.find(1, left, right)
                while x != -1:
                    todo.append((x, next_y))
                    gap = other.find(0, x, right)
                    x = other.find(1, gap, right) if gap != -1 else -1
    left_over = np.frombuffer(b"".join(rows), dtype=bool).reshape(height, width)
    pixels[(match & ~left_over).T] = tuple(colour)[:3]
