"""Sky Carp — render with scribble-film's scripts/render.py."""

from pathlib import Path

import numpy as np
from compositor import Panorama
from numpy import cos, pi, sin
from pen import ink, lift, resample

SIZE = 1280, 960
FRAMES = 288
FAST = [(0.19, 0.39), (0.65, 0.83)]
paper = Panorama(Path(__file__).with_name("tide.jpg"), 960, width=4980)
cream = (255, 246, 202)
fire = (255, 78, 35)
gold = (255, 185, 34)


def paint(p):
    return paper.window(p - 0.115, SIZE)[:, :, :3]


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def draw(p, i, rng):
    t = 2 * pi * p
    beat = 5 * t
    q = smooth((p - 0.21) / 0.16) * smooth((0.84 - p) / 0.15)
    tail = smooth((p - 0.235) / 0.18) * smooth((0.85 - p) / 0.12)
    stretch = sin(pi * q)
    x = 665 + 54 * sin(2 * t - 0.5) + 44 * q + 33 * q * sin(4 * t)
    y = (
        555
        + 38 * sin(3 * t - 1)
        - 193 * smooth((p - 0.17) / 0.24) * smooth((0.82 - p) / 0.18)
        - 38 * q * cos(4 * t - 0.9)
    )
    roll = (
        0.095 * cos(3 * t - 1)
        - q * (0.85 + 0.24 * sin(3 * t))
        + stretch * (-0.42 if p < 0.5 else 0.63)
    )
    mat = np.array([[cos(roll), sin(roll)], [-sin(roll), cos(roll)]])
    lines = []

    def pen(path, w=6, color=cream, speed=0.81, prob=0.3, alpha=1, world=False):
        path = np.array(path)
        if not world:
            path = path.astype(float)
            path[:, 1] *= 1 + q * 0.087 * sin(beat + path[:, 0] / 110)
            path = path @ mat + [x, y]
        s = ink(
            rng,
            path,
            w=w,
            col=color,
            speed=speed,
            loose=speed,
            wob=2.4 * speed,
            a=alpha,
            slot="fx" if world else "carp",
        )
        lines.extend(lift(rng, s, prob=prob, gap=(18, 60)))

    def morph(a, b, fraction=q):
        return (1 - fraction) * resample(a, 56) + fraction * resample(b, 56)

    def oval(cx, cy, rx, ry, turns=1.3):
        a = np.linspace(0, 2 * pi * turns, 68)
        return np.c_[cx + rx * cos(a), cy + ry * sin(a)]

    wag = (1 - q) * 37 * sin(beat)
    for side in (-1, 1):
        for j in range(5):
            u = np.linspace(0, 1, 68)
            length = (178 + j * 12) * (1 - tail) + tail * (272 + 11 * j)
            dx = -162 - u * length
            dy = wag * (1 - u) + u * (
                sin(beat - 2.5 * u) * 86 + side * (112 - j * 19)
            ) * (1 - tail)
            dy += tail * (
                u**0.8 * (113 + 71 * sin(beat * 0.6 - 6 * u)) + side * j * 2 * u
            )
            pen(np.c_[dx, dy], 6 if j < 3 else 3, cream if j != 2 else gold, 0.96)
        if tail > 0.25:
            for u in (0.28, 0.55, 0.81):
                bx = -162 - u * (208 + tail * 86)
                by = wag * (1 - u) + tail * u**0.8 * (
                    113 + 71 * sin(beat * 0.6 - 6 * u)
                )
                bow = np.array(
                    [[0, 0], [14, side * 29], [-17, side * 34], [0, 0], [2, side * 21]]
                )
                pen([bx, by] + bow * tail, 10, fire, 0.49, 0)
        fin = [
            [70, side * 47],
            [21, side * 102],
            [-75, side * (139 + 16 * cos(beat))],
            [-52, side * 93],
            [-58, side * 77],
            [11, side * 47],
        ]
        spar = [
            [196, 0],
            [64, side * 168],
            [62, side * 180],
            [62, side * 98],
            [62, side * 60],
            [62, 0],
        ]
        for j in range(3):
            pen(
                morph(fin, spar) + rng.normal(0, 3, (1, 2)),
                5 + j,
                cream,
                0.65 + j * 0.11,
            )
        for j in range(4):
            k = j * 6
            flank = [
                [-170, wag],
                [-107, side * 31 + 0.4 * wag],
                [-24, side * (74 - k)],
                [66, side * (86 - k)],
                [139, side * (66 - k)],
                [189, side * 31],
                [207, 0],
            ]
            sail = [[-170, 0], [63, side * (177 - k)], [202, 0]]
            edge = morph(flank, sail)
            edge[:, 1] += side * stretch * 32 * sin(np.linspace(0, pi, len(edge)))
            pen(edge[:: (-1) ** j], 7 - j * 0.75, cream, 0.66 + j * 0.11)
    pen(
        [
            [-162 - 168 * (1 - tail), 61 * sin(beat - 2.5) * (1 - tail)],
            [-162, wag],
            [0, 0],
            [211, 0],
        ],
        5,
        cream,
        0.86,
    )
    for j in range(3):
        gill = [[101, -67], [81, -20], [91, 33], [124, 63], [112, 18], [95, -12]]
        cross = [[62, -163], [62, 0], [62, 165], [55, 38], [65, -40], [61, 0]]
        pen(morph(gill, cross) + rng.normal(0, 4, (1, 2)), 5, cream, 0.68)
    a = np.linspace(0, 1, 210)
    for j in range(3):
        coil = np.c_[
            58 - 144 * a + 21 * cos(12 * pi * a),
            48 * sin(12 * pi * a) * sin(pi * a) - 15,
        ]
        hatch = np.c_[58 - 192 * a, (1 - a) * 149 * (0.5 + 0.5 * sin(27 * pi * a))]
        pen(morph(coil, hatch) + rng.normal(0, 5, (1, 2)), 10 - j, fire, 0.77)
    for j in range(2):
        pen(
            morph(oval(147, -24, 13 + j * 2, 12 + j, 1.65), oval(62, 0, 20, 20, 2)),
            6,
            cream,
            0.39,
            0,
        )
    pen(morph(oval(147, -24, 3, 3), oval(62, 0, 10, 10)), 10, gold, 0.33, 0)
    if q < 0.84:
        for sign in (-1, 1):
            pen(
                [
                    [202, 0],
                    [220, sign * 10],
                    [243, sign * 12],
                    [242, sign * 31],
                    [212, sign * 32],
                ],
                3.5,
                cream,
                0.64,
            )
    for k in range(9):
        u = (2 * p + k / 9) % 1
        sx = 419 - u * 570
        sy = 538 - 151 * q + 84 * sin(k * 7.9) - 135 * u
        if u < 0.84:
            pen(
                oval(sx, sy, 5 + u * 13, 5 + u * 13, 1.08),
                3.5,
                cream,
                0.42,
                0,
                alpha=sin(pi * u / 0.84) * 0.89,
                world=True,
            )
    for hit in (0.211, 0.757):
        dt = (p - hit) * 4.8
        if 0 <= dt < 0.51:
            dust = np.random.default_rng(42)
            for j in range(26):
                vx, vy = dust.uniform(-1160, 670), dust.uniform(-910, -140)
                a = np.linspace(max(0, dt - 0.075), dt, 10)
                pen(
                    np.c_[646 + vx * a, 547 + vy * a + 1170 * a * a],
                    dust.uniform(5, 14),
                    gold if j % 4 == 0 else cream,
                    0.8,
                    0,
                    1 - dt / 0.52,
                    True,
                )
    return lines
