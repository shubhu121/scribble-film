# Night Run · worked example

From the working directory with `S` set as in SKILL.md, download the [prepared assets](https://github.com/shubhu121/scribble-film/releases/download/v1.0.0/night-run-assets.zip) and run:

```sh
curl -fL https://github.com/shubhu121/scribble-film/releases/download/v1.0.0/night-run-assets.zip -o night-run-assets.zip
unzip night-run-assets.zip
scene="$S/scripts/night_run/film.py"
python "$S/scripts/render.py" "$scene" keys --frames 0 210 288 447 580 748 959
python "$S/scripts/render.py" "$scene" picture.mp4
python "$S/scripts/audio.py" picture.mp4 night-run/mix.wav film.mp4
python "$S/scripts/check.py" film.mp4 sheet.jpg
```

The zip contains the prepared paint, ground height, texture masks and existing stereo mix. No generation is required. Start with frames: the full CPU render is 960 frames at 1920 × 1440 and can take many minutes. A re-encode is not a byte-identical copy of the release.

Follow a drawing through `scripts/night_run/`:

1. `poses.py` fits periodic landmarks to a traced horse stride and crane beat. The whale bends along an articulated spine. `draw.py` uses `Pad` to lay gestures across paired edges.
2. `film.py` places them along keyed arcs. The horse takes off at 2.86 s, opens into a crane by 4.05, dives at 6.98 and swims as a whale by 8.32. The breach from 12.36–13.78 brings the horse back. `morph` maps parts on different clocks. `footfalls` finds contacts from toes. `RESEED` changes just one held drawing.
3. `comp.py` moves four strips at different speeds and ties camera height to the ground. `film.py` adds brief masks, darkens edges, lays the ink and applies grain. Its custom `frame` preserves this specific finish. Start a new short with `study.py` instead of editing these 16-second tables.
