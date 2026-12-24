"""An offline gesture test. Replace the orbit, marks and blank paint."""

import numpy as np

from pen import ink, lift

SIZE = (960, 720)
FRAMES = 192
FAST = [(0.3, 0.5), (0.8, 1)]


def paint(phase):
    return np.full((SIZE[1], SIZE[0], 3), [0.08, 0.06, 0.15], np.float32)


def draw(phase, i, rng):
    angle = 2 * np.pi * phase
    u = np.linspace(0, 1, 150)
    wind = np.sin(2 * angle)
    strokes = []
    for side in (-1, 1):
        for j in range(4):
            a = 2 * np.pi * u
            x = 480 + side * (120 - 120 * np.cos(a)) + 14 * np.sin(6 * a + angle)
            y = 360 + (50 + j * 8) * np.sin(a) - wind * 95 * (1 - np.cos(a))
            path = np.column_stack((x, y)) + rng.normal(0, 5, (1, 2))
            stroke = ink(rng, path, w=5, col=(255, 184, 49), speed=0.95 + j * 0.08)
            strokes.extend(lift(rng, stroke, prob=0.65))
    return strokes
