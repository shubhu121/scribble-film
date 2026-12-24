"""Gesture grammar: how each part is scribbled, and what each animal needs to be recognised."""

import numpy as np
from poses import *
from poses import _rot
from pen import *


def at(P, u, v):
    """point on a part: u root->tip, v edge A->B"""
    u = np.clip(np.asarray(u, float), -0.06, 1.06)
    i = np.clip(u, 0, 1) * (N - 1)
    k = np.arange(N)
    A = np.stack([np.interp(i, k, P[0][:, 0]), np.interp(i, k, P[0][:, 1])], -1)
    B = np.stack([np.interp(i, k, P[1][:, 0]), np.interp(i, k, P[1][:, 1])], -1)
    q = A * (1 - np.asarray(v))[..., None] + B * np.asarray(v)[..., None]
    e = np.asarray(u - np.clip(u, 0, 1))
    if np.any(e != 0):
        t = (P[0][-1] + P[1][-1] - P[0][-3] - P[1][-3]) / 2
        t0 = (P[0][0] + P[1][0] - P[0][2] - P[1][2]) / 2
        q = q + np.where(
            (e > 0)[..., None], e[..., None] * t * 8, -e[..., None] * t0 * 8
        )
    return q


class Pad:
    def __init__(s, rng, w=10.0, slop=1.15, again=0.46):
        s.r = rng
        s.w = w
        s.S = []
        s.slop = slop
        s.again = again

    def add(s, path, w=1.0, col="main", lp=0.0, slot="", jit=1.0, **k):
        p = np.asarray(path, float)
        r = s.r
        L = np.hypot(*np.diff(p, axis=0).T).sum()
        m = p.mean(0)
        a = r.normal(0, 0.018) * s.slop * jit
        sc = 1 + r.normal(0, 0.02) * s.slop * jit
        p = (
            _rot(p, m, a, sc)
            + r.normal(0, 1, 2) * min(7, 1.5 + L * 0.008) * s.slop * jit
        )
        st = ink(r, p, w=s.w * w, col=col, slot=slot, **k)
        s.S += lift(r, st, lp)
        if L > 150 and r.random() < s.again * (
            1 if col == "main" else 0.3
        ):  # searching second pass
            q = _rot(p, m, r.normal(0, 0.03), 1 + r.normal(0, 0.03)) + r.normal(
                0, 1, 2
            ) * min(9, 3 + L * 0.010)
            n = len(q)
            a0 = int(n * r.uniform(0, 0.3))
            b0 = int(n * r.uniform(0.65, 1.0))
            if b0 - a0 > 4:
                s.S += lift(
                    r,
                    ink(
                        r,
                        q[a0:b0],
                        w=s.w * w * r.uniform(0.5, 0.8),
                        col=col,
                        slot=slot,
                        **k,
                    ),
                    lp,
                )

    # ---- generic gestures on a part
    def edge(s, P, v, u0=0, u1=1, **k):
        r = s.r
        u = np.linspace(u0 + r.normal(0, 0.03), u1 + r.normal(0, 0.03), 30)
        s.add(at(P, u, np.full(30, v) + 0 * u), **k)

    def loop(s, P, u0=0, u1=1, vi=0.06, **k):
        """down one side, round the tip, back up the other"""
        u = np.r_[
            np.linspace(u0, u1, 22), np.linspace(u1, u0 + s.r.uniform(0, 0.12), 22)
        ]
        v = np.r_[np.full(22, vi), np.full(22, 1 - vi)]
        if s.r.random() < 0.5:
            v = 1 - v
        s.add(at(P, u, v), **k)

    def along(s, P, n=4, u0=0, u1=1, v0=0.05, v1=0.95, fan=0.0, **k):
        """one unbroken lengthwise back-and-forth"""
        r = s.r
        q = []
        vs = np.linspace(v0, v1, n)
        if r.random() < 0.5:
            vs = vs[::-1]
        for i, v in enumerate(vs):
            a = u0 + r.uniform(-0.02, 0.10)
            b = u1 - r.uniform(-0.03, 0.13) - fan * abs(v - 0.0)
            u = np.linspace(a, b, 14) if i % 2 == 0 else np.linspace(b, a, 14)
            q.append(at(P, u, np.linspace(v, v + r.normal(0, 0.05), 14)))
        s.add(np.concatenate(q), **k)

    def across(s, P, n=9, u0=0, u1=1, v0=0.0, v1=1.0, slant=0.08, **k):
        r = s.r
        u = (
            np.linspace(u0, u1, 2 * n)
            + np.tile([-slant / 2, slant / 2], n)
            + r.normal(0, 0.012, 2 * n)
        )
        v = np.tile([v0, v1], n) + r.normal(0, 0.07, 2 * n)
        s.add(resample(at(P, u, v), 2 * n * 7), **k)

    def coil(s, P, n=3, u0=0.1, u1=0.9, ru=0.045, rv=0.42, **k):
        """a run of narrow slanted loops, like handwriting"""
        r = s.r
        n = int(n * 1.7) + 1
        m = n * 18
        t = np.linspace(0, 2 * np.pi * n, m) * (
            1 if r.random() < 0.5 else -1
        ) + r.uniform(0, 6.28)
        sl = r.uniform(-0.10, 0.10)
        amp = 1 + 0.28 * lf(r, m, 18)
        u = np.linspace(u0, u1, m) + ru * np.cos(t) * amp + sl * np.sin(t)
        v = 0.5 + 0.05 * lf(r, m, 20) + rv * np.sin(t) * amp
        s.add(at(P, u, v), **k)

    def flick(s, a, b, bow=0, **k):
        a = np.asarray(a, float)
        b = np.asarray(b, float)
        d = b - a
        nrm = np.array([-d[1], d[0]])
        t = np.linspace(0, 1, 14)[:, None]
        s.add(a + d * t + nrm * bow * 4 * t * (1 - t), **k)


def leg(pad, P, style, w=1.0, col="main", hoof=True, slot=""):
    r = pad.r
    if style == 0:
        pad.loop(P, 0.02, 1.0, w=w, col=col, slot=slot, loose=0.8, wob=1.6)
    elif style == 1:
        pad.along(
            P, 3, 0.05, 1.0, 0.1, 0.9, w=w, col=col, slot=slot, loose=0.75, wob=1.6
        )
    elif style == 2:
        pad.edge(P, 0.12, 0.0, 1.0, w=w, col=col, slot=slot, lp=0.4, loose=0.7, wob=1.6)
        pad.edge(
            P,
            0.88,
            0.18,
            0.96,
            w=w * 0.85,
            col=col,
            slot=slot,
            loose=0.7,
            lp=0.4,
            wob=1.6,
        )
    elif style == 3:
        pad.along(
            P, 5, 0.0, 0.52, 0.05, 0.95, w=w * 0.85, col=col, slot=slot, loose=0.8
        )
        pad.edge(P, 0.5, 0.45, 1.0, w=w * 1.15, col=col, slot=slot, loose=0.7, wob=1.4)
    if hoof:
        e = at(P, np.array([1.0]), np.array([0.5]))[0]
        b = at(P, np.array([0.93]), np.array([0.5]))[0]
        d = e - b
        d /= np.hypot(*d) + 1e-6
        q = np.array([-d[1], d[0]])
        z = 15
        g = []
        for i in range(int(r.integers(4, 7))):
            g.append(
                e
                - d * z * 0.9
                + d * z * 1.9 * i / 5
                + q
                * z
                * (0.95 if i % 2 else -0.95)
                * (0.6 + 0.09 * i)
                * r.uniform(0.8, 1.1)
            )
        pad.add(
            resample(g, len(g) * 5),
            w=w * 0.95,
            col=col,
            slot=slot,
            loose=0.55,
            wob=0.6,
            jit=0.5,
            taper=(0.05, 0.1),
        )


def horse_marks(pad, c, acc=None, dens=1.0, only=None, skip=()):
    r = pad.r
    P, L = c["P"], c["L"]
    go = lambda s: s not in skip and (only is None or s in only)
    acc = acc or {}
    # far side first, lighter
    for k in ["HF", "FF"]:
        if go(k):
            leg(pad, P[k], int(r.choice([0, 1, 2])), w=0.78, slot=k, col="main")
    if go("tail"):
        T = P["tail"]
        n = int(r.integers(4, 7))
        pad.along(
            T, n, 0.0, 1.02, 0.0, 1.0, w=0.85, slot="tail", loose=1.1, taper=(0.05, 0.2)
        )
        for _ in range(int(r.integers(1, 4))):
            v = r.uniform(0, 1)
            pad.edge(
                T,
                v,
                r.uniform(0.3, 0.6),
                r.uniform(1.0, 1.06),
                w=0.7,
                slot="tail",
                taper=(0.1, 0.7),
                loose=1.2,
            )
    if go("trunk"):
        T = P["trunk"]
        q = r.random()
        if q < 0.62:
            pad.edge(T, 0.0, -0.02, 1.0, w=1.12, lp=0.55, slot="trunk", loose=0.9)
        else:
            pad.edge(T, 0.0, -0.02, 0.55, w=1.12, slot="trunk")
            pad.edge(T, 0.02, 0.48, 1.02, w=1.05, slot="trunk")
        if r.random() < 0.85 * dens:
            pad.edge(
                T,
                1.0,
                r.uniform(0.3, 0.45),
                r.uniform(0.85, 1.0),
                w=0.9,
                lp=0.35,
                slot="trunk",
            )
        if r.random() < 0.5 * dens:
            pad.along(
                P["HN"],
                int(r.integers(5, 8)),
                -0.04,
                0.42,
                -0.05,
                1.05,
                w=0.72,
                slot="HN",
                speed=1.3,
                loose=1.15,
            )  # haunch, scribbled down the muscle
        if r.random() < 0.45 * dens:
            pad.along(
                P["FN"],
                int(r.integers(4, 7)),
                -0.06,
                0.36,
                -0.2,
                1.1,
                w=0.72,
                slot="FN",
                speed=1.3,
                loose=1.15,
            )  # shoulder
        q = r.random()
        if q < 0.34 * dens:
            pad.across(
                T,
                int(r.integers(6, 12)),
                r.uniform(0.18, 0.4),
                r.uniform(0.62, 0.85),
                0.08,
                0.9,
                w=0.7,
                slot="trunk",
                speed=1.45,
                loose=1.15,
                slant=0.12,
            )
        elif q < 0.62 * dens:
            pad.along(
                T,
                int(r.integers(4, 7)),
                r.uniform(0.05, 0.2),
                r.uniform(0.75, 0.95),
                0.15,
                0.92,
                w=0.68,
                slot="trunk",
                speed=1.4,
                loose=1.2,
            )
        if r.random() < 0.35:  # one long gesture, dock to poll
            pad.add(
                smooth(
                    [
                        at(T, np.array([0.0]), np.array([0.1]))[0],
                        at(T, np.array([0.45]), np.array([0.16]))[0],
                        at(T, np.array([0.9]), np.array([0.12]))[0],
                        L["poll"] * 0.6 + L["jaw"] * 0.4,
                    ],
                    30,
                ),
                w=0.7,
                slot="trunk",
                loose=1.0,
                taper=(0.2, 0.5),
            )
    for k in ["HN", "FN"]:
        if go(k):
            leg(
                pad,
                P[k],
                int(r.choice([0, 1, 2, 3], p=[0.3, 0.2, 0.2, 0.3])),
                w=1.0,
                slot=k,
            )
    if go("neck"):
        Q = P["neck"]
        po, fo, mu, ch, ja, th = [
            L[k] for k in ["poll", "fore", "muz", "chin", "jaw", "thr"]
        ]
        # head in one go: poll, brow, nose, round the muzzle, chin, cheek
        tip = mu + np.array([7, 10])
        h = [
            po,
            (po + fo) / 2 + np.array([4, -3]),
            fo,
            (fo + mu) / 2 + np.array([4, -3]),
            mu,
            tip,
            ch + np.array([8, 2]),
            ch,
            (ch + ja) / 2 + np.array([0, 2]),
            ja,
            ja * 0.72 + th * 0.28 + np.array([-4, -26]),
            po * 0.6 + ja * 0.4,
        ]
        pad.add(
            smooth(h, 40, 1),
            w=1.02,
            slot="neck",
            loose=0.62,
            wob=1.5,
            jit=0.6,
            lp=0.25,
            taper=(0.08, 0.18),
        )
        e = L["ear"]
        d = e - po
        q = np.array([-d[1], d[0]]) / np.hypot(*d)
        pad.add(
            [po - q * 3, e + d * 0.18, po + q * 20 + d * 0.10],
            w=0.95,
            slot="neck",
            loose=0.5,
            wob=0.8,
            jit=0.5,
        )
        if r.random() < 0.55:
            pad.add(
                [
                    po + q * 4 + np.array([12, 3]),
                    e + d * 0.1 + np.array([16, 3]),
                    po + q * 20 + np.array([14, 6]),
                ],
                w=0.7,
                slot="neck",
                loose=0.5,
                wob=0.8,
                jit=0.5,
            )
        ey = L["eye"]
        if r.random() < 0.75:
            pad.add(
                ey + np.array([[-7, 1], [0, -6], [7, 0], [0, 4], [-5, 1]]),
                w=0.6,
                slot="neck",
                loose=0.4,
                wob=0.4,
                speed=0.6,
                extra=2,
            )
        pad.edge(Q, 1.0, 0.0, 0.52, w=0.95, lp=0.3, slot="neck")
        if r.random() < 0.75:
            pad.edge(Q, 0.0, 0.0, 0.5, w=0.9, lp=0.4, slot="neck")
        if r.random() < 0.45 * dens:
            pad.across(
                Q,
                int(r.integers(4, 8)),
                0.05,
                0.45,
                0.1,
                0.9,
                w=0.65,
                slot="neck",
                speed=1.4,
                loose=1.1,
            )
    if go("mane"):
        M = P["mane"]
        n = int(r.integers(6, 10))
        us = np.linspace(0.02, 0.96, n) + r.normal(0, 0.02, n)
        lift_ = c.get("mane_len", 1.0)
        if r.random() < 0.62:  # one connected run of loops down the crest
            q = []
            for u in us:
                a = at(M, np.array([u]), np.array([0.0]))[0]
                b = at(
                    M,
                    np.array([min(1, u + 0.05)]),
                    np.array([r.uniform(0.6, 1.25) * lift_]),
                )[0]
                q += [
                    a,
                    (a + b) / 2 + np.array([4, -10]),
                    b,
                    (a + b) / 2 + np.array([-2, 10]),
                ]
            pad.add(
                smooth(q, len(q) * 7, 1),
                w=0.85,
                slot="mane",
                loose=1.0,
                speed=1.25,
                taper=(0.05, 0.2),
            )
        else:
            for u in us:
                a = at(M, np.array([u]), np.array([0.0]))[0]
                b = at(
                    M,
                    np.array([min(1, u + 0.06)]),
                    np.array([r.uniform(0.7, 1.5) * lift_]),
                )[0]
                pad.flick(
                    a,
                    b,
                    r.uniform(-0.2, 0.1),
                    w=0.9,
                    slot="mane",
                    taper=(0.05, 0.65),
                    loose=0.9,
                )
    accents(pad, c, acc)


def crane_marks(pad, c, acc=None, dens=1.0, only=None, skip=()):
    r = pad.r
    P, L = c["P"], c["L"]
    go = lambda s: s not in skip and (only is None or s in only)
    acc = acc or {}

    def wing(k, w):
        W = P[k]
        ch = np.hypot(*(W[0][N // 2] - W[1][N // 2]))
        span = np.hypot(*(W[0][-1] - W[0][0]))
        pad.edge(W, 0.02, -0.02, 1.0, w=w * 1.1, slot=k, loose=0.8, lp=0.25)
        q = r.random()
        if span < 150:
            pad.along(W, 4, 0.02, 1.0, 0.1, 1.0, w=w * 0.85, slot=k)
            return
        # secondaries: comb between arm and trailing edge, unbroken
        n = int(r.integers(8, 14))
        us = np.linspace(0.05, 0.64, n)
        g = []
        for i, u in enumerate(us):
            a = at(W, np.array([u]), np.array([r.uniform(0.03, 0.14)]))[0]
            b = at(
                W,
                np.array([u + 0.07 + r.normal(0, 0.02)]),
                np.array([r.uniform(0.84, 1.08)]),
            )[0]
            g += [a, b] if i % 2 == 0 else [b, a]
        if True:
            pad.add(
                resample(g, len(g) * 9),
                w=w * 0.82,
                slot=k,
                loose=1.0,
                speed=1.35,
                taper=(0.05, 0.15),
            )
        else:
            pad.along(
                W,
                int(r.integers(4, 6)),
                0.02,
                0.7,
                0.15,
                1.0,
                w=w * 0.8,
                slot=k,
                loose=1.0,
            )
        # primaries: long fingers thrown past the edge
        wr = at(W, np.array([0.55]), np.array([0.10]))[0]
        m = int(r.integers(4, 7))
        g = []
        for i, v in enumerate(np.linspace(0, 1, m)):
            tip = at(W, np.array([1 - 0.30 * v]), np.array([v * 0.98]))[0]
            tip = wr + (tip - wr) * r.uniform(1.02, 1.16)
            base = wr + (tip - wr) * r.uniform(0.05, 0.28)
            if r.random() < 0.68:
                g += [
                    base,
                    tip,
                    tip
                    + (base - tip) * 0.12
                    + np.array([-(tip - base)[1], (tip - base)[0]]) * 0.05,
                ]
            else:
                pad.flick(
                    base,
                    tip,
                    r.uniform(-0.06, 0.06),
                    w=w,
                    slot=k,
                    taper=(0.06, 0.45),
                    loose=0.8,
                )
        if len(g) > 5:
            pad.add(
                resample(g, len(g) * 8),
                w=w * 0.95,
                slot=k,
                loose=0.85,
                speed=1.2,
                taper=(0.05, 0.2),
            )

    if go("FF"):
        wing("FF", 0.78)
    for k, w in [("HF", 0.75), ("HN", 0.95)]:
        if go(k):
            pad.edge(P[k], 0.5, 0.0, 1.0, w=w, slot=k, lp=0.45, loose=0.9, wob=2.6)
            e = at(P[k], np.array([1.0]), np.array([0.5]))[0]
            pad.add(
                [
                    e + np.array([26, 0]),
                    e + np.array([-6, -10]),
                    e + np.array([8, 2]),
                    e + np.array([-12, 8]),
                ],
                w=w * 0.8,
                slot=k,
                loose=0.5,
                wob=1,
                jit=0.6,
            )
    if go("tail"):
        pad.along(P["tail"], int(r.integers(3, 6)), 0, 1.05, 0, 1, w=0.85, slot="tail")
    if go("trunk"):
        T = P["trunk"]
        q = r.random()
        pad.loop(T, 0.0, 1.0, 0.02, w=1.05, slot="trunk", lp=0.4, loose=0.9)
        if q < 0.5:
            pad.along(
                T,
                int(r.integers(4, 7)),
                0.05,
                0.95,
                0.1,
                0.95,
                w=0.72,
                slot="trunk",
                speed=1.3,
                loose=1.1,
            )
        elif q < 0.8:
            pad.across(
                T,
                int(r.integers(7, 11)),
                0.1,
                0.9,
                0.05,
                0.95,
                w=0.7,
                slot="trunk",
                speed=1.4,
            )
    if go("neck"):
        Q = P["neck"]
        h, bk = L["head"], L["beak"]
        cen = (Q[0] + Q[1]) / 2
        pad.add(cen[:22], w=1.12, slot="neck", lp=0.35, loose=0.9, wob=2.4)
        if r.random() < 0.6:
            pad.edge(Q, 1.0, 0.0, 0.5, w=0.8, slot="neck")
        pad.add(
            np.concatenate(
                [
                    h
                    + np.array(
                        [
                            [-20, 2],
                            [-8, -15],
                            [10, -12],
                            [17, 0],
                            [6, 12],
                            [-10, 11],
                            [-18, 2],
                            [0, -13],
                        ]
                    ),
                    [h + np.array([16, -5]), bk],
                ]
            ),
            w=1.0,
            slot="neck",
            loose=0.55,
            wob=1,
            jit=0.5,
            taper=(0.05, 0.3),
        )
        pad.flick(
            h + np.array([14, 6]),
            bk + np.array([-6, 3]),
            0.02,
            w=0.8,
            slot="neck",
            loose=0.6,
            jit=0.5,
        )
        if r.random() < 0.6:
            pad.add(
                L["eye"] + np.array([[-3, 0], [2, -3], [4, 1], [-1, 3]]),
                w=0.7,
                slot="neck",
                loose=0.4,
                wob=0.2,
                extra=1,
                speed=0.5,
            )
    if go("FN"):
        wing("FN", 1.0)
    accents(pad, c, acc)


def whale_marks(pad, c, acc=None, dens=1.0, only=None, skip=()):
    r = pad.r
    P, L = c["P"], c["L"]
    go = lambda s: s not in skip and (only is None or s in only)
    acc = acc or {}

    def fin(k, w):
        F = P[k]
        q = r.random()
        if q < 0.55:
            pad.loop(F, 0.0, 1.0, 0.02, w=w, slot=k, loose=0.75)
            pad.along(F, 3, 0.1, 0.9, 0.25, 0.8, w=w * 0.7, slot=k)
        else:
            pad.along(
                F,
                int(r.integers(5, 7)),
                0.0,
                1.0,
                0.0,
                1.0,
                w=w * 0.9,
                slot=k,
                loose=0.85,
            )
        if r.random() < 0.6:  # knobbly leading edge
            u = np.linspace(0.15, 0.95, 34)
            pad.add(
                at(F, u, -0.10 + 0.10 * np.abs(np.sin(u * 17))),
                w=w * 0.7,
                slot=k,
                loose=0.6,
                wob=1,
            )

    if go("FF"):
        fin("FF", 0.75)
    for k, w in [("HF", 0.85), ("HN", 1.0)]:
        if go(k):
            pad.loop(P[k], 0.0, 1.0, 0.0, w=w, slot=k, loose=0.8)
            pad.along(
                P[k],
                int(r.integers(3, 5)),
                0.05,
                0.95,
                0.15,
                0.85,
                w=w * 0.72,
                slot=k,
                speed=1.3,
            )
    if go("trunk") and go("neck"):
        B = np.stack(
            [
                np.concatenate([P["trunk"][0], P["neck"][0][2:]]),
                np.concatenate([P["trunk"][1], P["neck"][1][2:]]),
            ]
        )
        B = np.stack([resample(B[0]), resample(B[1])])
        pad.edge(B, 0.0, -0.02, 0.97, w=1.2, lp=0.35, slot="trunk", wob=2.8)
        pad.edge(B, 1.0, 0.0, 0.62, w=1.05, lp=0.4, slot="trunk", wob=2.8)
        q = r.random()
        if q < 0.45:
            pad.along(
                B,
                int(r.integers(5, 8)),
                0.04,
                r.uniform(0.62, 0.72),
                0.08,
                0.8,
                w=0.74,
                slot="trunk",
                speed=1.5,
                loose=1.2,
                wob=3,
            )  # long sweeps down the flank
        elif q < 0.75:
            pad.across(
                B,
                int(r.integers(14, 22)),
                0.1,
                r.uniform(0.6, 0.7),
                0.06,
                0.82,
                w=0.7,
                slot="trunk",
                speed=1.5,
                loose=1.15,
                slant=0.09,
            )
        else:
            pad.coil(
                B,
                int(r.integers(6, 9)),
                0.12,
                0.66,
                0.03,
                0.36,
                w=0.72,
                slot="trunk",
                speed=1.5,
                loose=1.15,
            )
    elif go("trunk"):
        T = P["trunk"]
        pad.edge(T, 0.0, -0.02, 1.03, w=1.15, lp=0.4, slot="trunk")
        pad.edge(T, 1.0, 0.0, 1.02, w=1.0, lp=0.5, slot="trunk")
        pad.along(T, 5, 0.1, 0.9, 0.1, 0.8, w=0.7, slot="trunk", speed=1.4, loose=1.2)
    if go("mane"):
        d = L["dors"]
        pad.add(
            np.array(
                [
                    d[0] * 1.05 - d[2] * 0.05,
                    d[0] * 0.35 + d[1] * 0.65,
                    d[1],
                    d[1] * 0.5 + d[2] * 0.5 + np.array([5, 3]),
                    d[2],
                ]
            ),
            w=1.1,
            slot="mane",
            loose=0.5,
            wob=1,
        )
    if go("neck"):
        Q = P["neck"]
        s = L["snout"]
        pad.add(
            smooth(
                [
                    at(Q, np.array([0.82]), np.array([0.0]))[0],
                    s + np.array([4, -8]),
                    s + np.array([5, 10]),
                    L["chin"],
                    at(Q, np.array([0.66]), np.array([1.0]))[0],
                    at(Q, np.array([0.3]), np.array([1.04]))[0],
                    at(Q, np.array([0.0]), np.array([1.0]))[0],
                ],
                40,
                1,
            ),
            w=1.1,
            slot="neck",
            loose=0.75,
            wob=2,
        )
        pad.add(smooth(L["mouth"], 24), w=1.05, slot="neck", loose=0.6, wob=1.4)
        for t in L["tub"]:
            if r.random() < 0.65:
                pad.add(
                    t + np.array([[-6, 4], [-3, -7], [5, -6], [6, 3], [-3, 5]]),
                    w=0.62,
                    slot="neck",
                    loose=0.4,
                    wob=0.3,
                    extra=1,
                    speed=0.6,
                )
        if r.random() < 0.92:
            pad.add(
                L["eye"]
                + np.array([[-9, 3], [-2, -6], [8, -1], [4, 5], [-6, 4], [1, -3]]),
                w=0.72,
                slot="neck",
                loose=0.45,
                wob=0.5,
                speed=0.7,
                extra=2,
            )
        g = L["grooves"]
        n = int(r.integers(5, 8))
        q = []
        for i, j in enumerate(np.linspace(0, len(g) - 1, n)):
            z = g[int(round(j))] + r.normal(0, 2, 2)
            z = z[int(r.integers(0, 3)) : len(z) - int(r.integers(0, 5))]
            q.append(z if i % 2 == 0 else z[::-1])
        pad.add(np.concatenate(q), w=0.8, slot="neck", loose=1.0, speed=1.35, lp=0.25)
    if go("FN"):
        fin("FN", 1.0)
    accents(pad, c, acc)


def accents(pad, c, acc):
    """acc: list of (part, gesture, colour, weight, dict)"""
    for part, g, col, w, kw in acc or []:
        if part not in c["P"]:
            continue
        getattr(pad, g)(c["P"][part], col=col, w=w, slot=part, **kw)


MARKS = dict(horse=horse_marks, crane=crane_marks, whale=whale_marks)
