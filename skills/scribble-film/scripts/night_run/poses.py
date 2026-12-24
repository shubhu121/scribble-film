"""Hand-traced pose data (from motion plates) -> periodic splines -> body parts.
A part is a pair of edge curves (A,B), N points each, root first. Local units, y down, creature faces +x."""

import numpy as np
from scipy.interpolate import CubicSpline

N = 28
K = [
    "ear",
    "poll",
    "fore",
    "muz",
    "chin",
    "jaw",
    "thr",
    "neckb",
    "chest",
    "with",
    "back",
    "croup",
    "dock",
    "butt",
    "flank",
    "girth",
    "eye",
]


def _r(s):
    return [tuple(float(v) for v in p.split(",")) for p in s.split()]


H = {}


def horse(f, body, FN, FF, HN, HF, T):
    H[f] = dict(body=_r(body), FN=_r(FN), FF=_r(FF), HN=_r(HN), HF=_r(HF), T=_r(T))


horse(
    7,
    "1012,108 985,128 1005,155 1080,295 1045,328 965,265 925,252 850,325 840,410 700,215 590,250 430,230 310,248 290,340 460,408 690,442 1015,202",
    "800,410 890,525 955,610 1015,652",
    "715,430 690,535 680,640 748,683",
    "420,400 310,525 328,650 395,685",
    "400,420 235,495 185,590 122,622",
    "310,250 220,310 150,400 100,500",
)
horse(
    13,
    "1018,102 985,122 1010,150 1087,290 1055,322 968,262 930,247 850,322 822,418 695,205 590,242 430,218 318,240 300,330 450,400 665,437 1018,193",
    "790,420 850,540 888,640 945,690",
    "690,440 645,535 603,630 648,683",
    "410,400 275,500 258,630 293,685",
    "370,415 245,455 215,570 157,618",
    "318,240 230,310 140,400 60,490",
)
horse(
    19,
    "1012,87 985,105 1003,130 1083,272 1050,303 960,240 925,230 842,330 815,410 700,200 600,228 435,200 330,222 303,310 465,380 680,430 1012,178",
    "755,420 755,545 765,650 838,690",
    "700,440 660,550 595,610 540,660",
    "430,390 285,480 240,595 180,645",
    "340,420 270,435 290,575 262,630",
    "330,222 240,290 150,370 40,450",
)
horse(
    25,
    "998,68 970,90 990,118 1075,252 1045,284 955,225 922,218 845,310 815,400 690,190 605,215 435,188 335,218 310,310 475,370 690,423 1003,160",
    "740,420 700,535 680,640 733,690",
    "745,430 745,550 665,580 582,590",
    "440,385 275,460 260,580 210,632",
    "430,410 335,475 388,570 382,635",
    "335,218 255,260 200,370 40,420",
)
horse(
    31,
    "998,57 965,75 990,105 1065,245 1035,275 945,212 915,200 838,300 820,385 700,175 605,205 435,180 325,222 310,290 480,368 700,410 1000,148",
    "745,400 705,535 650,615 627,688",
    "790,410 815,510 745,570 680,602",
    "455,390 295,450 330,580 322,655",
    "470,410 375,475 465,570 490,638",
    "325,222 240,290 215,380 30,410",
)
horse(
    37,
    "995,53 965,78 985,100 1060,245 1030,274 940,212 912,197 852,280 830,380 690,175 600,200 435,178 325,228 312,300 485,367 695,408 995,147",
    "750,400 775,535 700,585 617,588",
    "810,400 870,480 845,570 808,630",
    "455,390 345,475 425,585 438,655",
    "480,400 430,495 520,605 568,650",
    "325,228 250,290 200,410 30,405",
)
horse(
    43,
    "998,60 970,85 985,105 1063,255 1030,282 940,218 912,202 855,275 838,378 690,185 610,205 430,185 325,238 313,295 490,372 710,412 1000,152",
    "780,400 840,500 765,555 695,578",
    "840,400 905,480 925,565 935,635",
    "470,400 410,490 490,600 535,648",
    "480,420 435,505 520,605 572,674",
    "325,238 250,290 200,420 40,420",
)
horse(
    49,
    "1016,78 985,100 1003,125 1078,270 1045,300 950,235 922,213 858,285 845,390 680,190 590,217 435,200 325,258 313,320 500,395 740,417 1017,170",
    "810,420 895,470 875,555 808,592",
    "830,420 890,505 955,590 1028,617",
    "480,410 460,520 565,610 625,660",
    "430,420 355,530 395,650 475,685",
    "325,258 235,310 150,440 30,450",
)
horse(
    55,
    "1035,100 1000,120 1022,140 1093,290 1060,322 965,245 935,230 873,285 850,395 680,200 595,228 435,213 330,262 313,330 495,410 765,420 1035,192",
    "830,420 925,465 945,555 925,628",
    "820,430 880,515 935,605 990,658",
    "480,420 478,535 570,625 637,675",
    "410,420 300,510 295,645 372,683",
    "330,262 235,330 150,440 50,510",
)
horse(
    61,
    "1052,118 1010,140 1040,160 1112,310 1080,338 980,265 950,248 885,300 868,400 690,215 600,240 445,217 335,252 315,340 492,407 760,438 1050,208",
    "860,430 940,500 1000,585 1052,637",
    "790,440 808,555 830,655 905,685",
    "470,420 425,550 480,655 558,690",
    "400,430 270,500 235,620 272,685",
    "335,252 240,310 140,400 110,530",
)
F = sorted(H)


def _stack():
    out = []
    for f in F:
        h = H[f]
        b = np.array(h["body"])
        c = (b[9] + b[11] + b[14] + b[15]) / 4  # trunk centre
        v = np.vstack([b] + [np.array(h[k]) for k in ["FN", "FF", "HN", "HF", "T"]])
        cy = 330.0  # keep vertical bob, remove horizontal drift
        out.append(v - np.array([c[0], cy]))
    return np.array(out)


_S = _stack()
_t = np.array([(f - 7) / 62.0 for f in F])
_sp = CubicSpline(np.r_[_t, 1.0], np.concatenate([_S, _S[:1]]), bc_type="periodic")


def _rot(p, c, a, s=1.0):
    ca, sa = np.cos(a), np.sin(a)
    d = (p - c) * s
    return c + np.stack(
        [d[..., 0] * ca - d[..., 1] * sa, d[..., 0] * sa + d[..., 1] * ca], -1
    )


def resample(p, n=N):
    p = np.asarray(p, float)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    u = np.linspace(0, d[-1], n)
    return np.stack([np.interp(u, d, p[:, 0]), np.interp(u, d, p[:, 1])], -1)


def smooth(p, n=N, k=3):
    p = np.asarray(p, float)
    d = np.r_[0, np.cumsum(np.maximum(1e-3, np.hypot(*np.diff(p, axis=0).T)))]
    d /= d[-1]
    if len(p) < 3:
        return resample(p, n)
    from scipy.interpolate import PchipInterpolator

    c = CubicSpline(d, p) if k == 3 else PchipInterpolator(d, p)
    return c(np.linspace(0, 1, n))


def ribbon(joints, widths, n=N, k=1):
    """edges from a joint chain with full widths at each joint"""
    j = np.asarray(joints, float)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(j, axis=0).T))]
    d /= d[-1]
    u = np.linspace(0, 1, n)
    c = smooth(j, n, k)
    w = np.interp(u, d, widths) / 2
    t = np.gradient(c, axis=0)
    t /= np.maximum(1e-6, np.hypot(t[:, 0], t[:, 1]))[:, None]
    nrm = np.stack([t[:, 1], -t[:, 0]], -1)  # left of travel
    return np.stack([c + nrm * w[:, None], c - nrm * w[:, None]])


def horse_pose(ph, stretch=1.07, neck=0.13, reach=1.12):
    v = _sp(ph % 1.0).copy()
    b = v[:17]
    L = {k: b[i].copy() for i, k in enumerate(K)}
    w = L["with"].copy()
    for k in ["ear", "poll", "fore", "muz", "chin", "jaw", "thr", "eye"]:
        L[k] = _rot(L[k], w + np.array([60, 40]), neck, 1.05)
    # head reaches further forward in a run
    for k in ["fore", "muz", "chin", "eye"]:
        L[k] = _rot(L[k], L["poll"], -0.16)
    legs = {"FN": v[17:21], "FF": v[21:25], "HN": v[25:29], "HF": v[29:33]}
    T = v[33:37]
    for k in legs:
        r = legs[k][0]
        legs[k] = np.vstack([r, r + (legs[k][1:] - r) * np.array([reach, 1.0])])
    for k in L:
        L[k] = L[k] * np.array([stretch, 1])
    for k in legs:
        legs[k] = legs[k] * np.array([stretch, 1])
    T = T * np.array([stretch, 1])
    return L, legs, T


def horse_parts(ph, **kw):
    L, legs, T = horse_pose(ph, **kw)
    return horse_from(L, legs, T)


def horse_from(L, legs, T):
    P = {}
    sh = (L["with"] * 0.45 + L["chest"] * 0.55) + np.array([-10, -10])
    hip = L["croup"] * 0.62 + L["flank"] * 0.38 + np.array([-25, 20])
    top = smooth(
        [
            L["dock"],
            (L["dock"] + L["croup"]) / 2 + np.array([0, -8]),
            L["croup"],
            L["back"],
            L["with"],
        ]
    )
    bot = smooth(
        [
            L["butt"],
            (L["butt"] * 0.5 + L["flank"] * 0.5) + np.array([0, 25]),
            L["flank"],
            (L["flank"] + L["girth"]) / 2 + np.array([0, 10]),
            L["girth"],
            L["chest"],
        ]
    )
    P["trunk"] = np.stack([top, bot])
    ntop = smooth(
        [
            L["with"],
            (L["with"] * 0.5 + L["poll"] * 0.5) + np.array([0, -22]),
            L["poll"],
            L["fore"],
            (L["fore"] + L["muz"]) / 2 + np.array([3, -2]),
            L["muz"],
        ],
        k=1,
    )
    nbot = smooth(
        [
            L["chest"],
            L["neckb"],
            L["thr"],
            L["jaw"],
            (L["jaw"] + L["chin"]) / 2 + np.array([0, 3]),
            L["chin"],
        ],
        k=1,
    )
    P["neck"] = np.stack([ntop, nbot])
    for k in ["FN", "FF"]:
        P[k] = ribbon(
            np.vstack([sh + np.array([0, 10 if k == "FN" else 25]), legs[k]]),
            [95, 72, 36, 27, 40],
        )
    for k in ["HN", "HF"]:
        P[k] = ribbon(np.vstack([hip, legs[k]]), [130, 96, 38, 28, 42])
    P["tail"] = ribbon(
        smooth(np.vstack([L["dock"], T[1:]]), 8), [14, 40, 58, 66, 62, 54, 44, 30]
    )
    m0 = L["poll"] + np.array([-6, -4])
    m1 = L["with"] + np.array([10, -2])
    crest = smooth([m0, (m0 + m1) / 2 + np.array([0, -24]), m1])
    P["mane"] = np.stack(
        [crest, crest + np.array([-78, -42]) * np.linspace(0.75, 1.0, N)[:, None]]
    )
    return dict(
        kind="horse",
        P=P,
        L={
            **L,
            "hip": hip,
            "sh": sh,
            **{k + "_toe": legs[k][-1] for k in legs},
            **{k + "_fet": legs[k][-2] for k in legs},
        },
    )


# ---------------------------------------------------------------- crane
_CR = np.array(
    [  # W, P, T1, T2, T3 relative to wing root, 11 poses over one beat (0 = top of stroke, going down)
        [-15, -205, -45, -370, -170, -300, -225, -115, -205, 0],
        [12, -150, 22, -300, -108, -260, -213, -90, -213, 0],
        [32, -83, 74, -188, -58, -148, -213, -43, -218, -3],
        [48, 15, 112, -30, 10, 40, -140, 20, -213, -6],
        [42, 108, 98, 205, -5, 203, -135, 118, -230, 20],
        [45, 115, 30, 342, -65, 272, -145, 142, -235, 30],
        [2, -22, -18, 292, -113, 237, -165, 92, -232, 27],
        [-17, -125, -150, 95, -225, 10, -205, 5, -185, 12],
        [-16, -175, -198, -215, -238, -150, -218, -50, -220, 12],
        [-33, -182, -155, -365, -255, -300, -230, -112, -215, 12],
        [-28, -190, -110, -392, -222, -308, -235, -118, -210, 8],
    ],
    float,
).reshape(11, 5, 2)
_csp = CubicSpline(
    np.linspace(0, 1, 12), np.concatenate([_CR, _CR[:1]]), bc_type="periodic"
)


def crane_from(wn, wf, bob=0, neckdrop=0, legdrop=0):
    B = np.array([0, bob])
    P = {}

    def wing(w, root):
        W, Pt, T1, T2, T3 = w
        r = root
        lead = smooth(
            [
                r,
                r + W * 0.55 + np.array([10, 0]) * np.sign(W[1] + 1e-3) * -1,
                r + W,
                r + W * 0.45 + Pt * 0.55 + np.array([8, 0]),
                r + Pt,
            ],
            k=1,
        )
        trail = smooth([r + T3, r + T2, r + T1, r + T1 * 0.55 + Pt * 0.45, r + Pt], k=1)
        return np.stack([lead, trail])

    rn = np.array([-10.0, 6.0]) + B
    rf = np.array([22.0, 2.0]) + B
    P["FN"] = wing(wn, rn)
    P["FF"] = wing(wf, rf)
    top = smooth([(-232, 14), (-160, -8), (-70, -16), (0, -4), (38, 16)])
    bot = smooth([(-232, 24), (-160, 52), (-80, 66), (-10, 58), (38, 34)])
    P["trunk"] = np.stack([top, bot]) + B
    c = (
        np.array(
            [
                (38, 24),
                (110, 44),
                (200, 36 + neckdrop * 0.4),
                (285, 16 + neckdrop * 0.8),
                (330, 12 + neckdrop),
                (352, 14 + neckdrop),
                (445, 34 + neckdrop * 1.1),
            ],
            float,
        )
        + B
    )
    P["neck"] = ribbon(c, [40, 22, 15, 15, 34, 22, 3])
    P["HN"] = ribbon(
        np.array(
            [
                (-170, 42),
                (-290, 52 + legdrop * 0.4),
                (-420, 58 + legdrop),
                (-500, 70 + legdrop * 1.2),
            ],
            float,
        )
        + B,
        [20, 9, 8, 10],
    )
    P["HF"] = ribbon(
        np.array(
            [
                (-165, 36),
                (-280, 40 + legdrop * 0.4),
                (-410, 40 + legdrop),
                (-485, 48 + legdrop * 1.2),
            ],
            float,
        )
        + B,
        [16, 8, 7, 8],
    )
    P["tail"] = ribbon(
        np.array([(-215, 18), (-262, 20), (-318, 30)], float) + B, [34, 50, 38]
    )
    cr = resample([(40, 8), (-60, -14), (-160, -4)]) + B
    P["mane"] = np.stack([cr, cr + np.array([-30, -14])])
    return dict(
        kind="crane",
        P=P,
        L=dict(
            head=c[4],
            eye=c[4] + np.array([4, -5]),
            beak=c[6],
            toeN=np.array([-500, 70 + legdrop * 1.2]) + B,
            toeF=np.array([-485, 48 + legdrop * 1.2]) + B,
            root=rn,
        ),
    )


def crane_parts(ph, neckdrop=0, legdrop=0):
    w = _csp(ph % 1.0)
    f = _csp((ph - 0.03) % 1.0) * 0.86
    f = _rot(f, np.zeros(2), 0.42 * np.clip(-(f[2:3, 1]) / 200, -0.55, 1).mean())
    f = f * np.array([0.82, 1])
    bob = 14 * np.cos(2 * np.pi * (ph - 0.55))
    return crane_from(
        w,
        f,
        bob,
        neckdrop + 6 * np.sin(2 * np.pi * ph),
        legdrop + 8 * np.sin(2 * np.pi * (ph - 0.2)),
    )


def crane_dive(fold):
    """wings swept back along the body; fold 0..1"""
    sw = np.array([(26, -58), (-372, -96), (-300, -52), (-236, -22), (-170, 8)], float)
    full = _csp(0.02)
    w = full * (1 - fold) + sw * fold
    f = w * np.array([0.94, 0.6]) + np.array([22, -34]) * fold
    return crane_from(w, f, 0, -14 * fold, -6 * fold)


# ---------------------------------------------------------------- humpback
_wt = np.array(
    [
        [0, 5, 10],
        [0.03, 12, 34],
        [0.08, 20, 58],
        [0.15, 38, 82],
        [0.24, 62, 98],
        [0.36, 92, 118],
        [0.5, 104, 114],
        [0.64, 94, 98],
        [0.76, 66, 68],
        [0.88, 36, 36],
        [1.0, 15, 17],
    ],
    float,
)


def whale_from(spine_y, fin, finf, fl, pitch=0, Ln=885):
    """spine_y: function u->y offset; fin: near pectoral angle (rad, 0=back along body, +=down)"""
    u = np.linspace(0, 1, N * 2)
    x = 440 - Ln * u
    y = spine_y(u)
    c = np.stack([x, y], -1)
    t = np.gradient(c, axis=0)
    t /= np.hypot(t[:, 0], t[:, 1])[:, None]
    nrm = np.stack([-t[:, 1], t[:, 0]], -1)
    nrm *= np.sign(-nrm[:, 1:2])
    top = c + nrm * np.interp(u, _wt[:, 0], _wt[:, 1])[:, None]
    bot = c - nrm * np.interp(u, _wt[:, 0], _wt[:, 2])[:, None]
    P = {}
    cut = 0.3
    f = u <= cut + 1e-9
    P["neck"] = np.stack([resample(top[f][::-1]), resample(bot[f][::-1])])
    g = u >= cut - 0.02
    P["trunk"] = np.stack([resample(top[g][::-1]), resample(bot[g][::-1])])
    at = lambda s, arr: np.array(
        [np.interp(s, u, arr[:, 0]), np.interp(s, u, arr[:, 1])]
    )
    base = lambda s: np.arctan2(
        *(at(s + 0.03, c) - at(s, c))[::-1]
    )  # heading toward the tail

    def limb(root, a, L, W, bend):
        d = np.array([np.cos(a), np.sin(a)])
        q = np.array([-d[1], d[0]])
        s = np.linspace(0, 1, 6)
        j = root + np.outer(s * L, d) + np.outer(np.sin(s * np.pi / 2) ** 2 * bend, q)
        return ribbon(smooth(j, 8), np.array(W, float))

    r = at(0.33, c) + np.array([0, 34])
    P["FN"] = limb(r, base(0.33) - fin, 300, [46, 68, 70, 66, 62, 54, 42, 12], 44)
    rf = at(0.36, c) + np.array([-4, 64])
    P["FF"] = limb(rf, base(0.36) - finf, 235, [40, 56, 58, 54, 50, 44, 32, 10], 34)
    te = at(1.0, c)
    ta = base(0.955) + fl
    P["HN"] = limb(te, ta - 0.20, 190, [22, 52, 66, 62, 50, 36, 20, 5], -30)
    P["HF"] = limb(te, ta + 0.42, 165, [20, 46, 58, 54, 44, 30, 18, 5], 30)
    P["tail"] = ribbon(np.stack([at(0.82, c), at(0.92, c), te]), [60, 44, 26])
    m = np.array([at(s, top) for s in np.linspace(0.1, 0.5, N)])
    P["mane"] = np.stack([m, m + np.array([-22, -16])])
    q_ = lambda s, f: at(s, c) * (1 - abs(f)) + at(s, top if f < 0 else bot) * abs(f)
    L = dict(
        eye=q_(0.238, 0.10),
        snout=at(0, c),
        chin=at(0.03, bot),
        mouth=[
            q_(0.0, 0.35),
            q_(0.05, 0.10),
            q_(0.11, 0.02),
            q_(0.17, 0.06),
            q_(0.205, 0.20),
            q_(0.232, 0.42),
        ],
        dors=[at(0.635, top), at(0.705, top) + np.array([-10, -34]), at(0.725, top)],
        hole=at(0.19, top),
        grooves=[
            np.array(
                [
                    at(s, c) * (1 - q) + at(s, bot) * q
                    for s in np.linspace(
                        0.055 + 0.022 * i if i < 4 else 0.1, 0.56 - 0.02 * i, 16
                    )
                ]
            )
            for i, q in enumerate([1.0, 0.90, 0.79, 0.68, 0.57, 0.47])
        ],
        tub=[at(s, top) + np.array([0, 5]) for s in [0.03, 0.06, 0.09, 0.12, 0.15]],
        te=te,
        spine=c,
    )
    return dict(kind="whale", P=P, L=L)


def whale_parts(ph, arch=0.0, amp=1.0):
    w = 2 * np.pi * ph

    def sy(u):
        g = 0.10 * (1 - u) ** 2 * 1.2 + np.clip(u - 0.25, 0, 1) ** 1.9 * 1.75
        return (
            amp
            * (
                150 * g * np.sin(w - 2.5 * u + 0.6)
                + 45 * g * np.maximum(0, np.sin(w - 2.5 * u + 0.6))
            )
            + arch * (u - 0.35) ** 2 * 420
        )

    fin = 1.12 + 0.62 * np.sin(w - 1.0)
    finf = 1.0 + 0.45 * np.sin(w - 0.5)
    fl = 0.55 * np.cos(w - 2.3 + 0.2)
    return whale_from(sy, fin, finf, fl)
