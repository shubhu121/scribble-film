"""Render a trusted scene module, with a 60 Hz camera and held pen drawings."""

import argparse
import runpy
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

from compositor import holds, ink_over
from pen import render


def compose(scene, starts, review=False):
    width, height = scene["SIZE"]
    count = scene["FRAMES"]
    previous = None
    layer = None

    def frame(n):
        nonlocal previous, layer
        i = int(np.searchsorted(starts, n, side="right")) - 1
        if previous != i:
            phase = (starts[i] + starts[i + 1]) / (2 * count)
            rng = np.random.default_rng([scene.get("SEED", 2027), i])
            strokes = list(scene["draw"](phase, i, rng))
            if review:
                for stroke in strokes:
                    if stroke is None or stroke.slot == "fx":
                        continue
                    radius = np.asarray(stroke.w).reshape(-1, 1) / 2
                    if np.any(stroke.p - radius < 0) or np.any(
                        stroke.p + radius >= (width, height)
                    ):
                        print(
                            f"Check clipped ink at frame {n}, drawing {i}",
                            file=sys.stderr,
                        )
                        break
            layer = render(strokes, width, height, rng)
            previous = i
        f = ink_over(scene["paint"](n / count), layer)
        return (np.clip(f, 0, 1) * 255 + 0.5).astype(np.uint8)

    return frame


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scene", type=Path)
    parser.add_argument(
        "output", type=Path, help="MP4 file, or directory with --frames/--poses"
    )
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--frames", type=int, nargs="+")
    group.add_argument(
        "--poses", action="store_true", help="save the first frame of every hold"
    )
    parser.add_argument("--crf", type=int, default=16)
    args = parser.parse_args()
    cv2.setNumThreads(1)
    sys.path.insert(1, str(args.scene.resolve().parent))
    scene = runpy.run_path(str(args.scene))
    count = scene["FRAMES"]
    w, h = scene["SIZE"]
    starts = list(
        scene["STARTS"] if "STARTS" in scene else holds(count, scene.get("FAST", ()))
    )
    if not starts or starts[0] != 0 or starts[-1] >= count or any(np.diff(starts) <= 0):
        parser.error("STARTS must increase from zero to before FRAMES")
    frame = scene.get("frame") or compose(scene, starts + [count], args.poses)
    if args.frames or args.poses:
        args.output.mkdir(exist_ok=True, parents=True)
        for n in args.frames or starts:
            if not 0 <= n < count:
                parser.error(f"Frame {n} outside 0..{count - 1}")
            path = args.output / f"{n:05d}.png"
            if not cv2.imwrite(str(path), frame(n)[:, :, ::-1]):
                raise OSError(path)
        return
    args.output.parent.mkdir(exist_ok=True, parents=True)
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{w}x{h}",
        "-r",
        "60",
        "-i",
        "-",
        "-vf",
        "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
        "-colorspace",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-c:v",
        "libx264",
        "-crf",
        str(args.crf),
        "-movflags",
        "+faststart",
        str(args.output),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        for n in range(count):
            im = frame(n)
            if im.shape != (h, w, 3) or im.dtype != np.uint8:
                raise ValueError("frame() must produce H×W RGB uint8")
            proc.stdin.write(im.tobytes())
    if proc.returncode:
        raise subprocess.CalledProcessError(proc.returncode, cmd)


if __name__ == "__main__":
    main()
