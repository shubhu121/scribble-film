"""Fair Wind — a sail fills so far that it lifts the hull as a pair of wings.
0–1.2s skim and heel, 1.2–2.1s beat clear, 2.1–3.45s flutter,
3.45–4.18s fold and land, 4.18–4.8s recover and skim.
Run with the scribble-film renderer. Three locally painted gouache strips.
"""

from math import cos, pi, sin, tau
from pathlib import Path

import numpy as np
from compositor import Panorama, over
from pen import ink, lift

SIZE = (1280, 960)
FRAMES = 288
SEED = 804
STARTS = [
    *range(0, 72, 6),
    *range(72, 128, 4),
    *range(128, 200, 4),
    *range(200, 260, 4),
    *range(260, 284, 6),
    284,
]
NAVY = (25, 25, 73)
FLAME = (248, 50, 27)
FOAM = (255, 248, 201)
basepath = Path(__file__).resolve().parent
sky = Panorama(basepath / "daybreak.png", 960)
coast = Panorama(basepath / "coast.png", 306)
sea = Panorama(basepath / "sea.png", 337)


def paint(phase):
    plate = sky.window(phase + 0.043, SIZE)[..., :3]
    plate[473:] = over(plate[473:], coast.window(phase + 0.012, (1280, 487)))
    plate[623:] = over(plate[623:], sea.window(phase + 0.68, (1280, 337)))
    return plate


def ease(t, a=0, b=1):
    x = max(0, min(1, (t - a) / (b - a)))
    return x * x * (3 - 2 * x)


def mix(a, b, f):
    return (1 - f) * np.asarray(a) + f * np.asarray(b)


def cubic(points, n=32):
    x = np.linspace(0, 1, n)[:, None]
    return (
        np.hstack(((1 - x) ** 3, 3 * x * (1 - x) ** 2, 3 * x * x * (1 - x), x**3))
        @ points
    )


def oval(c, x, y, a=0, b=2.33, steps=50):
    t = pi * np.linspace(a, b, steps)
    return c + np.column_stack((x * np.cos(t), y * np.sin(t)))


def wash(strokes, rng, n, stern, bow, flight):
    def mark(p, w, c=FOAM, sp=0.77):
        strokes.extend(lift(rng, ink(rng, p, w=w, speed=sp, col=c, wob=2.7), prob=0.46))

    touch = 1 - ease(flight, 0, 0.36)
    for x, sign in [(stern, -1), (bow, 1)]:
        if touch:
            for k in range(4):
                u = np.linspace(0, 1, 80)
                y = 28 * np.sin(11 * u + k) * np.exp(-2.8 * u) + 22 * u
                y += 8 * rng.normal() + 5 * np.sin(29 * u)
                v = 76 * sign * np.sin(8 * u) * (1 - u) - u * (280 if sign < 0 else 117)
                mark(x + touch * np.column_stack((v, y)), (6 + k) * touch)
    for start in (83, 237):
        age = (n - start) / 60
        if not 0 < age < 0.92:
            continue
        stream = np.random.default_rng(start)
        for k in range(88):
            side = (-1) ** k
            t = age - stream.uniform(0, 0.15)
            vy = -stream.uniform(255, 796)
            g = 2500
            vx = side * stream.uniform(85, 670) - 337
            x0 = (620 if start == 83 else 598) + side * stream.uniform(71, 224)
            tail = stream.uniform(0.02, 0.13)
            weight = stream.uniform(4, 13)
            if t < 0 or t >= -2 * vy / g:
                continue
            u = np.linspace(max(0, t - tail), t, 11)
            p = np.column_stack((x0 + vx * u, 755 + vy * u + g * u * u / 2))
            mark(p, weight, NAVY if k % 6 == 1 else FOAM, 0.55)


def draw(phase, i, rng):
    n = phase * FRAMES
    wind = tau * phase
    beat = tau * (n - 128) / 38
    q = min(ease(n, 76, 114), 1 - ease(n, 209, 248))
    a = min(ease(n, 74, 120), 1 - ease(n, 199, 248))
    b = min(ease(n, 86, 126), 1 - ease(n, 207, 253))
    fly = min(ease(n, 81, 130), 1 - ease(n, 202, 248))
    squash = np.exp(-(((n - 77) / 8) ** 2)) + np.exp(-(((n - 251) / 6) ** 2))
    rock = sin(5 * wind + 0.3)
    roll = (0.062 * cos(5 * wind) - 0.05 - 0.13 * squash) * (1 - q) + q * (
        0.15 + 0.13 * sin(3 * wind + 0.8)
    )
    rot = np.array([[cos(roll), sin(roll)], [-sin(roll), cos(roll)]])
    anchor = np.array(
        [
            643 + 45 * sin(2 * wind + 0.3) - 46 * sin(pi * fly),
            656
            + 13 * rock
            + 32 * squash
            - fly * (245 + 31 * sin(beat - 0.25) + 28 * cos(wind * 2)),
        ]
    )
    span = 1 - 0.64 * (0.5 - 0.5 * cos(beat)) ** 1.25
    puff = 18 * sin(9 * wind) + 66 * squash
    strokes = []

    def line(path, width=7, speed=0.70, wob=2.3, col=NAVY, gap=0.08, loose=0.76):
        p = np.array(path) @ rot + anchor
        s = ink(rng, p, w=width, col=col, speed=speed, loose=loose, wob=wob)
        strokes.extend(lift(rng, s, prob=gap, gap=(12, 32)))

    if fly < 0.36:
        for j in range(4):
            x = 198 - 24 * j
            y = 90 + 12 * j
            u = np.linspace(-1, 1, 105)
            line(
                np.column_stack(
                    (x * u + 34 * np.sin(14 * u + j), y + 5 * np.sin(u * 13 + j))
                ),
                7 - j,
                1.15,
                5,
                gap=0.65,
            )

    for side in (-1, 1):
        left = side < 0

        def surface(sail, wing, v, lag=0, side=side):
            k = (0.5 - 0.5 * cos(beat - lag)) ** 1.25
            w = np.array(wing) * [1 - 0.65 * k + side * 0.075 * sin(beat), 1 - 0.11 * k]
            w[:, 1] -= k * 0.17 * np.abs(np.array(wing)[:, 0])
            p = mix(sail, w, v) * [side, 1]
            p[:, 0] += side * sin(pi * v) * np.array([0, 24, 53, 0])
            return cubic(p)

        root = (12, -38)
        tip = (20, -422 + 85 * squash) if left else (26, -341 + 72 * squash)
        clew = (266, -45) if left else (210, -62)
        head = (390, -247)
        joint = (269, 20)
        lead = surface(
            [root, (21, -190), (10, -300), tip],
            [(5, -32), (64, -91), (298, -282), head],
            a,
        )
        edge = surface(
            [tip, (64, -345), (156 + puff, -142), clew]
            if left
            else [tip, (139 + puff, -248), (209 + puff, -130), clew],
            [head, (430, -192), (352, -31), joint],
            a,
        )
        foot = surface(
            [clew, (161, -11), (81, -42 + side * 14), root],
            [joint, (194, 60), (65, 24), (5, -32)],
            a,
        )
        stern = (264, 3) if left else (312, -18)
        corner = (198, 82) if left else (185, 82)
        deck = surface(
            [(0, 18), (82, 14), (205, 8), stern],
            [(0, 2), (102, -12), (192, -18), (267, 22)],
            b,
            0.55,
        )
        bilge = surface(
            [stern, (242, 40), (237, 65), corner]
            if left
            else [stern, (287, 33), (231, 74), corner],
            [(267, 22), (316, 77), (221, 235), (145, 205)],
            b,
            0.55,
        )
        keel = surface(
            [corner, (142, 90), (54, 87), (0, 87)],
            [(145, 205), (74, 193), (32, 84), (0, 2)],
            b,
            0.55,
        )
        cap = np.vstack([lead, edge, foot])
        base = np.vstack([deck, bilge, keel])
        line(base, 12)
        line(cap, 12)
        line(cap[8:81][::-1] + [side * 6, 3], 6, 1.1, 5, gap=0.32)
        line(base[13:83][::-1] + [side * 5, -3], 7, 0.98, 4, gap=0.35)
        line(np.vstack((base[46:90], base[88:30:-1] + [3, 5])), 6, 1.12, 6, gap=0.41)
        line(mix(deck, keel[::-1], 0.33), 8)
        line(mix(lead, edge[::-1], 0.78)[::-1], 7)
        line([foot[30], edge[17], foot[6]], 6, 0.71, 3)
        line([lead[2], edge[7], edge[3], lead[9]], 4, 0.98, 4)
        line([lead[1], edge[27], foot[22]], 4, 0.82, 3, gap=0.33)
        line([deck[1], bilge[21], keel[11], deck[5]], 5, 0.77, 3)

        u = np.linspace(0.1, 1, 62)
        z = np.sin(u * 17 * pi + rng.normal()) + rng.normal(0, 0.32, len(u))
        h = (0.27 + 0.18 * z) * (0.2 + 0.8 * u)
        le = np.array([lead[int(t * 31)] for t in u])
        ri = np.array([edge[31 - int(t * 31)] for t in u])
        line(le + (ri - le) * h[:, None], 6, 0.95, 4, gap=0.25)
        spit = np.arange(3, 31)
        le = deck[spit]
        ri = keel[31 - spit]
        v = np.linspace(0, 1, len(spit))
        wt = 0.82 + 0.145 * np.cos(22 * pi * v)
        stroke = le + (ri - le) * wt[:, None]
        line(stroke, 7, 0.76, 3.5)
        line(stroke[::-1] + [4, -5], 5, 1.06, 5, gap=0.4)
        line(
            np.vstack((foot[3:], foot[28:4:-1] + [1, -7], lead[:24])),
            5,
            1.28,
            6,
            gap=0.51,
        )

        def eyespot(pos, radius, turns, side=side):
            theta = np.linspace(0, turns * tau, 100)
            r = np.linspace(1, 0.17, len(theta))
            xy = np.column_stack(
                (side * np.cos(theta) * (1 - (1 - span) * q), np.sin(theta))
            )
            line(pos + xy * r[:, None] * radius, 8, 0.64, 1.5, loose=0.5)

        middle = mix(deck[19], keel[12], 0.55)
        eyespot(middle, 11 + 27 * b, 3.6)
        eyespot(mix(lead[18], edge[13], 0.51), 6 + 31 * a, 3.1)
        if a > 0.2:
            for j in [8, 16, 23]:
                center = mix(edge[j], lead[31 - j], 0.12)
                line(oval(center, 6 * span * a, a * 10), 8 * a, 0.52, 2)
            line(cubic([foot[10], lead[16], lead[20], edge[21]]), 5, 0.91, 2.8)
            line(cubic([keel[22], bilge[20], bilge[16], deck[10]]), 6, 0.83, 3)
        if 107 < n < 129 or 200 < n < 222:
            line(oval(middle, 43 * b * span, 45 * b, -0.8, 1.1), 14, 0.82, 3, FLAME)
            line(mix(lead, edge[::-1], 0.25)[12:30], 13, 0.92, 4, FLAME)

    mast = mix([(0, 76), (1, -493 + 100 * squash)], [(0, 121), (0, -76)], q)
    line(mast, 14)
    line(mast[::-1] + [6, 0], 7)
    if q > 0.05:
        line(oval(mast[1], 15 * q, 18 * q, 0, 6), 11, 0.53, 2)
        t = np.linspace(0, 1, 119)
        x = (9 + 10 * np.sin(t * pi)) * np.cos(t * 23 * pi)
        line(np.column_stack((x * q, mast[1, 1] + (171 * q) * t)), 12, 0.7, 2)
        for k in range(3):
            line(
                [[-10 * q, -14 + 24 * k], [2 * q, -9 + 24 * k], [12 * q, -12 + 24 * k]],
                4,
                0.42,
                1,
                FOAM,
            )
    for s in (-1, 1):
        tip = mast[1]
        pennant = tip + mix(
            [(0, 0), (-35, -11 + 8 * sin(7 * wind)), (-69, 7), (-127, 11 + 20 * rock)],
            [(0, 0), (16 * s, -48), (62 * s, -81), (72 * s, -64)],
            q,
        )
        pennant[0, 1] += (s + 1) * 24 * (1 - q)
        pennant[1:3, 1] += (s + 1) * 15 * (1 - q)
        line(cubic(pennant), 7, 0.68, 1.8)
        if q < 0.55 and s == 1:
            line(
                [tip + [0, 11], pennant[2] + [0, -6], tip + [0, 28], pennant[-1]],
                8,
                0.62,
                2,
            )
        if q > 0.6:
            line(oval(pennant[-1], 5, 10), 8, 0.52, 1.8)
    if q < 0.65:
        for j in range(2):
            end = mix([301, -14], [86, 2], q)
            line([end, mast[1] + [0, 112 + j * 21]], 4, 0.87, 2.8, gap=0.34)
    stern, bow = np.array([[-208, 77], [226, 55]]) @ rot + anchor
    wash(strokes, rng, n, stern, bow, fly)
    return strokes
