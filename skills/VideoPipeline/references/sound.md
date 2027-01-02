# Sound: background music, ambience, sound effects (stages 0, 7b, 8)

Read at stage 0 (choice), 7b (cues) and 8 (mix). Sound carries mood, place and impact.

## Three layers

| Layer | What it is | Plan source |
|-------|-----------|-------------|
| **Music** | One instrumental bed per section, matching the storyboard tone. No lyrics under Thai narration. | Storyboard `tone` and `sfx`, brief tone |
| **Ambience** | Quiet, constant sound of the place (street, office hum, wind, crowd). | Far and mid items |
| **SFX** | Short sounds on visible actions (door slam, impact, click, paper, engine). | Near and fx items that move or make noise |

## Choosing the source (stage 0)

Ask after the style is picked (the style card can forbid a source), as one question for all three layers; split per layer only if the user asks. Each option shows what it needs and whether commercial use is allowed. Drop any source the style card forbids (cartoon-3d-short allows recorded SFX only, no synthesized).

| Source | Needs | Commercial use |
|--------|-------|----------------|
| **Generated in code** (synth, ffmpeg, the engine's procedural audio) | Nothing | Yes. No third-party licence. |
| **Own or purchased files** | Files and licence text | Depends on the licence. Log it. |
| **Free-library tracks** | Download each track | Depends on each track (credit, or no commercial use). Read every licence. |
| **AI music or sound generator** | Account, often an API key | Differs by service and plan; free plans can be non-commercial. Confirm first. |

Record in `brief.md` the source per layer and status (OK, NOT OK, unconfirmed). Music, ambience and SFX must be licensed for commercial use (H5): for a NOT OK or unconfirmed source, stop and ask the user for another source. Keys: environment variables only (see `voice-choose.md`).

### earshot (optional, counts as Generated in code)

[earshot](https://github.com/Leonxlnx/earshot) (MIT) renders SFX and ambience in code on the CPU, with no key. Use it only when the user picks Generated in code and the style card allows synthesized sound (not claude-shorts-skills or cartoon-3d-short). It does not make music: ask for a music source. Ask before installing; install only this reviewed commit, in its own venv, base package only:

```
python -m venv earshot-venv
earshot-venv/Scripts/python -m pip install "git+https://github.com/Leonxlnx/earshot@613c86743cc912c1dbbbf7a8c54ac472184b5b05"
```

(macOS and Linux: `earshot-venv/bin/python`.)

- **Only `earshot make`.** Never `earshot llm` (uploads audio to Google) or `earshot fit --forge` (runs a Python file). Do not use the skills and commands shipped in that repo. Unset `GEMINI_API_KEY` and `GOOGLE_API_KEY` for the run.
- **Name the design, not a description:** `earshot make --sound <id> -o x.wav --json --seed 0`; one-shots add `--lufs -16`, ambience adds `--dur <scene seconds>`. A free-text request always returns a file, even for nonsense: reject it when `summary` says "is a guess" or "makes no", or `not_in_sound` or `unknown` is not empty.
- **Ids that render** (`earshot sounds` lists the rest):
  - SFX: `whoosh/fast`, `whoosh/airy`, `rise/air`, `pass/air` (fly-in), `knife/chop`, `boom/deep`, `glass/cheers`, `cork/bottle`, `splash/plunge`, `door/opening`, `break/crate`, `drink/pour`, `success/rise`, `click/soft`, `error/knock`
  - Ambience: `rain/leaves`, `city/street`, `forest/morning`, `fire/camp`, `fridge/hum` (kitchen), `room_tone/quiet`
  - None found for parts assembling or water at a wooden dock: use another source.
- **Convert** (output is 24-bit stereo): `ffmpeg -i x.wav -ac 1 -ar 48000 -c:a pcm_s16le y.wav`.
- **Cues:** the summary gives `peak at`; set `at` to the action time minus it. Fade ambience in and out, and lower its file by what `gate.py mix` asks (ambience cues have no gain field).
- **Licence:** `source` in `cues.json` is `generated in code (earshot <id>, seed N)`. The `licence.md` line adds the commit and "free for commercial use, no credit (earshot README)"; for a design learned from a recording, add its CC0 entry from the package's `earshot/data/resyn/CREDITS.md`.
- The ids were chosen by name and render checks, not by ear. A listening model heard something else in `rise/air`, `knife/chop`, `boom/deep`, `break/crate`, `click/soft` and `city/street`: check these first. The user listens before delivery.

## Planning (2b) and cues (7b)

At 2b give each scene its music mood, ambience and the SFX its moving items make. At 7b voice durations are known, so write `07_sound/cues.json` (fields in `formats.md`) with every file in `07_sound/`.

- **Music:** one bed per section, starting and ending on scene boundaries, with fade in and out. Long enough, or `loop`.
- **Ambience:** one per scene where the place has a sound, felt rather than heard.
- **SFX:** `scene` plus `at` (seconds from scene start), on the visible action, clear of the key word of a spoken line. A few well-placed effects beat constant noise. 3D builds: H18 wins: one quiet cue per storyboard event; to clear a key word, move the event and its cue together.
- **Licence:** every file has a `source` and a line in `licence.md` (file, source, terms). Credit lines go into the stage 10 description.

`gate.py sound` checks coverage, timing, files and licence entries. Mood fit and balance are judged by ear.

## Mixing (stage 8)

- Duck music and ambience under speech. Starting point, adjust by ear:

  ```
  ffmpeg -i voice.wav -i music.wav -filter_complex "[0]asplit=2[v1][v2];[1][v1]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[duck];[duck][v2]amix=inputs=2:normalize=0[out]" -map "[out]" premix.wav
  python scripts/loudness.py premix.wav mix.wav
  ```

- **Levels are by loudness, not peak.** A short SFX can peak under the voice and still sound as loud, and it masks words. While speech plays (0.4 s RMS windows), SFX must sit at least 10 dB under the voice, and music and ambience at least 12 dB (aim about 14: tested by ear, 4 dB under was far too loud and 17 dB too quiet). Quiet words need more room than loud ones, so duck the bed and follow the gate's number. Measure the music level, never leave it unmeasured.
- **SFX gain:** `sfx_gain` times each cue's `vol_db` is only a start. Mix, run `gate.py mix`, and apply the "lower sfx by at least N dB" it prints (generated effects often need -15 dB or more beyond the default 0.6). Compute the change once from the gate's number and apply it; do not step up and down by ear. Sustained effects (risers, whooshes, scans, drones) hold noise for seconds and sound far louder than their peak shows: keep them short or take them lower than the clicks and hits.
- **Stems:** before the master write `08_mix/stems/voice.wav`, `sfx.wav`, and `music.wav` and `ambience.wav` if used, after ducking, at the mix's gains, each as long as `final.mp4` (pad with silence). `gate.py mix` fails without `voice.wav` and `sfx.wav`.
- Final -14 LUFS, true peak under -1 dB (`gate.py mix`). Encode the sound with `-c:a aac -b:a 192k` or higher: lower bitrates raise the peaks over the limit. Listen to the start and end of every scene cut: no clipped word endings, no abrupt sound stops.
