# Production desk

## Running on Capy

Put this folder in `.agents/skills/scribble-film/` at your project root, or under `skills/` in the appropriate Drive scope ([skills](https://docs.capy.ai/skills)). In [Settings → MCP & plugins](https://capy.ai/settings/mcp) add the GMI Cloud [MCP server](https://docs.capy.ai/integrations/mcp) for that project: Streamable HTTP `https://mcp.gmicloud.ai/mcp`, key `gmicloud`, sign in via OAuth. Verify with a read-only model lookup. Never put a token in the scene.

Start a thread on a Linux [cloud machine](https://docs.capy.ai/machines) with room for float image buffers (8 GB or more recommended). Invoke `$scribble-film` with the brief, deadline, budget, and output format. For a series, ask a [Captain](https://docs.capy.ai/captains) to keep the palette and total budget, direct one crew thread to make the film, then review its sheets. Give only one thread permission to submit jobs. On another agent, use the same folder, a compatible MCP client and the same server; tool prefixes may differ. Python scripts are local and never submit jobs.

## Quote → submit → verify

1. `gmicloud.searchModels` and `getModel`: check availability, allowed input types, resolution, duration, exact key names and discount. `getAccountSummary` is a snapshot, not a spend guard.
2. Prepare `{model_id, prompt, parameters}`. `estimateGeneration` with exactly these values before **each** `submitGeneration`. Quote `price_usd` at list price, check the note (does it already cover duration?), reserve the full cost against the cap. Include failed or ambiguous attempts until reconciled. Stop before exceeding approval. Never multiply an already duration-adjusted estimate.
3. Submit once. Use `getGeneration` to inspect state; don't retry a slow submission. On `submit_ambiguous`, use `listGenerations` and match model, exact prompt, time and parameters to your private ledger. Check the output visually too. Never assume the newest job is yours or reuse an unverified result. If ownership is unclear, stop and reconcile.
4. On “balance too low”, stop paid work even if credit shows. Check billing and permissions, continue locally if possible. Report list-price total separately from any change in a shared balance. Keep prompts, settings, local filenames and quotes, not signed URLs or service identifiers, in public materials.

Some MCP clients return an object. Others return **lines of text**: a media URL followed by JSON, or the same JSON twice. Don't print the raw response or submit again because parsing failed. For text, split into lines, parse only complete JSON objects, and deduplicate identical results. When collecting a known job, match its request ID and model before using the media field. A bare URL isn't proof of ownership.

## Night Run notes · USD, 24 December 2026

| Model | Work | List estimate |
|---|---|---:|
| `gemini-nano-banana-3` | 4K oil layers, edits, marks | $0.121/image |
| `dreamina-seedance-2-6-261215` | horse and crane motion studies; hoof recording | $1.2204/5 s |
| `seedance-2-0-260128` | humpback motion study; wing/water recording | $0.76/5 s |
| `minimax-music-3.0` | one instrumental take, WAV, `sample_rate: "44100"` | $0.15/take |

Video quotes above are for `{"duration":5,"resolution":"720p","ratio":"16:9","generate_audio":false}`. The three original plates each ran about 6 seconds at 1280 × 720, 24 fps. The recording jobs used audio on, 5 and 8 seconds respectively. The historical production tally was ~$7.10 including rejects: $4.15 and $1.33 for 17 and 19 seconds of video, $1.33 for 11 paint jobs, $0.14 for two unused `gpt-image-2.6-sunburst-generate` tests, $0.15 for music. The older Seedance tally used the $0.07/s base rate; the parameter-specific quote differs. Don't treat this tally as a bill or budget guarantee.

## Paint one journey

Use `gemini-nano-banana-3` and `parameters: {"image_size":"4K","aspect_ratio":"8:1"}`. Night Run got 11,264 × 1,408. Describe one continuous painting, not separate frames. Adapt the following to the new action, choosing a quiet middle value behind the ink:

> Seen flat-on as a high-resolution scan of a real canvas. Thick impasto oil paint, heavy palette-knife slabs, long horizontal bristle strokes, ridges of paint catching light, canvas weave showing through scraped places. A very wide panoramic strip, a cross-section of one continuous journey at night, read from left to right: first open fields of bottle-green and near-black grass with plum furrows and torn seams of glowing ember orange; then the land swells up into a dark ridge with an old-gold lit crest; then it falls away as a steep broken slope to a shore; then, for the whole middle-right third, the open sea seen as a cutaway, with a line of wave crests in ember and old gold on top and very deep ultramarine-black and bottle-green water filling everything below, with faint drifting strokes of cobalt light; then a shore of ochre and ember; then the same bottle-green and plum fields again. The colour of the far left and far right match. Everything above the land and wave line is flat pure black, about the top quarter. Dark, low key, rich, sensuous. No animals, no people, no buildings, no trees, no boats, no moon, no text, no frame, no canvas edges, no signature.

For a single opaque strip, replace the black instruction with an unbroken sky. For parallax, get a separate 21:9 sky and a dark ridge on black, then sparse wind-torn gold leaf on black at 8:1. A 3:2 sheet of six isolated white bristle/spatter marks on black gives texture masks.

When only a section fails, reuse the approved painting as model input (`uploadMedia` for a local file; check `getModel` for `image` format). “Keep the same horizon, cliff, ridge, brushwork, colour and fields at both ends. Change only the middle-right sea: deep water all the way down, no beach or sand.” Compare a reduced strip and the unchanged ends before accepting. A subtle horizon jump is more expensive to fix after animation.
