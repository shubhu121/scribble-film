# scribble-film

A coding agent skill for drawing a film one gesture at a time. A horse takes off, its mane opens into wings, and a crane dives through the surface as a humpback. The whale breaches and lands on four feet.

[![Night Run: a looping crayon drawing moving through a painted night](examples/night-run.webp)](https://github.com/shubhu121/scribble-film/releases/download/v1.0.0/night-run-share.mp4)

**Night Run** · 16 seconds · 4:3 · 60 fps

[Full film with sound · MP4](https://github.com/shubhu121/scribble-film/releases/download/v1.0.0/night-run-share.mp4) · [1920 × 1440 master and rebuild kit](https://github.com/shubhu121/scribble-film/releases/tag/v1.0.0)

Made with [Capy.ai](https://capy.ai) and [GMI Cloud](https://www.gmicloud.ai/) by [shubhu](https://github.com/shubhu121), a [Capy Ambassador](https://capy.ai/ambassadors) and [GMI Cloud Ambassador](https://www.gmicloud.ai/en/company/ambassador-program).

## Install

The whole skill lives in [skills/scribble-film](skills/scribble-film/SKILL.md). Run this in the project where you want to use it:

```sh
git clone https://github.com/shubhu121/scribble-film.git
mkdir -p .agents/skills
cp -R scribble-film/skills/scribble-film .agents/skills/
```

For Claude Code or Codex, use `~/.claude/skills/` or `~/.codex/skills/` as the destination instead. On Capy you can also copy the folder into a Drive scope under `skills/`. The skill works with agents that can read Markdown, write Python, run a shell and inspect images.

For new paintings or motion studies, connect [GMI Cloud MCP](https://mcp.gmicloud.ai/mcp) with OAuth ([setup and pricing](skills/scribble-film/references/gmi.md)). Then try:

> $scribble-film Make a 4.8-second loop. A paper kite folds into a diving ray, skims the waves and catches the wind again. Saffron ink over petrol-blue oils. Silent, 4:3. Show me the key poses and quote GMI before spending.

### Try the pen offline

From the same directory, with Python 3.12 and FFmpeg/ffprobe on PATH. On minimal Ubuntu, install `ffmpeg libegl1 libgl1` first.

```sh
S="$PWD/.agents/skills/scribble-film"
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r "$S/requirements.txt"
python "$S/scripts/render.py" "$S/scripts/study.py" study.mp4
python "$S/scripts/check.py" study.mp4 sheet.jpg
```

This is a short gesture test on a blank ground. To render the actual horse, crane and whale, follow the [Night Run rebuild](skills/scribble-film/references/night-run.md). It uses the prepared paint and mix, with no model calls.

## How it works

![Six drawings: gallop, leap, flight, dive, swim and breach](examples/stills.jpg)

1. **Trace the action.** Motion studies give joint positions and contact times. None of the generated video frames go into the picture. The horse's stride and crane's wingbeat come from plotted poses, the whale from a bending spine.
2. **Draw through the turn.** A simulated pen chases each path, overshoots, loops back and lifts. The mane starts becoming a wing before the hooves leave the drawing. [Direct a transformation](skills/scribble-film/references/direction.md).
3. **Run two clocks.** The pen redraws roughly ten times a second. The paint moves every frame. A single 11,264-pixel strip carries the landscape while sky, hills and gold flecks move at different speeds. [Write a scene](skills/scribble-film/references/production.md).
4. **Close the loop.** Cut the music on its own bars. Place effects on traced contacts. Check the encoded join, not just the timeline. [Sound and review](skills/scribble-film/references/review.md).

## A new scene: Sky Carp

[![A cream and vermilion carp rises out of blue water, becomes a kite and dives back in](examples/sky-carp.webp)](https://github.com/shubhu121/scribble-film/releases/download/v1.0.0/sky-carp.mp4)

The fish's eye becomes the kite's knot. Its fins pull into corners, and the tail keeps moving after the rest of the drawing has changed. A fresh agent made this silent **4.8-second** loop with the same pen and compositor, a [new scene module](examples/skycarp.py) and one $0.121 panorama. No video generation.

[Watch the 60 fps MP4](https://github.com/shubhu121/scribble-film/releases/download/v1.0.0/sky-carp.mp4) · [Download the scene and painting](https://github.com/shubhu121/scribble-film/releases/download/v1.0.0/sky-carp-assets.zip)

With the environment from the offline test:

```sh
unzip sky-carp-assets.zip -d carp
python "$S/scripts/render.py" carp/skycarp.py sky-carp.mp4
```

## Blind test: Fair Wind

[![A sailboat spreads butterfly wings above a turquoise sea](examples/fair-wind.webp)](https://github.com/shubhu121/scribble-film/releases/download/v1.0.0/fair-wind.mp4)

A second agent received only the skill folder. It turned two sails into wings and split the hull into the lower pair. When GMI declined the first request for insufficient balance, the agent painted sky, coast and sea locally. The result is a silent 4.8-second loop with 64 distinct drawings and **$0 in generation spend**.

[Watch Fair Wind](https://github.com/shubhu121/scribble-film/releases/download/v1.0.0/fair-wind.mp4) · [Scene and three painted layers](https://github.com/shubhu121/scribble-film/releases/download/v1.0.0/fair-wind-assets.zip) · [Read the scene](examples/fair_wind.py)

```sh
unzip fair-wind-assets.zip -d wind
python "$S/scripts/render.py" wind/scene.py fair-wind.mp4
```

## Cost and limits

The original production estimated **$7.10** in GMI jobs including rejected takes, not an invoice. A 4K panorama quoted at $0.121 on 24 December 2026. Model prices vary by settings; get a fresh estimate. Agent and machine costs are separate.

This isn't a one-prompt video generator. A new subject needs a new set of paths, timing and visual review. One crane upstroke is angular, and a few drawings near 13 seconds are hard to identify. Audio was measured, not auditioned. Some players pause between MP4 repeats.

[MIT](LICENSE) for the software and documentation. Media is supplied separately for viewing and study.
