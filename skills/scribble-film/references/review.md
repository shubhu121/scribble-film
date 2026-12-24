# Finish and review

## Sound, when requested

Use authorised recordings. Mark real downbeats in the waveform, not the BPM in a prompt. Choose a whole number of compatible bars, cut just before the attacks and line up the outgoing bar with the next downbeat. Match ambience and crossfade tails into the head without doubling the attack. Fit to the exact picture duration before encoding. On a separate track put hoof attacks at the first planted drawing, wing rush in the downstroke and splash transients at water contact. Account for leading silence inside a sample. Leave room for the largest hit. Measure decoded audio, not just the mix.

`audio.py` takes an existing stereo mix or a JSON list of edits, not a music generator. Times in seconds; paths relative to the JSON. `at` is the time the clip starts, `start` and `end` delimit the source. `gain_db` and `fade` (edge fade in seconds) are optional. An edit past the picture end wraps to the head. For a continuous score use pre-roll and post-roll around the seam and check that the overlaps sum naturally.

```json
[
  {"file":"bars.wav","at":0,"start":1.1,"end":5.9,"gain_db":-4},
  {"file":"water.wav","at":2.06,"start":0.12,"end":0.93,"fade":0.006}
]
```

```sh
python "$S/scripts/audio.py" picture.mp4 edits.json film.mp4
python "$S/scripts/check.py" film.mp4 sheet.jpg
```

AAC-LC uses 1,024 samples per packet. At 48 kHz and 60 fps that's 800 samples per video frame. Choose a multiple of 32 video frames so both boundaries align. Encode the completed loop three times continuously, then keep the middle pass with its preceding priming packet, offset by −1024/48000 s. This gives the encoder real neighbours, unlike encoding silence on both ends. It cannot fix a musical discontinuity or a player that pauses on replay.

## Look for faults

1. Count frames, check duration and 60 fps. Review **every** held drawing (`--poses`), transitions in sequence and large stills of extremes. `check.py` samples 20 frames; use `--start 75 --stop 135` for a closer look. If a form is lost for multiple drawings, overlap the landmarks longer or delay one part. If a foot skates, compare its backward speed with the scrolling ground. If it buzzes, hold the entire ink layer including tooth.
2. Inspect the last two and first two drawings and play three repeats at speed. Compare the reported join pixel change with ordinary changes. A hold boundary can exceed the median legitimately; check the ground separately against nearby frames. A vertical stripe calls for matching edge tone and height before wrapping. A pause suggests a duplicate end pose. Noise shouldn't shimmer like a second animation.
3. Check decoded sample count, peak and integrated loudness. Night Run measured about −15.7 LUFS, −1.9 dBFS sample peak, no clips. A join step above ordinary p99 merits a listen and waveform check. Aim for contacts within about 30 ms. Listen for doubled hits, pumping and a click at the join, including on speakers. Say if you could only measure it.
4. Watch the encoded file, not just the source. Check the small share copy for muddy lines and crushed shadows. Deliver the best cut, disclose unfixed weak poses, and keep the working assets separate from the export.
