# Sound: background music, ambience, sound effects (stages 0, 7b, 8)

Read at stage 0 for the sound choice, at stage 7b to build the cues, and at stage 8 to mix. Sound is part of the picture's story: it carries mood, place and impact.

## The three layers

| Layer | What it is | Where it comes from in the plan |
|-------|-----------|----------------------------------|
| **Background music** | One instrumental bed per section, matching the storyboard tone. No lyrics under Thai narration. | Storyboard `tone` and `sfx` fields, brief tone |
| **Ambience** | The sound of the place, quiet and constant: street, office hum, wind, crowd. Keeps each scene alive. | Layer 1-2 items of the scene (far and mid) |
| **Sound effects (SFX)** | Short sounds on visible actions: door slam, impact, click, paper, engine. Each sits on something you can see. | Layer 3-4 items that move or make noise |

## Choosing the source (stage 0)

Ask with a choice dialog, once for music and ambience, once for SFX. Each option shows what it needs and whether commercial use is allowed.

| Source | Needs | Commercial use |
|--------|-------|----------------|
| **Generated in code** (synth, ffmpeg, or the chosen engine's own procedural audio) | Nothing | Yes. No third-party licence; you own the result. |
| **Your own or purchased files** | The files and their licence text | Depends on the licence. Log it. |
| **Free-library tracks** | Download each track | Depends on each track: some need credit, some forbid commercial use. Read every licence; never assume. |
| **AI music or sound generator** | An account, often an API key | Terms differ by service and plan, and free plans can be non-commercial. Confirm before use. |

Record in `brief.md`: source per layer and commercial status (OK, NOT OK, unconfirmed). If the video is for business and a chosen source is NOT OK or unconfirmed, stop and ask: switch, or knowingly accept the risk and record it. Keys follow the same rules as in `voice-choose.md`: environment variables only, never written to a file.

## Planning (stage 2b)

In `storyboard.json`, give each scene its music mood, its ambience, and the SFX its items make. Items the storyboard lists as moving (layer 3-4) are the first candidates for a sound.

## Building the cues (stage 7b)

Voice durations are known by now, so timing is fixed. Write `07_sound/cues.json` (fields in `formats.md`) and put every audio file in `07_sound/`.

- **Music:** one bed per section, starting and ending on scene boundaries, with a fade in and a fade out. Instrumental. Long enough for its scenes, or marked `loop`.
- **Ambience:** one per scene where the place has a sound. Keep it low enough that it is felt, not heard.
- **SFX:** `scene` plus `at` (seconds from the start of that scene). Place each on the visible action. Keep clear of the key word of a spoken line. Do not add a sound for every small movement; a few well-placed effects beat constant noise.
- **Licence:** every file gets a `source` and a line in `licence.md` naming the file, its source and its terms. Credit lines go into the stage 10 description.

`python scripts/gate.py work/<slug> sound` checks coverage, timing, files and licence entries. It cannot hear: mood fit and balance are judged by ear.

## Mixing (stage 8)

- The voice stays clearly on top. Duck the music and ambience under speech. Starting point, adjust by ear:

  ```
  ffmpeg -i voice.wav -i music.wav -filter_complex "[0]asplit=2[v1][v2];[1][v1]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[duck];[duck][v2]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5[out]" -map "[out]" mix.wav
  ```

- **SFX level:** mix every SFX at `sfx_gain` (default **0.6**: 40% lower in amplitude, about -4.4 dB, than the file as supplied) times its own `vol_db`. Lower it if the stem check below fails. Raise it only on purpose.
- **Stems:** before the final master, write `08_mix/stems/voice.wav`, `music.wav`, `ambience.wav` and `sfx.wav` at the same gains as in the mix. `gate.py mix` then checks that the SFX peak is at least 3 dB under the voice peak (a default). The voice must stay clearly on top.
- Place SFX at the cue times from `cues.json`.
- Final loudness -14 LUFS with true peak under -1 dB, checked by `gate.py mix`.
- Listen to the start and end of every scene cut: no clipped word endings, no sound that stops abruptly.
