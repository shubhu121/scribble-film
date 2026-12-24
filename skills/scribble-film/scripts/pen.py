"""The hand: a pen with mass chases a moving target, so corners round, overshoot and loop."""

import numba as nb
import numpy as np
import skia


def resample(p, n=28):
    p = np.asarray(p, float)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    u = np.linspace(0, d[-1], n)
    return np.stack([np.interp(u, d, p[:, 0]), np.interp(u, d, p[:, 1])], -1)


@nb.njit(cache=True)
def _sim(T, spd, k, c, extra):
    n = T.shape[0]
    out = np.zeros((int(n / max(0.05, spd.min())) + extra + 8, 3))
    x = T[0, 0]
    y = T[0, 1]
    vx = vy = 0.0
    s = 0.0
    i = 0
    tail = 0
    while i < out.shape[0]:
        j = min(n - 1, int(s))
        fr = min(1.0, s - j)
        j2 = min(n - 1, j + 1)
        tx = T[j, 0] * (1 - fr) + T[j2, 0] * fr
        ty = T[j, 1] * (1 - fr) + T[j2, 1] * fr
        vx += k * (tx - x) - c * vx
        vy += k * (ty - y) - c * vy
        x += vx
        y += vy
        out[i, 0] = x
        out[i, 1] = y
        out[i, 2] = np.sqrt(vx * vx + vy * vy)
        i += 1
        s += spd[j]
        if s >= n - 1:
            tail += 1
            if tail > extra:
                break
    return out[:i]


def lf(rng, n, scale):
    m = max(4, int(n / scale) + 4)
    return np.interp(np.linspace(0, m - 1, n), np.arange(m), rng.normal(0, 1, m))


def hand(rng, path, speed=1.0, wob=2.2, loose=1.0, extra=5):
    """target polyline -> pen trace (x,y,speed)"""
    p = np.asarray(path, float)
    L = np.hypot(*np.diff(p, axis=0).T).sum()
    n = max(6, int(L / 5))
    T = resample(p, n)
    T = T + np.stack([lf(rng, n, 14), lf(rng, n, 14)], -1) * wob
    d = np.gradient(T, axis=0)
    a = np.unwrap(np.arctan2(d[:, 1], d[:, 0]))
    cu = np.abs(np.gradient(a))
    cu = np.convolve(np.pad(cu, 3, "edge"), np.ones(7) / 7, "valid")
    sp = speed * 3.2 / (1 + 3.0 * cu) * np.exp(0.22 * lf(rng, n, 20))
    k = 0.24 * np.exp(rng.normal(0, 0.38)) / loose
    k = min(k, 0.55)
    c = rng.uniform(0.95, 1.3) * np.sqrt(k)
    t = _sim(T, sp, k, c, extra)
    m = len(t)
    t[:, :2] += np.stack([lf(rng, m, 3.2), lf(rng, m, 3.2)], -1) * 0.55 * min(
        1.5, wob / 2
    ) + np.stack([lf(rng, m, 9), lf(rng, m, 9)], -1) * 0.9 * min(1.5, wob / 2)
    return t


class Stroke:
    __slots__ = ("p", "w", "col", "a", "slot")

    def __init__(s, p, w, col, a=1.0, slot=""):
        s.p = p
        s.w = w
        s.col = col
        s.a = a
        s.slot = slot


def ink(
    rng,
    path,
    w=8.0,
    col="main",
    speed=1.0,
    wob=2.2,
    loose=1.0,
    taper=(0.10, 0.30),
    a=1.0,
    slot="",
    extra=5,
    tmin=0.22,
):
    t = hand(rng, path, speed, wob, loose, extra)
    n = len(t)
    if n < 4:
        return None
    v = t[:, 2]
    vm = np.median(v) + 1e-3
    pr = np.clip(1.55 - 0.60 * (v / vm), 0.42, 1.75)
    pr = np.convolve(np.pad(pr, 4, "edge"), np.ones(9) / 9, "valid") * np.exp(
        0.20 * lf(rng, n, 16)
    )
    u = np.linspace(0, 1, n)
    ti, to = taper
    tp = np.minimum(1, tmin + (1 - tmin) * u / max(ti, 1e-3)) * np.minimum(
        1, tmin * 0.6 + (1 - tmin * 0.6) * (1 - u) / max(to, 1e-3)
    )
    return Stroke(
        t[:, :2],
        np.maximum(1.0, w * pr * tp * np.exp(rng.normal(0, 0.13))),
        col,
        a,
        slot,
    )


def lift(rng, s, prob=0.5, gap=(18, 60)):
    """lifted-pen breaks"""
    if s is None:
        return []
    if rng.random() > prob or len(s.p) < 40:
        return [s]
    n = len(s.p)
    c = int(n * rng.uniform(0.3, 0.75))
    d = np.hypot(*np.diff(s.p, axis=0).T)
    g = max(3, int(rng.uniform(*gap) / max(0.5, d.mean())))
    out = []
    for a, b in [(0, c), (min(n - 1, c + g), n)]:
        if b - a < 10:
            continue
        w = s.w[a:b].copy()
        m = min(8, (b - a) // 3)
        if a > 0:
            w[:m] *= np.linspace(0.35, 1, m)
        else:
            w[-m:] *= np.linspace(1, 0.35, m)
        out.append(Stroke(s.p[a:b], w, s.col, s.a, s.slot))
    return out


PAL = dict(
    main=(255, 76, 58),
    cobalt=(44, 104, 255),
    yellow=(255, 214, 28),
    mint=(96, 226, 160),
    bone=(240, 226, 196),
    plum=(168, 70, 150),
)
_tooth = None


def tooth(h, w, rng):
    global _tooth
    if _tooth is None or _tooth.shape[0] <= h or _tooth.shape[1] <= w:
        import cv2

        r = np.random.default_rng(5)
        H, W = max(2200, h + 32), max(2800, w + 32)
        t = np.zeros((H, W), np.float32)
        for s, a in [(1, 0.55), (2, 0.8), (5, 0.6)]:
            q = cv2.GaussianBlur(r.normal(0, 1, (H, W)).astype(np.float32), (0, 0), s)
            t += a * q / q.std()
        yy, xx = np.mgrid[0:H, 0:W]
        t += 0.75 * (np.sin(xx * 2 * np.pi / 6.3) * np.sin(yy * 2 * np.pi / 6.3))
        t = (t - t.min()) / (t.max() - t.min())
        lo, hi = np.percentile(t, [2, 98])
        _tooth = np.clip((t - lo) / (hi - lo), 0, 1)
    oy = rng.integers(0, _tooth.shape[0] - h)
    ox = rng.integers(0, _tooth.shape[1] - w)
    return _tooth[oy : oy + h, ox : ox + w]


def render(strokes, W, H, rng, tex=True):
    """-> float32 premultiplied RGBA"""
    surf = skia.Surface.MakeRaster(
        skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType)
    )
    c = surf.getCanvas()
    c.clear(0)
    for s in strokes:
        if s is None or len(s.p) < 2:
            continue
        col = PAL[s.col] if isinstance(s.col, str) else s.col
        j = rng.normal(0, 5, 3)
        r, g, b = [int(np.clip(v + q, 0, 255)) for v, q in zip(col, j)]
        p = s.p
        paint = skia.Paint(
            Color=skia.Color(r, g, b, int(255 * s.a)),
            AntiAlias=True,
            Style=skia.Paint.kStroke_Style,
            StrokeCap=skia.Paint.kRound_Cap,
        )
        if s.a < 0.99:
            c.saveLayerAlpha(None, int(255 * s.a))
            paint.setAlpha(255)
        for i in range(len(p) - 1):
            paint.setStrokeWidth(float((s.w[i] + s.w[i + 1]) / 2))
            c.drawLine(
                float(p[i, 0]),
                float(p[i, 1]),
                float(p[i + 1, 0]),
                float(p[i + 1, 1]),
                paint,
            )
        if s.a < 0.99:
            c.restore()
    a = (
        np.frombuffer(surf.makeImageSnapshot().tobytes(), np.uint8)
        .reshape(H, W, 4)
        .astype(np.float32)
        / 255
    )
    if tex:
        import cv2

        A = a[..., 3]
        soft = cv2.GaussianBlur(A, (0, 0), 2.4)
        t = tooth(H, W, rng)
        k = np.clip((soft * 1.30 - t * 0.84) / 0.16, 0, 1)
        k = 0.10 + 0.90 * k
        shade = np.minimum(1.12 - 0.26 * t, 1.06)
        a = a * k[..., None]
        a[..., :3] *= shade[..., None]
    return a
