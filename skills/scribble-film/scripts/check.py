"""Contact sheet and seam diagnostics for an encoded loop."""

import argparse
import json
import re
import subprocess
from pathlib import Path

import cv2
import numpy as np


def probe(path):
    return json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(path)]
        )
    )["streams"]


def sound(path, seconds):
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-i",
        str(path),
        "-vn",
        "-ar",
        "48000",
        "-ac",
        "2",
        "-f",
        "f32le",
        "-",
    ]
    x = np.frombuffer(subprocess.check_output(cmd), "<f4").reshape(-1, 2)
    steps = np.abs(np.diff(x, axis=0))
    print(
        "audio samples/channel",
        len(x),
        "expected",
        round(seconds * 48000),
        "peak dBFS",
        round(20 * np.log10(max(1e-10, np.max(np.abs(x)))), 2),
        "clipped samples",
        int(np.sum(np.abs(x) >= 1)),
    )
    print(
        "audio join step %.6f, ordinary p99 %.6f"
        % (abs(x[0] - x[-1]).max(), np.percentile(steps, 99))
    )
    log = subprocess.run(
        [
            "ffmpeg",
            "-hide_banner",
            "-i",
            str(path),
            "-vn",
            "-af",
            "ebur128=peak=true",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        check=True,
        text=True,
    ).stderr
    print(
        " ".join(
            re.findall(
                r"(?:I|Peak):\s*[-\d.inf]+ (?:LUFS|dBFS)", log.split("Summary:")[-1]
            )
        )
    )


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source", type=Path)
    ap.add_argument("sheet", type=Path)
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--stop", type=int, help="exclusive frame number")
    ap.add_argument("--poses", type=Path, help="directory from render.py --poses for this cut")
    args = ap.parse_args()
    streams = probe(args.source)
    video = next(s for s in streams if s["codec_type"] == "video")
    count = int(video["nb_frames"])
    end = args.stop or count
    if not 0 <= args.start < end <= count:
        ap.error("Invalid range")
    boundaries = []
    if args.poses:
        starts = sorted(int(p.stem) for p in args.poses.glob("*.png") if p.stem.isdigit())
        if len(starts) < 2 or starts[0] != 0 or starts[-1] >= count:
            ap.error("Expected numbered PNGs from render.py --poses, starting at zero")
        boundaries = [n - 1 for n in starts[1:]]
    wanted = set(np.linspace(args.start, end - 1, min(20, end - args.start), dtype=int))
    cap = cv2.VideoCapture(str(args.source))
    samples = []
    diffs = []
    first = prev = None
    for i in range(count):
        ok, frame = cap.read()
        if not ok:
            raise ValueError(f"Decode failed at frame {i}")
        f = cv2.resize(
            frame,
            (320, round(320 * frame.shape[0] / frame.shape[1])),
            interpolation=cv2.INTER_AREA,
        )
        if not i:
            first = f
        else:
            diffs.append(cv2.absdiff(prev, f).mean())
        prev = f
        if i in wanted:
            samples.append(f.copy())
            for color, w in [((0, 0, 0), 3), ((255, 255, 255), 1)]:
                cv2.putText(
                    samples[-1],
                    str(i),
                    (7, 19),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    color,
                    w,
                )
    cap.release()
    while len(samples) % 5:
        samples.append(np.zeros_like(first))
    sheet = np.vstack(
        [np.hstack(samples[j : j + 5]) for j in range(0, len(samples), 5)]
    )
    if not cv2.imwrite(str(args.sheet), sheet):
        raise OSError(args.sheet)
    print(
        video["width"],
        "×",
        video["height"],
        video["avg_frame_rate"],
        "fps",
        count,
        "frames",
        video["duration"],
        "seconds",
    )
    print(
        "mean pixel change: join %.2f, ordinary median %.2f, p99 %.2f"
        % (cv2.absdiff(prev, first).mean(), np.median(diffs), np.percentile(diffs, 99))
    )
    if boundaries:
        steps = np.asarray(diffs)[boundaries]
        print(f"other drawing changes: median {np.median(steps):.2f}, p99 {np.percentile(steps,99):.2f}")
    if any(s["codec_type"] == "audio" for s in streams):
        sound(args.source, float(video["duration"]))
    else:
        print("silent")


if __name__ == "__main__":
    main()
