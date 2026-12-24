# A scene without a new renderer

Copy `scripts/study.py` and replace its two functions. The study is a pen test on a flat ground, not a finished film. Run the copy with `render.py` so imports resolve. Put assets beside the scene and resolve them relative to `__file__`, not the caller's directory. Keep the skill unchanged.

- `SIZE=(1280,960)` or any even width and height. `FRAMES=288` at fixed 60 fps. `FAST=[(.28,.45),(.76,.91)]` marks optional **phase** intervals with shorter holds. Otherwise the renderer varies 4–7 frame holds deterministically. `STARTS` can override this with sorted frame numbers starting at zero, excluding the end.
- `draw(phase,i,rng)` gets the midpoint of the hold as a fraction of the whole loop, drawing index and seeded NumPy generator. Return a list of strokes, not pixels. Each `ink(rng,path,w=6,col=(255,98,32))` takes an N×2 path in pixel x,y (down positive), width in pixels and RGB 0–255. Use `strokes.extend(lift(rng,stroke,prob=.45,gap=(14,42)))` for occasional breaks. Vary `speed` and `loose` around 1; reduce both for a small face, increase for a tail. `wob` is in pixels. Try 3–6 px at 960 wide; inspect after downsampling. Tiny paths can return `None`. `SEED` changes all drawings; to fix one, replace `rng` only for that index.
- `paint(phase)` is evaluated every video frame; return H×W×3 float32 **RGB 0–1**, not OpenCV BGR. A `Panorama` wraps an 8-bit RGB(A) image. Example for opaque sky and a separately matted ridge:

```py
from pathlib import Path
from compositor import Panorama, over
assets = Path(__file__).resolve().parent
sky = Panorama(assets / "sky.png", SIZE[1], width=2200)
ridge = Panorama(assets / "ridge.png", SIZE[1], width=4000)
def paint(phase):
    base = sky.window(phase, SIZE)[:, :, :3]
    return over(base, ridge.window(phase + .12, SIZE, y=60))
```

For one opaque painting use only `base`, with enough width to preserve the landscape. If keying a pure black sky, build a matte from the **first sustained** light pixels in each column, smooth the horizon and feather it vertically. Don't punch holes through dark water. Save straight-alpha RGBA; `Panorama` premultiplies it. Window coordinates wrap; `y` places the top. A layer scrolls `(width - overlap_pixels) / FRAMES` px per frame, not the original width. Use shorter strips for slower distant paint, not fractional trips that jump at the cut. Near ground should move about as far as a planted foot travels backwards. If a short film flies past, crop the journey or use fewer landmarks.

```sh
python "$S/scripts/render.py" scene.py keys --frames 0 85 110 170 235 287
python "$S/scripts/render.py" scene.py poses --poses
python "$S/scripts/render.py" scene.py picture.mp4
python "$S/scripts/check.py" picture.mp4 review.jpg --poses poses
```

These indices assume 288 frames. For a paged review of every hold: `ffmpeg -pattern_type glob -i 'poses/*.png' -vf 'scale=300:-2,tile=5x4' page-%02d.jpg`. Use an empty poses directory each time. With `draw`, `--poses` also warns when ink reaches beyond the frame. Check tails, tips and loose ribbons after overshoot, not just the control points. Give intentional flying debris `ink(..., slot="fx")` to exclude it from the warning. See `scripts/night_run/film.py` for a scene implementing the optional `frame(n)` override (final RGB uint8) for custom finishing; inspect its margins manually.

The checker uses the numbered PNGs to compare the join to other **drawing changes**, not just frames where the ink stands still. Don't reuse a poses folder from another timing pass.

### Offline paint

If paint generation is unavailable, make a local gouache study. Start with a warm gradient sky, a torn horizon on transparent film and a contrasting strip of water. Lay overlapping horizontal dabs in broad masses, then add a few thin, bright bristles. Paint **once**, not every frame. This small example makes an opaque sea strip; adjust the palette and stroke scale for each layer:

```py
import cv2
import numpy as np
rng = np.random.default_rng(17)
sea = np.full((337, 3400, 3), (20, 79, 110), np.uint8)
for width, count in [(112, 1700), (44, 4200), (16, 2900)]:
    for _ in range(count):
        x, y = rng.integers([0, 0], [3400, 337])
        color = rng.choice([(24,99,136), (31,155,165), (21,74,116), (251,209,136)],
                           p=[.35,.25,.35,.05]).tolist()
        cv2.ellipse(sea, (int(x),int(y)), (width, max(1,width//12)),
                    rng.uniform(-9,3), 0, 360, color, -1, cv2.LINE_AA)
cv2.imwrite("sea.png", sea[:, :, ::-1])
```
