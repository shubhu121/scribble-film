import cv2
import numpy as np

W, H = 1920, 1440


class Layers:
    def __init__(s, folder):
        s.L = {}
        for n in ["sky", "flecks", "hills", "ground"]:
            z = np.load(folder / f"{n}.npz")
            rgb = z["rgb"].astype(np.float32) / 255
            a = z["a"].astype(np.float32) / 255
            p = np.dstack([rgb * a[..., None], a])
            s.L[n] = (
                np.concatenate([p, p[:, : W + 8]], 1).astype(np.float16),
                p.shape[1],
            )

    def get(s, n, x, y):
        """layer window with its (x mod period) at frame left, layer top at frame y; sub-pixel"""
        A, P = s.L[n]
        x = x % P
        xi = int(np.floor(x))
        fx = x - xi
        yi = int(np.floor(-y))
        fy = -y - yi
        hh = A.shape[0]
        y0 = max(0, yi - 1)
        y1 = min(hh, yi + H + 3)
        out = np.zeros((H, W, 4), np.float32)
        if y1 <= y0:
            return out
        src = A[y0:y1, xi : xi + W + 2].astype(np.float32)
        M = np.float32([[1, 0, fx], [0, 1, yi + fy - y0]])
        return cv2.warpAffine(
            src,
            M,
            (W, H),
            flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP,
            borderMode=cv2.BORDER_CONSTANT,
            borderValue=0,
        )


def over(b, l):
    return b * (1 - l[..., 3:]) + l[..., :3]


def world(Ls, t01, gy):
    """t01 loop phase, gy = frame y of the ground layer's top"""
    P = {n: Ls.L[n][1] for n in Ls.L}
    d = gy - 260
    f = Ls.get("sky", t01 * P["sky"], -190 + 0.12 * d)[..., :3]
    f = over(f, Ls.get("flecks", t01 * P["flecks"] + FO, -60 + 0.28 * d))
    f = over(f, Ls.get("hills", t01 * P["hills"] + HX, 215 + 0.5 * d))
    f = over(f, Ls.get("ground", t01 * P["ground"], gy))
    return f


HX = 0
FO = 1540
