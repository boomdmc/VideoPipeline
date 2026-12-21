---
name: "VideoPipeline"
description: Run or recheck a Thai news or marketing video pipeline (brief to publish), one gate per stage. Use for producing a video or auditing its flow.
---

# News Video Pipeline

Fixed order. Never skip a stage. Never advance until its gate passes.

## Stages

| # | Stage | Output | Gate (must pass) |
|---|-------|--------|------------------|
| 0 | Brief (บรีฟ) | `00_brief/brief.md` | Written: goal + one KPI, audience, CTA, runtime, aspect ratio, language, tone, approver, data class, licence plan, and five recorded choices, asked together up front: **voice** (`references/voice-choose.md`), **sound** (`references/sound.md`), **build method and style** (`references/build-method.md`), **asset source** (`references/look.md`), **run mode** (see Run mode). Voice, sound and asset source record their commercial-use status; never store a key. The chosen style becomes the **style card** `00_brief/style.json` (`references/look.md`). |
| 1 | Facts (ข่าว) | `01_news/facts.md` | Each fact has id, source URL, date. Internal claims also have an owner sign-off. Key facts have 2+ sources. |
| 2 | Script (บท) | `02_script/script.md` | Numbered lines, each cites fact id(s). No claim without an id. Fits runtime. **Approval A** (brand/legal) if the brief names an approver. |
| 2b | Storyboard (สตอรี่บอร์ด) | `02_script/storyboard.json` | One entry per scene: visual and camera, on-screen elements, hero, **every detail item (รายละเอียดประกอบฉาก) written out one by one in four layers**, script line no., voice tone, duration, SFX/music. Counts come from the lists, not from memory. Every script line is in exactly one scene. A scene below the minimums in "Scene detail" below fails this gate. This file is the single source of truth: scene code reads its items from it, so items are never written twice. Fields: `references/formats.md`. Rules: `references/scene-rules.md`. Each scene also has `acting`, `expression` and `screen_text`, and recurring characters get `00_brief/characters.json` (`references/look.md`). |
| 3 | Reading (คำอ่าน) | `03_reading/reading.md` | No digits, Latin letters or abbreviations. Numbers, years (พ.ศ.), %, acronyms, names written as Thai spoken form. Brand and product names follow the pronunciation list in the brief. |
| 4 | Voice (เสียง) | `04_voice/line_NN.wav` + `durations.json` | One clip per line, tone taken from the storyboard tone column (prompt or tag per provider). One voice for the whole video. 1-line test passes before the batch (checked by the user at a checkpoint, otherwise by ASR and `gate.py`). VoxCPM2: every clip ASR-checked for a swallowed first word. Other non-Google/ElevenLabs voices: phrases split and joined per the phrasing rule. Silence trimmed, 30-50 ms fade-out per clip. No clipping, no silence over 1.5 s, no click or breath at joins. Names and numbers spot-checked. Provider rules: `references/voice-phrasing.md` or `references/voxcpm2.md`, only the one that matches the chosen voice. |
| 5 | Map (แผนที่) | `05_map/*.png` | Only places named in the script. Thai labels match script spelling. |
| 6 | Scene (ฉาก) | `06_scene/scene_NN.mp4` | Every line has a scene. Scene length = voice length within 0.3 s, never shorter. Drawn with the engine chosen in the brief, to the style card, the storyboard and `references/scene-rules.md`. **Starts with the style proof** (`references/look.md`): character sheet image plus the busiest scene, `gate.py look`, shown to the user next to the style sample before the other scenes are drawn. Every scene's preview (`06_scene/preview_NN.png`) fully checked here, before full render (the one place craft, hero and detail are judged). **Approval B** (only when the brief names an approver): rough cut approved before full render. Same size, fps and encoder for all scenes, so they join with concat `-c copy`. |
| 7 | Sub (ซับ) | `07_sub/subs.srt` | Text from the script, not the reading text. Max 2 lines, about 42 chars each. No overlap. Timing matches voice. Sane Thai word breaks. |
| 7b | Sound (เสียงประกอบ) | `07_sound/cues.json` + audio files | Every scene has background music or ambience. Every SFX cue names a scene and a time inside it. Every file exists, covers its scenes (or loops), has a source, and is listed in `licence.md`. Music mood matches the storyboard tone. Rules: `references/sound.md`. |
| 8 | Mix (มิกซ์) | `08_mix/final.mp4` | Voice + ducked music + ambience + SFX from stage 7b. Voice stays clearly on top: SFX at `sfx_gain` 0.6 and, from the stems, at least 3 dB under the voice peak. -14 LUFS (ffmpeg loudnorm), true peak under -1 dB. No clipping. |
| 9 | QA | `09_qa/qa_report.md` | Checklist below. |
| 10 | Publish | `10_publish/publish.md` | Title, description, thumbnail, SRT, UTM links, AI-voice disclosure, licence log complete. |

## Scripted gates (run these, do not read logs)

`python scripts/gate.py work/<slug> [stage ...]` (path relative to this skill's folder) checks stages 1, 2, 2b, 3, 4, 6, 7, 7b and 8, plus `look` (style card, characters, previews), and prints one PASS or FAIL line per stage. Read only the FAIL lines.

- **It measures:** fact ids, URLs and dates; script citations; scene-detail counts and line coverage; digits and Latin letters in reading; voice clipping, silence and duration; scene length against voice and one shared format; subtitle length and overlap; sound cues (coverage, timing, files, licence entries); loudness and true peak; style card and character sheet fields; per scene `acting`, `expression` and on-screen text against the style's text rule; each preview's palette, text contrast and empty areas.
- **It cannot judge:** name pronunciation, joins between clips, Thai word breaks, tone, picture quality, music mood and sound balance, and whether the drawing looks like the chosen style (the style proof, by eye). Check those by hand.
- A stage passes only when `gate.py` passes **and** its manual items are checked. File formats: `references/formats.md`.

## Scene detail (non-negotiable, always on, never traded for tokens)

Every scene is packed with scene elements (ประกอบฉาก) so the picture is rich and cinematic, never bare. Plan and list every item at 2b, draw every item at 6. When in doubt, add more. Token savings come from elsewhere, never from fewer scene details.

| Layer | Minimum items per scene |
|-------|-------------------------|
| 1 Far (sky, skyline, light, distant crowd) | 5 |
| 2 Mid (buildings, vehicles, signs, background people) | 8 |
| 3 Near (the action plus props that belong to the place) | 8 |
| 4 Foreground and effects (dust, smoke, sparks, light shafts) | 5 |

Total at least 26 per scene; establishing and wide scenes at least 40. Close-ups may drop layers 1-2 to 3 each. At least 3 moving items per scene. No flat empty area over 1/8 of the frame. Every item drawn with real parts, shading and wear, and every hero drawn to the hero rule. Details, counts and checks: `references/scene-rules.md`.

## Run mode (one round of questions, then no stops)

Ask every choice at stage 0 together, in as few dialogs as possible: voice and its details, sound, build method and style, asset source, run mode. For VoxCPM2, also render the A/B/C candidate clips here (one generic Thai sentence), so the voice is locked before the long run.

- **Run to the end (default):** after stage 0, run stages 1-10 with no questions. Stop only for a gate that still fails after two fixes, a commercial-use or licence block, a missing key or tool, or a planned stop. Judgement calls the user would have made (VoxCPM2 line check, name pronunciation, mood fit) are settled by `gate.py` and ASR, and listed under "Please spot-check" in the final report with file names.
- **Pause at checkpoints:** the user names steps to hear or see (voice test, storyboard, rough cut). Ask only there.
- **Planned stops:** the style proof at the start of stage 6 (on by default; the user can switch it off at stage 0), and approvals A and B, which exist only when the brief names an approver because a person must sign off.

Shell habits that keep permission prompts rare (they also avoid tripping destructive-command guards):
- Work only inside `work/<slug>/`, with relative paths. Never `cd` elsewhere or touch files outside it.
- Edit files with the Edit and Write tools, not shell heredocs.
- Run repeatable work through fixed commands (`scripts/gate.py`, the engine's render command).
- Never delete. Re-render by overwriting (`ffmpeg -y`) or writing a new file name; never `rm`, and never delete through a variable.
- One command per step; no chained `cd ... && ...`.
- Permission prompts and hooks belong to the user's own setup. The skill never changes them (README: "Running without constant approvals").

## Setup

- Work dir `work/<slug>/` with the stage folders above, plus `manifest.json` (per stage: `status` todo/done/failed, `gate_checked_at`, one-line note, approvals with who/when).
- Thai text in graphics and subs: Sarabun unless the brief names a brand font.
- Voice comes from an external TTS chosen in the brief. Choose it at stage 0 with `references/voice-choose.md`. API keys come from environment variables and are never written to any file.
- Test one sentence with the chosen voice before the batch.
- `licence.md`: every image, music track, sound effect and voice, with commercial-use status and expiry. Confidential facts never go to an external service the contract does not cover.
- Render once per request. Fix one scene by re-rendering only that scene (and the next if it holds a crossfade).

## Mode A: Run

1. Read the manifest. Find the first stage not done.
2. Do it. Run its gate. Write the result to the manifest.
3. Gate fails: fix inside the stage, rerun the gate. Never advance on a fail.
4. Gate passes: next stage. Repeat to stage 10.

## Mode B: Recheck an existing video

1. List which stage folders exist and which are empty.
2. Run `scripts/gate.py` for stages 1 up (cheap), then the manual items. Ignore old manifest status.
3. Report: stage, pass/fail, one-line reason, file.
4. The earliest fail is the root. Everything after it is stale. Fix the root, rerun only what follows.
5. Detail added to a finished video: update the storyboard first, redraw only affected scenes, rerun 7-9 only if timing changed.

## Stage 9 QA checklist

Run `scripts/gate.py` first. Then view contact sheets, not single frames: `python scripts/gate.py sheet work/<slug>/08_mix/final.mp4 work/<slug>/09_qa/sheets` (9 frames per image, one frame every 2 s). Scene craft, hero and detail were fully checked at stage 6, so here compare the final against the approved previews and open a full-size crop only where a sheet looks different or wrong. Write `qa_report.md`: pass/fail per item, plus the loop-back stage for each fail.

- **Text:** no overlap or collision, no cut-off Thai tone marks, subs do not cover map labels or key visuals.
- **Style:** the sheets look like the style sample and card (line, texture, palette, characters drawn the same in every scene), not like generic vector art.
- **Facts:** every number, name, date matches `facts.md`.
- **Sync:** sample 5 points; sub text shows while the voice says it.
- **Audio:** no pop or clipping, voice clear over music and effects, effects land on the visible action, names pronounced right, no sound at line ends, no cut-off word endings at scene cuts.
- **Runtime** within target. **Tone** of each line matches its storyboard tone and picture.
- **Scenes** (per `references/scene-rules.md`): item counts come from `gate.py` (every scene); the sheets cover every scene for empty areas, crowding and changes since the approved previews.
- **Licence** check done for images, music, voice, and approvals recorded.

## Loop-back rule

Name the earliest stage that caused the fail, then redo from there. Never patch only `final.mp4`.

- Wrong pronunciation: stage 3, then 4, 6, 7, 7b, 8, 9 (voice length changes scene and cue timing).
- Wrong fact: stage 1, then everything.
- Wrong mood, missing or too-loud sound: stage 7b, then 8, 9.
- Thin or weak scenes: stage 2b (list) or 6 (draw), then 9.
- Looks off the style, or a character drawn differently: stage 0 (style card) or 2b (character sheet), then 6, 9.

## Token economy

- Read a reference file only when you reach the stage that needs it, and only once per video: it stays in context. Voice files: read only the one matching the chosen voice.
- Reading candidate engine repos is the biggest text cost. Give it to one subagent per engine that returns at most 10 lines (style names, preview link, file link, fit). Never paste whole READMEs into the main context.
- Stage files are tables or bullets, not prose. Manifest notes are one line.
- Keep large output (ffmpeg, scrape, ASR logs) in files; read only the tail or summary.
- Images cost the most. Scan with contact sheets at reduced size; open full-size only for hero crops and for anything a sheet or script flags. Put several small crops on one sheet.
- Run `scripts/gate.py` instead of reading files or logs to check a stage.
- Give each stage subagent a brief that says "reply in 10 lines or fewer".
- Do not re-read files you just wrote. Do not recap between stages.
- After a fix, rerun only the failed stage's gate and the stages after it.

## Done means

Stage 9 report has zero open fails, `final.mp4` is delivered, and the stage 10 checklist is complete. Give a one-line summary of what shipped and any known limits.
