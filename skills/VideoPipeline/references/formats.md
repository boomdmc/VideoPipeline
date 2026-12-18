# File formats read by `scripts/gate.py`

Keep to these forms so the scripted gates can read the files. Run from the skill folder: `python scripts/gate.py work/<slug>`.

| File | Form |
|------|------|
| `01_news/facts.md` | One row per fact: `F1 \| fact text \| https://source \| 2026-12-01`. Optional fifth column: owner sign-off. |
| `02_script/script.md` | One numbered line each, ending with fact ids: `1. script text [F1,F2]`. Lines run 1..N. |
| `02_script/storyboard.json` | See below. |
| `03_reading/reading.md` | `NN: spoken text \| pause` per line, or `NN.P: phrase \| pause` per phrase. `#` lines and blank lines are ignored. Only the text before ` \| ` is checked. |
| `04_voice/durations.json` | Seconds per line: `{"01": 2.0, "02": 1.5}`. Clips are `line_NN.wav`. |
| `06_scene/scene_NN.mp4` | One per storyboard scene, numbered by scene `no`. |
| `07_sub/subs.srt` | Standard SRT. Max 2 lines per cue, 44 display chars per line (Thai vowel and tone marks are not counted). |
| `08_mix/final.mp4` | Loudness -14 LUFS (+-1), true peak under -1 dB. |

## storyboard.json

```json
{"scenes": [
  {"no": 1, "type": "wide", "hero": "who or what the shot is about", "lines": [1, 2],
   "visual": "camera and framing", "tone": "voice tone", "duration": 3.5, "sfx": "...",
   "layers": {"far": ["item", "..."], "mid": ["..."], "near": ["..."], "fx": ["..."]}}
]}
```

- `type`: `normal`, `wide` (establishing or wide) or `closeup`.
- Minimums checked: normal 5/8/8/5 items (far/mid/near/fx), total 26; wide the same layers, total 40; closeup 3/3/6/5.
- One entry per item, named specifically ("rusted shutter with graffiti", not "building"). The scene code draws from this list.
- Every script line number appears in exactly one scene.
- Extra fields (visual, tone, duration, sfx, on-screen text) are free-form; the gate ignores them.
