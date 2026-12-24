"""Edit authorised recordings and mux a packet-aligned AAC loop."""

import argparse
import json
import subprocess
import tempfile
from fractions import Fraction
from pathlib import Path

import numpy as np

from check import probe

RATE = 48000


def read(path):
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-i",
        str(path),
        "-vn",
        "-ar",
        str(RATE),
        "-ac",
        "2",
        "-f",
        "f32le",
        "-",
    ]
    return np.frombuffer(subprocess.check_output(cmd), "<f4").reshape(-1, 2)


def mix(source, length):
    if source.suffix.lower() != ".json":
        data = read(source)
        if len(data) != length:
            raise ValueError(f"Expected {length} samples per channel, got {len(data)}")
        return data
    out = np.zeros((length, 2), "<f4")
    for cut in json.loads(source.read_text()):
        data = read(source.parent / cut["file"])
        a = round(cut.get("start", 0) * RATE)
        b = round(cut["end"] * RATE) if "end" in cut else len(data)
        if not 0 <= a < b <= len(data):
            raise ValueError(f"Source range outside {cut['file']}")
        clip = data[a:b] * 10 ** (cut.get("gain_db", 0) / 20)
        fade = min(round(cut.get("fade", 0) * RATE), len(clip) // 2)
        if fade > 0:
            ramp = np.linspace(0, 1, fade)[:, None]
            clip[:fade] *= ramp
            clip[-fade:] *= ramp[::-1]
        indices = (round(cut["at"] * RATE) + np.arange(len(clip))) % length
        np.add.at(out, indices, clip)
    return out


def packets(data):
    i = 0
    while i < len(data):
        if len(data) - i < 7 or data[i] != 255 or data[i + 1] & 240 != 240:
            raise ValueError("Invalid ADTS header")
        n = ((data[i + 3] & 3) << 11) | (data[i + 4] << 3) | (data[i + 5] >> 5)
        if n < 7 or i + n > len(data):
            raise ValueError("Invalid AAC packet length")
        yield data[i : i + n]
        i += n


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("picture", type=Path)
    ap.add_argument("source", type=Path)
    ap.add_argument("output", type=Path)
    args = ap.parse_args()
    v = next(s for s in probe(args.picture) if s["codec_type"] == "video")
    exact = Fraction(v["duration_ts"]) * Fraction(v["time_base"]) * RATE
    if exact % 1024:
        ap.error("Choose a multiple of 32 frames at 60 fps for exact AAC alignment")
    length = int(exact)
    k = length // 1024
    data = mix(args.source, length)
    if not np.isfinite(data).all() or np.abs(data).max() >= 1:
        ap.error("Nonfinite or clipped mix; reduce source levels")
    encoded = subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-f",
            "f32le",
            "-ar",
            str(RATE),
            "-ac",
            "2",
            "-i",
            "-",
            "-c:a",
            "aac",
            "-b:a",
            "320k",
            "-f",
            "adts",
            "-",
        ],
        input=data.astype("<f4").tobytes() * 3,
        stdout=subprocess.PIPE,
        check=True,
    ).stdout
    frames = list(packets(encoded))
    if len(frames) != 3 * k + 1:
        ap.error("Unexpected AAC priming; check FFmpeg encoder")
    with tempfile.TemporaryDirectory() as tmp:
        middle = Path(tmp) / "middle.aac"
        middle.write_bytes(b"".join(frames[k : 2 * k + 1]))
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-i",
                str(args.picture),
                "-itsoffset",
                str(-1024 / RATE),
                "-i",
                str(middle),
                "-map",
                "0:v:0",
                "-map",
                "1:a:0",
                "-c",
                "copy",
                "-avoid_negative_ts",
                "disabled",
                "-movflags",
                "+faststart",
                str(args.output),
            ],
            check=True,
        )


if __name__ == "__main__":
    main()
