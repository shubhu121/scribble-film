import cv2, numpy as np
from pathlib import Path

ASSETS = Path("night-run")
from scipy.interpolate import PchipInterpolator
import comp
from draw import *
from draw import _rot
from compositor import ink_over

FPS = 60
DUR = 16.0
NF = 960
W, H = 1920, 1440
GAL = 2 / 3.0
FLAP = 1.0
SWIM = 1.9


# ------------------------------------------------------------------ keys
def key(tab):
    t = np.array([k[0] for k in tab], float)
    v = np.array([k[1:] for k in tab], float)
    return PchipInterpolator(t, v)


GY = key(
    [
        (-2, 260),
        (0, 260),
        (2.55, 260),
        (3.5, 470),
        (4.6, 612),
        (6.2, 600),
        (6.95, 480),
        (7.6, 170),
        (8.2, -95),
        (8.9, -168),
        (11.4, -168),
        (12.05, -125),
        (12.7, 70),
        (13.3, 205),
        (13.95, 260),
        (16, 260),
        (18, 260),
    ]
)
#            T     x    y    rot   scale
HO = key(
    [
        (-2.2, 930, 772, 0, 1.04),
        (0, 930, 772, 0, 1.04),
        (2.45, 930, 772, 0, 1.04),
        (2.72, 935, 752, -9, 1.04),
        (3.05, 945, 672, -17, 1.05),
        (3.5, 955, 610, -11, 1.08),
        (4.1, 960, 585, -3, 1.1),
        (4.3, 960, 585, -3, 1.1),
    ]
)
HB = key(
    [
        (12.2, 935, 900, -42, 1.15),
        (12.6, 935, 690, -38, 1.12),
        (13.0, 942, 585, -19, 1.08),
        (13.35, 940, 610, 3, 1.05),
        (13.7, 934, 725, 9, 1.04),
        (13.92, 930, 782, 3, 1.04),
        (14.2, 930, 772, 0, 1.04),
        (16.1, 930, 772, 0, 1.04),
    ]
)
CR = key(
    [
        (2.7, 945, 700, -16, 1.05),
        (3.05, 950, 650, -16, 1.12),
        (3.5, 960, 590, -10, 1.24),
        (4.1, 965, 560, -3, 1.3),
        (5.0, 960, 585, 0, 1.3),
        (6.0, 965, 560, 0, 1.3),
        (6.75, 965, 560, 3, 1.3),
        (7.1, 972, 590, 20, 1.3),
        (7.45, 985, 690, 44, 1.27),
        (7.8, 985, 820, 48, 1.25),
        (8.3, 975, 920, 30, 1.25),
        (8.8, 975, 930, 8, 1.25),
    ]
)
WH = key(
    [
        (7.0, 985, 640, 22, 1.0),
        (7.45, 995, 740, 42, 1.05),
        (7.8, 1000, 850, 46, 1.18),
        (8.25, 1010, 935, 27, 1.32),
        (8.75, 1025, 935, 3, 1.36),
        (9.6, 1035, 905, -4, 1.36),
        (10.6, 1030, 925, 2, 1.36),
        (11.35, 1025, 945, 5, 1.36),
        (11.8, 1010, 985, -12, 1.36),
        (12.2, 985, 870, -40, 1.34),
        (12.6, 960, 690, -40, 1.25),
        (13.0, 950, 590, -20, 1.12),
        (13.4, 945, 600, 0, 1.04),
    ]
)
M1 = (2.86, 4.05)
M2 = (6.98, 8.32)
M3 = (12.36, 13.78)  # transformations


def place(c, k):
    x, y, a, s = k
    a = np.radians(a)
    f = lambda v: _rot(v * s, np.zeros(2), a) + np.array([x, y])

    def G(v):
        if isinstance(v, dict):
            return {q: G(z) for q, z in v.items()}
        if isinstance(v, list):
            return [G(z) for z in v]
        return f(np.asarray(v, float))

    return dict(
        kind=c["kind"],
        P=G(c["P"]),
        L=G(c["L"]),
        **{q: v for q, v in c.items() if q not in ("kind", "P", "L")},
    )


def mixpose(a, b, q):
    return (
        {k: a[0][k] * (1 - q) + b[0][k] * q for k in a[0]},
        {k: a[1][k] * (1 - q) + b[1][k] * q for k in a[1]},
        a[2] * (1 - q) + b[2] * q,
    )


ss = lambda x, a=0, b=1: (lambda u: u * u * (3 - 2 * u))(
    np.clip((x - a) / (b - a), 0, 1)
)


def horse_at(T):
    ph = T / GAL
    g = horse_pose(ph)
    if T < 8 and T > 2.6:  # take-off: hinds thrown back, fores lifted and reaching
        a = horse_pose(0.13, neck=0.05)
        b = horse_pose(0.60, neck=0.05)
        L = a[0]
        legs = dict(
            HN=a[1]["HN"],
            HF=a[1]["HF"],
            FN=b[1]["FN"] + np.array([10, -20]),
            FF=b[1]["FF"] + np.array([20, -26]),
        )
        for k, d in [("HN", (-110, -70)), ("HF", (-90, -95))]:
            legs[k] = legs[k] + np.linspace(0, 1, 4)[:, None] * np.array(d)
        T3 = a[2] + np.linspace(0, 1, 4)[:, None] * np.array([-30, -60])
        g = mixpose(g, (L, legs, T3), ss(T, 2.66, 3.02))
        c = place(horse_from(*g), HO(T))
        c["mane_len"] = 1 + 1.1 * ss(T, 2.7, 3.2)
        return c
    if 11 < T < 14.3:  # coming down: gathered, then fores reach for the ground
        a = horse_pose(0.52, neck=0.04)
        b = horse_pose(0.80, neck=0.08)
        fall = (
            a[0],
            dict(HN=a[1]["HN"], HF=a[1]["HF"], FN=b[1]["FN"], FF=b[1]["FF"]),
            a[2] + np.linspace(0, 1, 4)[:, None] * np.array([10, -120]),
        )
        g = mixpose(fall, g, ss(T, 13.45, 13.95))
        c = place(horse_from(*g), HB(T))
        c["mane_len"] = 1.5 - 0.5 * ss(T, 13.4, 14.1)
        return c
    return place(horse_from(*g), HO(T) if T < 8 else HB(T))


def crane_ph(T):
    return (T - 3.62) / FLAP


def crane_at(T):
    f = ss(T, 6.95, 7.4)
    if f <= 0:
        return place(crane_parts(crane_ph(T)), CR(T))
    a = crane_parts(crane_ph(min(T, 7.05))) if f < 0.5 else None
    d = crane_dive(1.0)
    if f < 1:
        a = crane_parts(
            crane_ph(T) * 0 + 0.02 if False else crane_ph(6.95) + (T - 6.95) * 0.6
        )
        for k in a["P"]:
            a["P"][k] = a["P"][k] * (1 - f) + d["P"][k] * f
        for k in a["L"]:
            a["L"][k] = a["L"][k] * (1 - f) + d["L"][k] * f
        d = a
    return place(d, CR(T))


def whale_at(T):
    arch = 0.55 * ss(T, 8.9, 8.2) * 0 + (
        -0.35 * ss(T, 11.4, 11.85) + 0.75 * ss(T, 12.0, 12.35)
    )
    arch += 0.5 * (1 - ss(T, 8.0, 8.8))
    return place(whale_parts((T - 8.0) / SWIM, arch=arch, amp=1.15), WH(T))


AT = dict(horse=horse_at, crane=crane_at, whale=whale_at)


# ------------------------------------------------------------------ transformation
def morph_limb(p0, p1, q):
    """rotate and lengthen about the root instead of melting through the middle"""
    r0 = (p0[0][0] + p0[1][0]) / 2
    r1 = (p1[0][0] + p1[1][0]) / 2
    r = r0 * (1 - q) + r1 * q
    z = lambda p, o: (p[..., 0] - o[0]) + 1j * (p[..., 1] - o[1])
    a = z(p0, r0)
    b = z(p1, r1)
    da = np.angle((b[:, -8:].mean()) / (a[:, -8:].mean()))
    rot = np.exp(1j * da)
    m = (a * rot) * (1 - q) + b * q
    m = m * np.exp(-1j * da * (1 - q))
    return np.stack([m.real + r[0], m.imag + r[1]], -1)


def scrib(pad, P, k, q, main="main"):
    """a part caught between two bodies: loose, broken, overdrawn"""
    r = pad.r
    w = 1.0 if k[-1:] != "F" else 0.8
    u = r.random()
    if u < 0.6:
        pad.loop(P, 0.0, 1.02, 0.02, w=w, slot=k, loose=1.0, wob=3.4, lp=0.6)
    else:
        pad.edge(P, 0.03, -0.02, 1.05, w=w * 1.1, slot=k, loose=1.0, wob=3.4, lp=0.6)
        pad.edge(
            P,
            0.97,
            r.uniform(0, 0.3),
            1.0,
            w=w * 0.9,
            slot=k,
            loose=1.0,
            wob=3.4,
            lp=0.6,
        )
    L = np.hypot(*(P[0][-1] - P[0][0]))
    pad.along(
        P,
        int(r.integers(3, 6)),
        r.uniform(0, 0.2),
        r.uniform(0.8, 1.05),
        0.1,
        0.9,
        w=w * 0.8,
        slot=k,
        loose=1.2,
        speed=1.4,
        wob=3,
    )
    if L > 260 and r.random() < 0.5:
        pad.across(
            P,
            int(L / 42),
            r.uniform(0.05, 0.3),
            r.uniform(0.6, 0.95),
            0.0,
            1.0,
            w=w * 0.7,
            slot=k,
            speed=1.5,
            loose=1.1,
            slant=0.12,
        )


#  source part -> target part, start, end (fractions of the transformation)
MAP = {
    1: [
        ("tail", "tail", 0.34, 0.72),
        ("HF", "HF", 0.28, 0.70),
        ("HN", "HN", 0.34, 0.78),
        ("trunk", "trunk", 0.42, 0.86),
        ("neck", "neck", 0.40, 0.86),
        ("mane", "FF", 0.10, 0.60),
        ("mane", "FN", 0.04, 0.56),
    ],
    2: [
        ("tail", "tail", 0.40, 0.75),
        ("HF", "HF", 0.46, 0.88),
        ("HN", "HN", 0.52, 0.96),
        ("trunk", "trunk", 0.36, 0.80),
        ("neck", "neck", 0.30, 0.78),
        ("FF", "FF", 0.40, 0.80),
        ("FN", "FN", 0.44, 0.86),
        ("mane", "mane", 0.4, 0.8),
    ],
    3: [
        ("tail", "tail", 0.30, 0.74),
        ("HF", "HF", 0.18, 0.62),
        ("HN", "HN", 0.24, 0.70),
        ("trunk", "trunk", 0.34, 0.78),
        ("neck", "neck", 0.40, 0.86),
        ("FF", "FF", 0.26, 0.70),
        ("FN", "FN", 0.32, 0.78),
        ("mane", "mane", 0.36, 0.70),
    ],
}


def rev(p):
    return np.stack([p[1][::-1], p[0][::-1]])


def morph(pad, which, k0, k1, T, p, hist):
    a, b = AT[k0](T), AT[k1](T)
    order = []
    for s, d, t0, t1 in MAP[which]:
        q = np.clip((p - t0) / (t1 - t0), 0, 1)
        A = a["P"][s]
        B = b["P"][d]
        if which == 1 and s == "mane":
            A = rev(A)
        order.append((s, d, q, A, B))
    if (
        which == 1
    ):  # forelegs are not reshaped, they come apart; what is left of them thins out
        order = [
            ("FF", None, p / 0.34, a["P"]["FF"], None),
            ("FN", None, p / 0.44, a["P"]["FN"], None),
        ] + order
    for s, d, q, A, B in order:
        if d is None:
            if q < 0.35:
                MARKS[k0](pad, a, only={s})
            elif q < 1:
                n = len(pad.S)
                scrib(pad, A, s, q)
                new = pad.S[n:]
                del pad.S[n:]
                for st in new:  # keep shrinking pieces of the limb, drifting apart
                    m = len(st.p)
                    for j in range(3):
                        if pad.r.random() < q * 0.8:
                            continue
                        c0 = int(m * (j / 3))
                        c1 = int(m * ((j + 1) / 3 - 0.10 * q))
                        if c1 - c0 > 6:
                            pad.S.append(
                                Stroke(
                                    st.p[c0:c1]
                                    + pad.r.normal(0, 1, 2) * 46 * q
                                    + np.array([-60 * q, -30 * q]),
                                    st.w[c0:c1],
                                    st.col,
                                    1,
                                    s,
                                )
                            )
            continue
        if q < 0.22:
            if not (which == 1 and s == "mane" and d == "FF"):
                MARKS[k0](pad, a, only={s})
        elif q > 0.80:
            MARKS[k1](pad, b, only={d})
        else:
            x = ss((q - 0.16) / (0.86 - 0.16))
            M = (
                morph_limb(A, B, x)
                if s not in ("trunk", "neck")
                else A * (1 - x) + B * x
            )
            scrib(pad, M, d, x)
            if s == "neck":  # keep a head and an eye on it all the way through
                L0, L1 = a["L"], b["L"]
                e = L0["eye"] * (1 - x) + L1["eye"] * x
                pad.add(
                    e + np.array([[-8, 2], [0, -7], [8, 0], [0, 6], [-7, 2]]),
                    w=0.7,
                    loose=0.5,
                    wob=0.6,
                    extra=2,
                )
                if k0 == "horse" and x < 0.6:
                    d_ = L0["ear"] - L0["poll"]
                    o = M[0][int(N * 0.55)]
                    pad.flick(o, o + d_ * (1 - x), 0.1, w=0.9)
                if k1 == "horse" and x > 0.3:
                    d_ = L1["ear"] - L1["poll"]
                    o = M[0][int(N * 0.55)]
                    pad.flick(o, o + d_ * x, 0.1, w=0.9)
    flyers(pad, which, a, b, p, T)


FLY = {
    1: [
        ("FN", "FN", 0.02, 0.50, 15),
        ("FF", "FF", 0.0, 0.46, 11),
        ("mane", "FN", 0.10, 0.5, 6),
        ("tail", "tail", 0.3, 0.7, 5),
        ("neck", "FF", 0.3, 0.65, 4),
    ],
    2: [
        ("FN", "trunk", 0.22, 0.70, 12),
        ("FF", "FF", 0.25, 0.72, 7),
        ("HN", "HN", 0.42, 0.86, 7),
        ("tail", "HF", 0.4, 0.85, 5),
        ("FN", "neck", 0.3, 0.75, 6),
    ],
    3: [
        ("FN", "neck", 0.24, 0.70, 7),
        ("HN", "tail", 0.18, 0.62, 8),
        ("trunk", "mane", 0.28, 0.80, 11),
        ("trunk", "HN", 0.2, 0.62, 6),
        ("FF", "FN", 0.3, 0.75, 5),
    ],
}
ACC = {
    1: ["main", "main", "main", "yellow", "cobalt"],
    2: ["main", "main", "cobalt", "mint", "bone"],
    3: ["main", "main", "mint", "bone", "yellow"],
}


def flyers(pad, which, a, b, p, T):
    for g, (s, d, t0, t1, n) in enumerate(FLY[which]):
        for i in range(n):
            R = np.random.default_rng([which, g, i, 77])
            st = t0 + (t1 - t0 - 0.24) * R.random()
            du = R.uniform(0.20, 0.34)
            q = (p - st) / du
            if q <= 0 or q >= 1:
                continue
            u0, v0, u1, v1 = R.random(4)
            A = at(a["P"][s], np.array([u0]), np.array([v0]))[0]
            B = at(b["P"][d], np.array([u1]), np.array([v1]))[0]
            D = B - A
            nr = np.array([-D[1], D[0]]) / (np.hypot(*D) + 1)
            bow = R.uniform(-0.5, 0.5) * np.hypot(*D) + R.uniform(-130, 130)
            drift = np.array([-90.0, 0]) * 4 * q * (1 - q)
            pos = lambda z: A + D * ss(z) + nr * bow * 4 * z * (1 - z)
            z = np.linspace(max(0, q - R.uniform(0.10, 0.24)), q, 9)
            path = np.array([pos(x) for x in z]) + drift
            c = path.mean(0)
            ln = np.hypot(*(path[-1] - path[0])) + 1
            want = R.uniform(55, 150)
            path = c + (path - c) * min(3.0, want / ln)
            if R.random() < 0.4:
                path = path + np.stack(
                    [
                        np.zeros(9),
                        np.sin(np.linspace(0, np.pi * R.integers(2, 5), 9))
                        * R.uniform(8, 22),
                    ],
                    -1,
                )
            pad.add(
                path,
                w=R.uniform(0.7, 1.15),
                col=ACC[which][int(R.integers(0, 5))],
                loose=0.8,
                taper=(0.15, 0.5),
                slot="fly",
            )


# ------------------------------------------------------------------ effects drawn with the same pen
WS = 12057 / DUR  # ground speed px/s


def surf_y(T, x=960):
    i = int((T / DUR * 12057 + x) % 12057)
    return float(GY(T)[0] + _gh[i])


_gh = cv2.GaussianBlur(
    np.load(ASSETS / "ground_h.npy").astype(np.float32)[None], (0, 0), 25
)[0]
HITS = [(7.40, 0.95), (7.70, 1.4), (12.08, 1.6), (12.50, 1.2)]
HX0 = [1135, 1010, 1480, 1010]


def splash(pad, T):
    for h, (t0, z) in enumerate(HITS):
        dt = T - t0
        if not 0 <= dt < 0.86:
            continue
        R = np.random.default_rng([h, 5])
        r = pad.r
        X0 = HX0[h]
        y0 = surf_y(T, X0) + 12
        lean = 0.10 if h < 2 else 0.30
        D = -WS * 0.62
        base = X0 + D * dt
        for i in range(
            int(42 * z)
        ):  # water thrown up: each stroke is the path one drop has just travelled
            s_ = R.normal(0, 0.60)
            a = s_ * 0.95 - np.pi / 2 + lean
            v = R.uniform(420, 1280) * z * (1 - 0.34 * abs(s_))
            X = s_ * 70 * z
            g = 1250
            t_end = R.uniform(0.40, 0.86)
            if dt > t_end:
                continue
            pos = lambda t: np.array(
                [X0 + X + D * t + np.cos(a) * v * t, y0 + np.sin(a) * v * t + g * t * t]
            )
            tail = R.uniform(0.10, 0.24) if dt < 0.26 else R.uniform(0.05, 0.12)
            q = np.array(
                [pos(t) for t in np.linspace(max(0, dt - tail), dt + 0.015, 12)]
            )
            if q[-1][1] > y0 + 16 or r.random() < 0.10:
                continue
            pad.add(
                q,
                w=R.uniform(0.5, 1.15) * (1 - dt * 0.5),
                col=["bone", "bone", "mint", "bone", "cobalt", "mint", "bone"][
                    int(R.integers(0, 7))
                ],
                loose=0.6,
                wob=1.6,
                taper=(0.30, 0.22),
                slot="fx",
                jit=0.7,
            )
        if (
            0.02 < dt < 0.5
        ):  # churned foam where the body went through: one tangled run of loops
            for col, w, k in [("bone", 0.72, 1.0), ("mint", 0.62, 0.7)]:
                wd = (95 + 470 * dt) * z * k
                n = int(5 + 4 * z)
                t = np.linspace(0, 2 * np.pi * n, n * 16)
                u = np.linspace(-1, 1, len(t))
                hh = (
                    (1 - u * u)
                    * (26 + 70 * np.sin(min(1, dt / 0.25) * np.pi / 2))
                    * z
                    * k
                    * (1 - dt)
                )
                pad.add(
                    np.stack(
                        [
                            base + u * wd + 13 * z * np.cos(t),
                            y0
                            - 6
                            - hh
                            * (0.55 + 0.5 * np.sin(t))
                            * (1 + 0.25 * lf(r, len(t), 16)),
                        ],
                        -1,
                    ),
                    w=w,
                    col=col,
                    loose=0.9,
                    speed=1.4,
                    wob=2.6,
                    taper=(0.1, 0.3),
                    slot="fx",
                    lp=0.5,
                )


def footfalls():
    """(time, limb) of every hoof strike, from the traced toes"""
    ts = np.linspace(0, 1, 400, endpoint=False)
    out = []
    for k in ["HF", "HN", "FF", "FN"]:
        y = np.array([horse_pose(p)[1][k][-1] for p in ts])
        g = y[:, 1] > 345
        i = [j for j in range(400) if g[j] and not g[j - 1]]
        if i:
            out.append((ts[i[0]], k))
    return sorted(out)


FF = footfalls()


def strikes():
    r = []
    for n in range(0, 25):
        for ph, k in FF:
            t = (n + ph) * GAL
            if t < 2.70 or 13.80 < t < 16:
                r.append((t, k))
    return r


STR = strikes()


def dust(pad, T):
    for i, (t, k) in enumerate(STR):
        dt = T - t
        if not 0 <= dt < 0.16:
            continue
        R = np.random.default_rng([i, 9])
        toe = horse_at(t)["L"][k + "_toe"]
        c = toe + np.array([-WS * dt, 4])
        for j in range(int(R.integers(2, 5))):
            a = R.uniform(-2.9, -1.9)
            l = R.uniform(16, 52) * (1 + dt * 3)
            o = c + np.array([R.normal(-14, 16), R.normal(0, 4)])
            pad.flick(
                o + np.array([np.cos(a), np.sin(a)]) * (10 + dt * 180),
                o + np.array([np.cos(a), np.sin(a)]) * (10 + dt * 180 + l),
                0.05,
                w=R.uniform(0.4, 0.75),
                col=["yellow", "bone", "main"][int(R.integers(0, 3))],
                taper=(0.1, 0.6),
                slot="fx",
            )


def bubbles(pad, T):
    if not 8.0 < T < 12.1:
        return
    for i in range(26):
        R = np.random.default_rng([i, 31])
        t0 = R.uniform(7.9, 11.9)
        dt = T - t0
        if not 0 < dt < 0.75:
            continue
        x = 1500 if i % 3 else 1150
        x = x + R.normal(0, 60) - WS * 0.42 * dt
        y = float(WH(t0)[1]) + R.normal(0, 70) - dt * R.uniform(120, 260)
        s = R.uniform(5, 17)
        t = np.linspace(0, 2 * np.pi * R.uniform(0.9, 1.5), 16)
        if y < surf_y(T) + 30:
            continue
        pad.add(
            np.array([x, y]) + s * np.stack([np.cos(t), np.sin(t)], -1),
            w=0.5,
            col="mint" if i % 2 else "bone",
            loose=0.6,
            wob=0.8,
            jit=0.6,
            slot="fx",
        )


# accent schedule: T0,T1,part,gesture,colour,weight,options
A_ = [
    (0.0, 0.42, "HF", "across", "cobalt", 0.95, dict(n=15, u0=0.02, u1=0.62)),
    (0.55, 1.0, "neck", "coil", "yellow", 1.0, dict(n=4, u0=0.06, u1=0.42)),
    (1.0, 1.55, "HN", "across", "cobalt", 0.95, dict(n=13, u0=0.0, u1=0.5)),
    (1.35, 1.75, "trunk", "coil", "mint", 0.8, dict(n=4, u0=0.55, u1=0.9)),
    (1.95, 2.5, "tail", "along", "yellow", 0.9, dict(n=4, u0=0.1, u1=1.0)),
    (2.2, 2.75, "FN", "across", "cobalt", 0.95, dict(n=13, u0=0.0, u1=0.55)),
    (4.1, 4.75, "FF", "across", "cobalt", 1.0, dict(n=17, u0=0.08, u1=0.92)),
    (4.55, 4.95, "trunk", "across", "yellow", 1.0, dict(n=9, u0=0.1, u1=0.7)),
    (5.1, 5.75, "FF", "across", "cobalt", 1.0, dict(n=16, u0=0.1, u1=0.9)),
    (5.5, 5.9, "neck", "edge", "mint", 1.2, dict(v=0.5, u0=0.0, u1=0.45)),
    (6.1, 6.95, "FN", "across", "cobalt", 0.95, dict(n=17, u0=0.1, u1=0.85)),
    (6.3, 6.75, "trunk", "coil", "yellow", 0.9, dict(n=5, u0=0.15, u1=0.8)),
    (8.45, 9.05, "FN", "across", "cobalt", 1.0, dict(n=13, u0=0.05, u1=0.95)),
    (9.0, 9.5, "trunk", "coil", "mint", 0.9, dict(n=6, u0=0.12, u1=0.5)),
    (9.6, 10.2, "HN", "across", "yellow", 0.9, dict(n=7, u0=0.1, u1=0.9)),
    (9.9, 10.5, "FF", "across", "cobalt", 1.0, dict(n=12, u0=0.05, u1=0.95)),
    (
        10.6,
        11.1,
        "trunk",
        "across",
        "mint",
        0.85,
        dict(n=13, u0=0.35, u1=0.8, v0=0.45, v1=0.95),
    ),
    (11.1, 11.8, "FN", "across", "cobalt", 1.0, dict(n=13, u0=0.05, u1=0.95)),
    (11.6, 12.2, "HF", "across", "yellow", 0.9, dict(n=7, u0=0.1, u1=0.9)),
    (13.8, 14.3, "HN", "across", "cobalt", 0.95, dict(n=14, u0=0.0, u1=0.6)),
    (14.4, 14.85, "trunk", "coil", "yellow", 0.95, dict(n=4, u0=0.02, u1=0.3)),
    (14.75, 15.2, "neck", "across", "mint", 0.8, dict(n=7, u0=0.05, u1=0.45)),
    (15.2, 15.7, "FF", "across", "cobalt", 0.95, dict(n=13, u0=0.0, u1=0.6)),
    (15.6, 16.0, "tail", "along", "yellow", 0.9, dict(n=4, u0=0.1, u1=1.0)),
]


def acc_at(T):
    return [(p, g, c, w, k) for a, b, p, g, c, w, k in A_ if a <= T < b]


RESEED = {0: 3008}


def drawing(T, i):
    rng = np.random.default_rng([RESEED.get(i, 2027), i])
    pad = Pad(rng)
    for lo, hi, wh, k0, k1 in [
        (M1[0], M1[1], 1, "horse", "crane"),
        (M2[0], M2[1], 2, "crane", "whale"),
        (M3[0], M3[1], 3, "whale", "horse"),
    ]:
        if lo <= T < hi:
            morph(pad, wh, k0, k1, T, (T - lo) / (hi - lo), None)
            kind = None
            break
    else:
        kind = (
            "horse" if (T < M1[0] or T >= M3[1]) else "crane" if T < M2[0] else "whale"
        )
        c = AT[kind](T)
        skip = set()
        if rng.random() < 0.22 and kind == "horse":
            skip = {
                str(rng.choice(["mane", "tail", "HF", "FF"]))
            }  # something always missing somewhere
        MARKS[kind](pad, c, acc_at(T), skip=skip)
    dust(pad, T)
    splash(pad, T)
    bubbles(pad, T)
    if rng.random() < 0.45:
        for _ in range(int(rng.integers(2, 8))):
            q = np.array([rng.uniform(300, 1650), rng.uniform(150, 1250)])
            a = rng.uniform(0, 6.28)
            pad.flick(
                q,
                q + rng.uniform(4, 26) * np.array([np.cos(a), np.sin(a)]),
                0.05,
                w=rng.uniform(0.3, 0.7),
                col="bone",
                slot="fx",
            )
    return pad.S, rng


def schedule():
    r = np.random.default_rng(8)
    st = [0]
    while st[-1] < NF:
        T = st[-1] / FPS
        fast = any(a - 0.1 <= T < b for a, b in (M1, M2, M3))
        st.append(st[-1] + int(r.choice([4, 5, 5, 6] if fast else [5, 6, 6, 7, 7])))
    st = st[:-1]
    if NF - st[-1] < 4:
        st = st[:-1]
    return st


SCH = schedule()
SIZE, FRAMES, STARTS = (W, H), NF, SCH
# ------------------------------------------------------------------ texture flashes (paint marks, 1-3 drawings)
FL = [
    (1.36, 0.20, 1, (420, 430), 0.62, (70, 120, 120), 0.42, 20),
    (2.74, 0.17, 2, (560, 760), 0.95, (52, 92, 104), 0.50, 24),
    (4.62, 0.12, 3, (1250, 520), 0.9, (230, 214, 180), 0.6, 0),
    (5.72, 0.20, 1, (1380, 360), 0.7, (92, 70, 120), 0.46, 80),
    (7.42, 0.12, 5, (1130, 760), 0.62, (236, 228, 205), 0.5, 0),
    (7.62, 0.16, 2, (1080, 700), 1.0, (60, 120, 130), 0.42, -8),
    (9.32, 0.20, 1, (520, 980), 0.7, (58, 120, 128), 0.40, 0),
    (10.72, 0.15, 4, (1450, 1080), 0.62, (40, 92, 120), 0.42, 15),
    (12.10, 0.14, 5, (1430, 540), 0.8, (240, 230, 205), 0.5, 40),
    (12.34, 0.15, 0, (860, 900), 0.9, (64, 126, 132), 0.42, -62),
    (15.05, 0.13, 3, (560, 560), 0.9, (230, 214, 180), 0.55, 90),
]
_mk = None


def marks():
    global _mk
    if _mk is None:
        t = np.load(ASSETS / "marks.npy").astype(np.float32) / 255
        h, w = t.shape
        _mk = [
            np.clip(
                (
                    t[
                        (i // 3) * h // 2 : (i // 3 + 1) * h // 2,
                        (i % 3) * w // 3 : (i % 3 + 1) * w // 3,
                    ]
                    - 0.05
                )
                * 1.15,
                0,
                1,
            )
            for i in range(6)
        ]
    return _mk


def flash(f, T, di):
    for t0, d, m, xy, sc, col, al, rot in FL:
        if not t0 <= T < t0 + d:
            continue
        k = int((T - t0) / 0.09)
        M = marks()[m]
        h, w = M.shape
        A = cv2.getRotationMatrix2D((w / 2, h / 2), rot + k * 7, sc * (1 + 0.06 * k))
        A[:, 2] += np.array(xy) - np.array([w / 2, h / 2]) + np.array([-46 * k, 0])
        a = cv2.warpAffine(M, A, (W, H), flags=cv2.INTER_AREA)[..., None] * al
        f = f * (1 - a) + a * np.array(col, np.float32) / 255 * (
            0.62 + 0.38 * np.clip(f.mean(2, keepdims=True) * 2, 0, 1) + 0.1
        )
    return f


# ------------------------------------------------------------------ frame
_L = None
_c = {}
_g = None


def base():
    global _L, _g
    if _L is None:
        _L = comp.Layers(ASSETS)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        wv = (
            0.5
            + 0.25 * np.sin(xx * 2 * np.pi / 4.7) * (1 + 0.0 * yy)
            + 0.25 * np.sin(yy * 2 * np.pi / 4.7)
        )
        r = np.random.default_rng(1)
        n = cv2.GaussianBlur(r.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1.6)
        wv = wv + n * 0.9
        v = (
            1
            - 0.30
            * (((xx / W - 0.5) / 0.72) ** 2 + ((yy / H - 0.5) / 0.72) ** 2) ** 1.4
        )
        _g = (
            wv,
            v[..., None],
            [
                cv2.GaussianBlur(
                    np.random.default_rng(100 + i)
                    .normal(0, 1, (H + 64, W + 64))
                    .astype(np.float32),
                    (0, 0),
                    0.8,
                )
                for i in range(6)
            ],
        )
    return _L


def ink_layer(i):
    if i not in _c:
        _c.clear()
        T = (SCH[i] + (SCH[i + 1] if i + 1 < len(SCH) else NF)) / 2 / FPS
        s, rng = drawing(T, i)
        _c[i] = (render(s, W, H, rng), T)
    return _c[i]


def frame(n):
    L = base()
    T = n / FPS
    i = int(np.searchsorted(SCH, n, side="right") - 1)
    a, Td = ink_layer(i)
    f = comp.world(L, T / DUR, float(GY(T)[0]))
    f = flash(f, SCH[i] / FPS + 1e-6, i)
    f = f * _g[1] * 1.16
    f = np.where(f > 0.8, 0.8 + (1 - np.exp(-(f - 0.8) / 0.2)) * 0.2, f)
    f = ink_over(f, a)
    wv, _, gr = _g
    f = f * (1 + 0.045 * (wv[..., None] - 0.5))
    g = n // 2
    R = np.random.default_rng(g)
    G = gr[int(R.integers(0, 6))]
    oy, ox = R.integers(0, 64, 2)
    G = G[oy : oy + H, ox : ox + W]
    l = f.mean(2)
    f = f + (G * (0.020 + 0.030 * np.sqrt(np.clip(l, 0, 1))))[..., None]
    return (np.clip(f + 0.004, 0, 1) * 255 + 0.5).astype("u1")
