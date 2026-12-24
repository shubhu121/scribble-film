import cv2, numpy as np


def ink_over(f, a):
    sh = cv2.GaussianBlur(np.roll(a[..., 3], (3, 2), (0, 1)), (0, 0), 4)[..., None]
    f = f * (1 - 0.38 * sh)
    return f * (1 - a[..., 3:]) + a[..., :3]


def wrap(a, ov):
    """overlap the end onto the start along a minimum-error seam, so the join runs between brush strokes"""
    W = a.shape[1]
    L = a[:, :ov]
    R = a[:, W - ov :]
    e = ((cv2.GaussianBlur(L, (0, 0), 2) - cv2.GaussianBlur(R, (0, 0), 2)) ** 2).sum(2)
    e = e + 1e-4 + 0.02 * np.abs(np.linspace(-1, 1, ov))[None] ** 4
    c = e.copy()
    for y in range(1, c.shape[0]):
        p = np.pad(c[y - 1], 1, constant_values=1e9)
        c[y] += np.minimum(np.minimum(p[:-2], p[1:-1]), p[2:])
    s = np.zeros(c.shape[0], int)
    s[-1] = c[-1].argmin()
    for y in range(c.shape[0] - 2, -1, -1):
        j = s[y + 1]
        lo = max(0, j - 1)
        s[y] = lo + c[y, lo : j + 2].argmin()
    # break the join into horizontal bristle runs of different length, the way one stroke overlaps another
    r = np.random.default_rng(a.shape[1])
    off = np.zeros(len(s))
    y = 0
    while y < len(s):
        n = int(r.integers(5, 34))
        off[y : y + n] = r.normal(0, 85) + np.cumsum(
            r.normal(0, 3.0, len(off[y : y + n]))
        )
        y += n
    s = np.clip(s + off, 24, ov - 24)
    f = np.interp(
        np.arange(len(s)),
        np.arange(0, len(s) + 40, 40),
        r.uniform(6, 46, len(range(0, len(s) + 40, 40))),
    )
    m = np.clip((np.arange(ov)[None] - s[:, None]) / f[:, None] + 0.5, 0, 1).astype(
        np.float32
    )
    m = cv2.GaussianBlur(m, (0, 0), 1.1)
    j = R * (1 - m[..., None]) + L * m[..., None]
    out = np.concatenate([j, a[:, ov : W - ov]], 1)
    return out


class Panorama:
    """Fit a painting to a chosen height and scroll one complete period."""

    def __init__(self, path, height, overlap=0.09, width=None):
        src = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
        if src is None:
            raise FileNotFoundError(path)
        if src.dtype != np.uint8 or src.ndim != 3:
            raise ValueError("Use 8-bit RGB or RGBA paint")
        width = width or round(height * src.shape[1] / src.shape[0])
        ov = round(width * overlap)
        if not 48 <= ov < width / 2:
            raise ValueError(
                "Overlap needs at least 48 pixels and less than half the width"
            )
        img = cv2.resize(src, (width, height), interpolation=cv2.INTER_AREA)
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGBA).astype(np.float32) / 255
        img[..., :3] *= img[..., 3:]
        self.strip = wrap(img, ov)
        self.period = width - ov

    def window(self, phase, size, y=0):
        """Return premultiplied RGBA. The top of the layer is at screen y."""
        w, h = size
        x = (phase % 1) * self.period
        cols = np.arange(int(x), int(x) + w + 2) % self.period
        view = self.strip[:, cols, :]
        m = np.float32([[1, 0, x - int(x)], [0, 1, -y]])
        return cv2.warpAffine(
            view, m, (w, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP
        )


def over(rgb, layer):
    return rgb * (1 - layer[..., 3:]) + layer[..., :3]


def holds(count, fast=(), seed=8):
    """Yield drawing starts; each fast interval is a pair of phase fractions."""
    if count < 4:
        raise ValueError("At least four frames required")
    rng = np.random.default_rng(seed)
    start = 0
    while start < count:
        yield start
        choices = (
            [4, 5, 5, 6]
            if any(a <= start / count < b for a, b in fast)
            else [5, 6, 6, 7, 7]
        )
        remaining = count - start
        valid = [n for n in choices if remaining - n >= 4]
        start += (
            int(rng.choice(valid))
            if valid
            else min(7, remaining)
            if remaining <= 7
            else 4
        )
