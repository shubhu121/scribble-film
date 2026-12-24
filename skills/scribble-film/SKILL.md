---
name: scribble-film
description: Make an original seamless animated short like Night Run, with a scribbled subject transforming in motion over a travelling oil painting. Use for kinetic crayon loops, hand-drawn metamorphoses, or GMI Cloud paint and motion studies with a code-driven pen.
---

# Scribble film

Direct one unbroken shot. Code draws every mark; use GMI for paint and, when helpful, movement studies. Don't ask a video model for the finished scene.

1. **Pitch in verbs.** What does the subject do that makes the next form inevitable? Write a timed arc, including the way back. Pick one ink, two brief accents and a contrasting world. Default to 4:3, 60 fps. For an audio loop choose a multiple of 32 frames, e.g. 288 (4.8 s).
2. **Read [direction](references/direction.md) and [production](references/production.md)**. Sketch the two strongest poses and a halfway drawing first. Reject unreadable silhouettes at thumbnail size. Never show a motion plate.
3. **Before spending**, confirm permission and ceiling. Read [GMI and Capy](references/gmi.md); estimate each exact job and keep a ledger. Without access, work from authorised local materials or make a clearly labelled rough study.
4. **Build a new scene**, not a recolour. Start with `scripts/study.py` in a separate working directory. Draw each held gesture anew over continuously scrolling paint. Preview every pose and fix the weakest transition before final encoding.
5. **Finish** using [sound and review](references/review.md). Deliver MP4, poster or contact sheet, editable scene, spend and honest limits. Distinguish measurements from a watch or listen. Don't share access links to model outputs.

## Local setup

Use Python 3.12, FFmpeg/ffprobe with libx264. On minimal Ubuntu install `ffmpeg libegl1 libgl1` with apt after updating the package index. Run from this skill folder:

```sh
S="$PWD"
mkdir -p work && cd work
python3.12 -m venv .venv && . .venv/bin/activate
python -m pip install -r "$S/requirements.txt"
cp "$S/scripts/study.py" scene.py
python "$S/scripts/render.py" scene.py test.mp4
python "$S/scripts/check.py" test.mp4 sheet.jpg
```

Use an external work directory if the skill is read-only. `uv venv --python 3.12 .venv` and `uv pip install` also work. Only run trusted Python scenes. For the complete production, see [Night Run](references/night-run.md).
