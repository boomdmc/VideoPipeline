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
| **YouTube Audio Library** | The user downloads in YouTube Studio (sign-in needed) | Yes on YouTube, monetisation included; some tracks need credit. Use on other platforms: unconfirmed. |
| **Free-library tracks** | Download each track | Depends on each track (credit, or no commercial use). Read every licence. |
| **AI music or sound generator** | Account, often an API key | Differs by service and plan; free plans can be non-commercial. Confirm first. |

The dialog holds four options: when five remain, put the AI generator under Other and name it in the question.

**YouTube Audio Library** (https://studio.youtube.com, Audio library). Never sign in or download for the user. At 2b write `07_sound/wanted.md` (per cue: scene, mood, genre, length, search words), tell the user once, and keep going; the user saves the files into `07_sound/`. Stop at 7b only if files are still missing. In `licence.md` log each file's title, artist, licence type and, for Creative Commons tracks, the attribution text, which also goes into the stage 10 description. If the brief delivers anywhere but YouTube, the source is unconfirmed for that platform.

Record in `brief.md` the source per layer and status (OK, NOT OK, unconfirmed). For a business video with a NOT OK or unconfirmed source, stop and ask: switch, or knowingly accept the risk and record it. Keys: environment variables only (see `voice-choose.md`).

## Planning (2b) and cues (7b)

At 2b give each scene its music mood, ambience and the SFX its moving items make. At 7b voice durations are known, so write `07_sound/cues.json` (fields in `formats.md`) with every file in `07_sound/`.

- **Music:** one bed per section, starting and ending on scene boundaries, with fade in and out. Long enough, or `loop`.
- **Ambience:** one per scene where the place has a sound, felt rather than heard.
- **SFX:** `scene` plus `at` (seconds from scene start), on the visible action, clear of the key word of a spoken line. A few well-placed effects beat constant noise.
- **Licence:** every file has a `source` and a line in `licence.md` (file, source, terms). Credit lines go into the stage 10 description.

`gate.py sound` checks coverage, timing, files and licence entries. Mood fit and balance are judged by ear.

## Mixing (stage 8)

- Duck music and ambience under speech. Starting point, adjust by ear:

  ```
  ffmpeg -i voice.wav -i music.wav -filter_complex "[0]asplit=2[v1][v2];[1][v1]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[duck];[duck][v2]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5[out]" -map "[out]" mix.wav
  ```

- **Levels are by loudness, not peak.** A short SFX can peak under the voice and still sound as loud, and it masks words. While speech plays (0.4 s RMS windows), SFX must sit at least 10 dB under the voice, and music and ambience at least 12 dB (aim about 14: tested by ear, 4 dB under was far too loud and 17 dB too quiet). Measure the music level, never leave it unmeasured.
- **SFX gain:** `sfx_gain` times each cue's `vol_db` is only a start. Mix, run `gate.py mix`, and apply the "lower sfx by at least N dB" it prints (generated effects often need -15 dB or more beyond the default 0.6). Compute the change once from the gate's number and apply it; do not step up and down by ear. Sustained effects (risers, whooshes, scans, drones) hold noise for seconds and sound far louder than their peak shows: keep them short or take them lower than the clicks and hits.
- **Stems:** before the master write `08_mix/stems/voice.wav`, `sfx.wav`, and `music.wav` and `ambience.wav` if used, after ducking, at the mix's gains. `gate.py mix` fails without `voice.wav` and `sfx.wav`.
- Final -14 LUFS, true peak under -1 dB (`gate.py mix`). Listen to the start and end of every scene cut: no clipped word endings, no abrupt sound stops.
