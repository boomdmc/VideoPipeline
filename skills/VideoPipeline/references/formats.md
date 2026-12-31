# File formats read by `scripts/gate.py`

Keep to these forms so the scripted gates can read the files. Run with both paths in full: `python "<skill folder>/scripts/gate.py" "<project>/work/<slug>"`.

| File | Form |
|------|------|
| `00_brief/brief.md` | Free text, plus lines `language: th` (or `en`, `zh`; default th), `runtime: 60` (seconds) and `format: 1920x1080@30`. `gate.py voice` checks `runtime` (total voice length within 15%), `gate.py scene` checks `format`. Brief lines no dialog asks come from the user's request, else `none`: `Approver: none` unless the request says otherwise; `Style proof stop: on` unless the user answered otherwise (`gate.py approvals` reads both). Over 180 s also `Chapter proof stop: on`. Also `platform: YouTube` (or `YouTube Shorts`, `TikTok`, `Reels`, ...) and `Script stop: on`. `gate.py brief` fails a runtime, format or language line it cannot read: the runtime is plain seconds (`600`). An optional `font:` line names a brand font (`gate.py preflight` then skips the default font). |
| `00_brief/choices.json` | One entry per stage 0 choice: `{"voice": {"value": "Google TTS", "from": "dialog"}}`. Keys: topic, audience, kpi, cta, language, engine, format, runtime, style, voice, sound, asset_source, run_mode, captions (`burn`, `sidecar` or `none`); also `style_proof_stop` or `chapter_proof_stop` when the user turns that stop off. `from` is `dialog`, `chat`, or `request` (then `words` quotes the user). `"legacy": true` marks an older folder being rechecked. Every gate run checks it. |
| `01_news/facts.md` | One row per fact: `F1 \| fact text \| https://source \| 2026-12-01`. Fifth column: owner sign-off, required when the source is `internal:<document>` (a company claim with no public page). A second source for a key fact is a repeated row with the same id. |
| `02_script/script.md` | One numbered line each: text, fact ids, then the emotion: `1. script text [F1,F2] {tense, slow}`. Lines run 1..N; 6 or more lines need at least 3 different emotions (first word). Over 180 s: 3 or more `## Title` chapter headings, every line under one. |
| `02_script/storyboard.json` | See below. |
| `00_brief/style.json`, `00_brief/characters.json`, `00_brief/character_sheet.png` | Style card, character sheet and its image. Fields in `references/look.md`. `characters.json` is needed only when a hero appears in two or more scenes. |
| `manifest.json` (long videos) | Beside the other records: `"chapter_proof": {"answer": "go on", "who": "user", "when": "2026-12-30"}`, with `06_scene/chapter_proof.mp4` (1080p or more). |
| `manifest.json` (3D builds) | `"preview_3d": {"answer": "go", "who": "user", "when": "2026-12-30 14:05"}`, with `06_scene/sample.mp4` (H19). |
| `manifest.json` `script_proof` | `{"answer": "go on", "who": "user", "when": "2026-12-30"}`; record it again, with date and time (`2026-12-30 14:05`), when facts or script change. |
| `04_voice/made_from.json`, `06_scene/made_from.json`, `00_brief/approved.json` | Written by `gate.py` to notice a clip, scene or approval left behind by a changed text. Do not edit. |
| `storyboard.json` `frame` | Every scene: `{"shot": "wide", "angle": "eye", "layout": "...", "light": "..."}`; `shot` is wide, medium, close or detail, never three alike in a row unless `repeat_reason` says why. Meaning: `references/composition.md`. |
| `handoff.md` | Free text, only in split-session mode: user decisions given in chat that no file holds, open spot-checks, next stage. |
| `06_scene/preview_NN.png` | One still per scene, same size as the delivered frame. Previews, scenes, `final.mp4` and the thumbnail are 1080p or more (short side 1080). |
| `03_reading/reading.md` | `NN: spoken text \| pause` per line, or `NN.P: phrase \| pause` per phrase. The pause is seconds of silence after it (like `0.6`). `#` lines and blank lines are ignored. Only the text before ` \| ` is checked, by the language rule in `references/language.md`. |
| `04_voice/durations.json` | Seconds per line: `{"01": 2.0, "02": 1.5}`. Clips are `line_NN.wav`; `voice_all.wav` is all of them joined in order. |
| `06_scene/scene_NN.mp4` | One per storyboard scene, numbered by scene `no` (whole numbers, each used once). The picture must keep moving: a still of 2 s or more fails. |
| `07_sound/cues.json` | See below. Audio files live beside it in `07_sound/`. |
| `licence.md` | Free text, but every sound file name must appear in it. |
| `07_sub/subs.srt` | Standard SRT. Max 2 lines per cue; display chars per line: th 44 (Thai vowel and tone marks not counted), en 42, zh 18 (taller than wide: see SKILL.md stage 7). Every line has a cue while it is spoken, and no cue runs past the voice. |
| `08_mix/final.mp4` | Loudness -14 LUFS (+-1), true peak under -1 dB. |
| `08_mix/stems/voice.wav`, `sfx.wav`, `music.wav`, `ambience.wav` | Pre-master stems, written after ducking, at the mix's gains (voice and sfx required), each as long as `final.mp4` (pad with silence). While speech plays, SFX loudness must be 10 dB or more under the voice, music and ambience 12 dB or more (0.4 s RMS windows). |
| `04_voice/asr.json` | `{"01": "transcript of line_01", ...}` from an ASR pass over every clip, any voice. `gate.py voice` checks extra or missing words at line ends. ASR model: Thai `biodatlab/whisper-th-small-combined`; English and Chinese any Whisper (`faster-whisper` or `openai-whisper`, model `small`). If none can be installed, write `{"_skipped": "reason"}`: the gate then passes the ASR part, and the final report must say line ends were not machine-checked. A line the check gets wrong (a name the ASR spells differently) may be listed in `"_confirmed": ["03"]`, only after the user has listened to it and accepted it. |

## storyboard.json

```json
{"scenes": [
  {"no": 1, "type": "wide", "hero": "who or what the shot is about", "lines": [1, 2],
   "visual": "camera and framing", "tone": "voice tone", "duration": 3.5, "sfx": "...",
   "acting": "leans in, points at the screen", "expression": "worried", "screen_text": [],
   "camera": "start, move, end, reason", "gimmick": "what the object does for which words", "location": "where", "events": [{"at": 0.4, "what": "lid bursts open"}],
   "subject": {"what": "what the line is about", "box": [0.15, 0.25, 0.7, 0.4]}, "host_box": [0.05, 0.6, 0.2, 0.2], "host_reason": "opening", "subject_exception": "",
   "layers": {"far": ["item", "..."], "mid": ["..."], "near": ["..."], "fx": ["..."]}}
]}
```

- 3D builds fill `camera`, `gimmick`, `location` and `events` in every scene (H12-H17, H19: `manifest.json` `preview_3d`). 2D builds leave them out.
- `type`: `normal`, `wide` (establishing or wide) or `closeup`.
- Minimums (far/mid/near/fx): normal 5/8/8/5, total 26; wide same layers, total 40; closeup 3/3/6/5. One entry per item, named specifically ("rusted shutter with graffiti", not "building"); scene code draws from this list.
- Every script line number appears in exactly one scene.
- `subject` is required in every scene. Boxes are fractions of the frame (0 to 1). For a comparison, process or group, one box around all of it. For a text card, chart, map or screen recording, that card, chart, map or screen is the subject.
- `host_box` is required when a presenter, narrator, host or recurring character is on screen and is not the subject.
- `host_reason` is required in every scene with a `host_box`: `opening`, `summary`, `teaching`, `about_host` or `presenter_format` (H2).
- `"subject_exception": "reason"` is optional: why this scene keeps its subject small or off centre on purpose (reveal, scale shot, style composition). It is listed in `qa_report.md`.
- `acting` is required. `expression` must be on the hero's sheet when `hero` equals a character `name`. `screen_text` is `[]` or `{"text", "role", "at", "for", "box": [x,y,w,h], "large", "reason"}` entries (roles and limits: `look.md`, H7) and must respect the style's `text_on_screen` rule (`references/look.md`).
- Other fields (visual, tone, duration, sfx) are free-form; the gate ignores them.

## cues.json

```json
{"sfx_gain": 0.6,
 "music":    [{"file": "bed_main.wav", "from_scene": 1, "to_scene": 4, "mood": "tense", "source": "generated in code", "loop": false}],
 "ambience": [{"scene": 2, "file": "street.wav", "source": "own recording"}],
 "sfx":      [{"scene": 3, "at": 1.2, "file": "door_slam.wav", "vol_db": -6, "source": "licensed library"}]}
```

- `sfx_gain` (optional, default 0.6) scales every sound effect: 0.6 means 40% lower amplitude. It must be above 0 and at most 1.
- Every scene must be covered by a music range or an ambience entry.
- `at` is seconds from the start of that scene and must fall inside the scene. `vol_db` is optional.
- Music shorter than its scenes fails unless `"loop": true`.
- Every entry needs `file` (in `07_sound/`) and `source`, and the file name must appear in `licence.md`.

## manifest.json (approvals and style proof)

`{"approvals": {"A": {"who": "name", "when": "2026-12-20"}, "B": {"who": "name", "when": "2026-12-21"}}, "style_proof": {"answer": "go on", "who": "user", "when": "2026-12-21"}}`. `gate.py approvals` needs approvals only when `brief.md` names an approver (an `Approver` line that is not none): A from stage 2, B once a second scene is rendered. It needs the style proof entry when scenes exist and the brief's `Style proof stop` is not off.

## 10_publish/

`publish.md` with `## Title`, `## Description` and `## Disclosure` sections (English headings whatever the video language; one line in Disclosure or Description says the voice is AI-generated; every link in Description carries `utm_` parameters), plus `thumbnail.png` (or .jpg, 1080p or more) and `subs.srt` (not with `captions: none`). `licence.md` at the work folder root names the voice on a line with the word `voice` and every file listed in `cues.json`. `09_qa/qa_report.md` has no FAIL line left. `gate.py publish` checks all of it.
