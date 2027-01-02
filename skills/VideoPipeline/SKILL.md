---
name: "VideoPipeline"
description: Run or recheck a news or marketing video pipeline in English, Thai or Chinese (brief to publish), one gate per stage. Use for producing a video or auditing its flow.
---

# News Video Pipeline

Read this file to the end before doing anything (some agents preload only its first part). Not running in Claude (Codex, Antigravity, other)? Read `references/other-agents.md` first.

Fixed order. Never skip a stage (stage 5 only when the script names no places). Never advance until its gate passes.

**Highest rule: the best possible result.** Token economy never overrides quality, scene detail or any check; when they conflict, quality wins.

**House standard:** read `references/house-standard.md` at stage 0, before the first question. It applies to every video without being asked, and stage 9 checks every rule in it. H6 applies each time anything is shown to the user, so check the other rules on it before sending. A house rule overrides an engine's or style's own rule.

## Stages

| # | Stage | Output | Gate (must pass) |
|---|-------|--------|------------------|
| 0 | Brief | `00_brief/brief.md`, `style.json` | Written: topic and source material, goal + one KPI, audience, CTA and landing URL, runtime, platform, aspect ratio, language, tone, approver, data class, licence plan, and the choices of `## Run mode`, asked in its order. `gate.py <work> brief` then `gate.py preflight <work>` pass. Voice, sound and asset source record commercial-use status; never store a key. The chosen style becomes the style card `00_brief/style.json` (`references/look.md`). |
| 1 | Facts | `01_news/facts.md` | Each fact has id, source URL, date. Internal claims also an owner sign-off; one with no public page uses `internal:<document>` instead of a URL (never invent a URL). Key facts have 2+ sources. |
| 2 | Script | `02_script/script.md` | Numbered lines in the chosen language, each with an `{emotion}` and each citing fact id(s); words written to carry that emotion (hook, build, peak, resolve; short lines at peaks), never beyond the facts, respectful on grave news; no claim without one. Fits runtime: before writing, divide the reading characters of the stage 0 test clip by its seconds, and budget the script at that rate times the runtime, less the pauses. **Approval A** (brand/legal) if the brief names an approver; record it and run `gate.py <work> approvals`. **Script proof**, a planned stop (brief `Script stop: on`, the default): show the script with its facts and sources, and list every name, brand and number; record `script_proof` (answer, who, when) before the voice batch (name test lines excepted), and run `gate.py <work> approvals` before that batch. Story shape: `references/storytelling.md`. |
| 3 | Reading | `03_reading/reading.md` | Spoken form per language (`references/language.md`). Thai: no digits, Latin letters or abbreviations; numbers, years (Buddhist Era), %, acronyms, names in Thai spoken form. Brand and product names follow the brief's pronunciation list. |
| 4 | Voice | `04_voice/line_NN.wav` + `durations.json` + `voice_all.wav` (the clips joined in order) | When the script proof is on, write the reading of the lines that hold a new name or brand, make those clips and play them there; otherwise list them under "Please spot-check". One clip per line, each line delivered with its script emotion (storyboard `tone` repeats it; how per provider: `voice-choose.md`), one voice for the whole video. Direct every line as natural talk to a friend, relaxed and clear, carrying its emotion; one take per line (H21). A changed reading line needs a new clip (`gate.py voice` checks). At a voice checkpoint the user hears a 1-line test before the batch. Other non-Google/ElevenLabs voices: split and join phrases per the phrasing rule. Trim to the end of the last real word, then keep a 150 ms natural tail and fade out 60 ms (the last 100 ms must be 18 dB under the speech level, or words sound cut off). Then pad the line's pause (seconds, `reading.md`) as silence after the fade, so the clip, `durations.json` and the scene length all include it; the gate measures the tail before that silence. `gate.py voice` also checks total length against `runtime` (15%). No speech recognition and no check of the words or delivery (H21). No clipping, no silence over 1.5 s, no click or breath at joins. Read only the matching file: `references/voice-phrasing.md` or `references/voxcpm2.md`. |
| 2b | Storyboard | `02_script/storyboard.json` | Comes after voice, so scenes are planned on the real `durations.json`. Camera and beat per `references/storytelling.md`; a `frame` (shot, angle, layout, light) per `references/composition.md`, with cinema-film framing as the bar. About one scene per 5-8 s (8-12 scenes for 60 s) unless the style sets its own pace (runtime over 180 s: `## Long videos`). One entry per scene: visual and camera, on-screen elements, hero, `subject`, `host_box`, `acting`, `expression`, `screen_text` (each entry with `role` and, for headline, label and pop, `at` and `for` seconds; H7: up to 180 s only the opening scene has a headline and label), **every detail item written out one by one in four layers**, script line no., voice tone, duration, SFX/music. Counts come from the lists. Every script line is in exactly one scene. A scene below the "Scene detail" minimums fails. This file is the single source of truth: scene code reads items from it. Recurring characters get `00_brief/characters.json` (`references/look.md`). Fields: `references/formats.md`. Rules: `references/scene-rules.md`. |
| 5 | Map | `05_map/*.png` | Only places named in the script; skip the stage when it names none (note that in `manifest.json`). Drawn in the engine's map style, saved as PNG, used by the scene. Labels in the script language, spelled as in the script. |
| 6 | Scene | `06_scene/scene_NN.mp4` | Every line has a scene. Scene length = voice length within 0.3 s, never shorter. Drawn with the chosen engine as its playbook says (`references/build-method.md`), to the style card, storyboard and `references/scene-rules.md`. 3D builds: `python scripts/collide.py <work>` passes before the full render (H27, `references/collision-check.md`). When the sample or a proof needs subtitles, write `07_sub/subs.srt` (stage 7 rules) first; stage 7 finalises it. **Start with the style proof** (`references/look.md`): character sheet image + busiest scene, `gate.py look`, shown beside the style sample before the other scenes. Before showing the style proof, view each preview without its subtitles and write one sentence of what it shows (H10), then remove or soften anything that competes with the subject (H11). Draw to `references/composition.md` (three depth planes, one focal point, motivated light, colour script). 3D builds: before the full render make draft licensed cues and `06_scene/sample.mp4` (busiest scene with voice, subtitles, music and effects, -14 LUFS) for the H19 stop; 7b finalises the cues. Every preview (`06_scene/preview_NN.png`) fully checked here before full render (the one place craft, hero and detail are judged). **Approval B** (only if the brief names an approver): preview stills and the first finished scene approved before the other scenes render. Run `gate.py <work> approvals` before rendering the other scenes (style proof answer, and A). Same size, fps and encoder for all scenes (join with concat `-c copy`). |
| 7 | Sub | `07_sub/subs.srt` | Text from the script (without fact ids or `{emotion}`), not the reading text. Max 2 lines; per-line limit by language and shape (16:9: th 44, en 42, zh 18; taller than wide: th 28, en 28, zh 15, and th 25, zh 14 when burned in up to 180 s), broken by hand at phrase ends. Burned in, up to 180 s: run `python scripts/subs_ass.py <work>` (add `--font <file>` for a brand font or when Sarabun is not installed) (H7 size and black backing; key words for the second colour in `07_sub/keywords.txt`, one per line). No overlap. Timing matches voice. Sane word breaks. Burned in only if the style card says `captions: burn` (default); `sidecar` ships the SRT only; `none` burns and ships nothing, and `subs.srt` is still written because scene timing and some engines read it. |
| 7b | Sound | `07_sound/cues.json` + audio | Every scene has music or ambience. Every SFX cue names a scene and a time inside it. Every file exists, covers its scenes (or loops), has a source, is listed in `licence.md`. Music mood matches the storyboard tone. Rules: `references/sound.md`. |
| 8 | Mix | `08_mix/final.mp4` | Voice + ducked music + ambience + SFX. Voice stays on top, measured by loudness while speech plays (stems in `08_mix/stems`): SFX 10 dB or more under the voice, music and ambience 12 dB or more (aim 14). `sfx_gain` 0.6 is only the first guess; follow the gate's "lower by N dB". -14 LUFS set by `python scripts/loudness.py <mix.wav> <out.wav>` (H22: constant gain and a peak limiter, never `loudnorm`), true peak under -1 dB, no clipping. Voice sits on the scene timeline: each scene's voice starts where its scene starts (pad it with silence to the scene's mp4 length before joining the voice stem), and subtitle and chapter times use the same starts; never lay `voice_all.wav` straight under the joined scenes. This stage also joins the scenes (`concat -c copy`), burns `07_sub/subs.srt` when `captions: burn` (font per `language.md`; two colours on a backing per H7, which plain SRT cannot carry, so burn from an ASS file made from the SRT: up to 180 s `07_sub/subs.ass` from `scripts/subs_ass.py`, longer ones with the preset for the frame shape in `references/scene-rules.md` `## Frames`) and muxes the mix into `final.mp4` (`-c:a aac -b:a 192k` or higher). |
| 9 | QA | `09_qa/qa_report.md` | Checklist below. |
| 10 | Publish | `10_publish/publish.md` | Title, description and tags written for the platform (YouTube: title 100 characters, description 5000 bytes, a Thai letter is 3); thumbnail in the video's shape, under 2 MB, 2-3 options: use the best one and offer the others in the final report; SRT (none with `captions: none`), UTM on your own links, AI-voice disclosure (and the platform's AI-content switch, which the user sets at upload), complete licence log (`gate.py approvals publish`). |

## Scripted gates (run, do not read logs)

`python "<skill folder>/scripts/gate.py" "<project>/work/<slug>" [stage ...]` (both paths in full; `work/` sits in the user's project, never in the skill folder; `gate.py` elsewhere in this file means that command, and on Windows set `PYTHONUTF8=1` for your own scripts that touch Thai or Chinese) checks stages 1, 2, 2b, 3, 4, 6, 7, 7b, 8, `look` (style card, characters, previews), `approvals` and `publish` (stage 10) and prints one PASS or FAIL line each. Read only the FAIL lines. File formats: `references/formats.md`. Stage names: brief facts script board look reading voice scene sub sound mix approvals publish (numbers 0 1 2 2b 3 4 6 7 7b 8 10 also work). Name a stage to rerun it alone: it reads its inputs from the files, and a named stage with no output fails.

- **Measures:** fact ids, URLs, dates; script citations; scene-detail counts and line coverage; the brief's runtime, format and language lines; digits and Latin letters in reading; voice file order and clips or scenes left behind by a changed text; subtitle timing and final length, size and fps against the rendered scenes; chapter times; voice clipping, silence, duration, abrupt line ends; scene length vs voice and one shared format; subtitle length and overlap; sound cues, files, licence entries; loudness and true peak, SFX, music and ambience loudness vs the voice while speech plays; style card and character sheet fields; per scene `acting`, `expression` and on-screen text vs the style's text rule; each preview's palette, text contrast and empty areas; approvals A and B and the style proof answer recorded in `manifest.json`; long videos' chapter headings, scene pacing, chapter proof and YouTube chapter list; publish pack (title, description, AI disclosure, thumbnail, SRT unless `captions: none`, UTM on links, licence log covering the voice and every sound file).
- **Cannot judge:** clip joins, Thai word breaks, tone, picture quality, music mood, sound balance, and whether a drawing looks like the chosen style (the style proof, by eye). Check those by hand. A stage passes only when `gate.py` passes **and** its manual items are checked.

## Scene detail (non-negotiable, never traded for tokens)

Every scene is packed with scene elements, rich and cinematic, never bare. List every item at 2b, draw every item at 6. When in doubt, add more. Token savings never come from fewer scene details.

H11 governs how detail is shown: keep the item counts, but put extra detail in the background and keep it quiet. "When in doubt, add more" never applies to text, labels, arrows, effects or anything that competes with the subject.

Minimums per scene: far 5, mid 8, near 8, fx 5, total 26. Establishing and wide scenes total 40. Close-ups: far 3, mid 3, near 6, fx 5, no total. At least 3 moving items. No flat empty area over 1/8 of the frame. Every item has real parts, shading and wear; every hero follows the hero rule. Layers, craft, hero and checks: `references/scene-rules.md`.

## Run mode

**Disagree when it is right to (H26).** A wrong instruction or fact, or a better way: say it with the reason before doing the step; wait for the answer when it changes what gets made.

**Never choose for the user.** Every stage 0 choice comes from the user: a dialog answer, a chat answer, or words already in the request (quote them). "Recommended" only marks an option; it is never taken without an answer. "Just make a video", "test it" or auto mode do not answer anything. No choice dialog available: ask in chat as a numbered list and end the turn. Write `00_brief/choices.json` (`formats.md`) and run `gate.py <work> brief` before stage 1. Run to the end starts only after that gate passes.

**Web pages** (style galleries and previews, fact sources, key pages): show them in Claude's built-in browser when this session has it (`preview_start` with `url`), or in Claude in Chrome if the user asks. After the engine is picked, open its gallery for the user before the style questions. Opening is for the user: do not read or screenshot the page. No browser (cloud, terminal): give the links. Never type a key or password into a page.

Stage 0 asks in this order, because later choices depend on earlier ones. Never open an engine's catalog or repo before the user picks it.
0. **The brief (chat, before any dialog):** topic or product and its source material (links or files), audience, one KPI, CTA and landing URL, tone. Ask only what the request does not already say, in one numbered message, and end the turn. Never invent a product, a claim or a URL. Record `topic`, `audience`, `kpi` and `cta` in `choices.json` (`none` is allowed for the last three when the user says so) and write all of it in `brief.md`.
1. **Dialog 1:** language, **platform and frame shape** (16:9 or 9:16; write `platform:` in `brief.md`), then build engine (all five engines named, each with the shapes it makes; `build-method.md` says how to fit them in four options), **runtime** (seconds). Skip any question the user's request already answers. If shape or runtime does not fit the engine (table in `build-method.md`; claude-shorts-skills is 9:16, 55-70 s; YouTube Shorts takes 180 s at most), say so and ask once. For cpp-3d-styles say now that rendering takes about an hour per minute of video. A video over 180 s is best made 16:9, with vertical clips cut from it later (`references/cutdown.md`).
2. **Dialog 2:** **format** (aspect and size, with fps; offer only what the chosen engine can make, per the table in `build-method.md`), and the art family (Weilanx: the kind first, Art style first and recommended, then **2016 Shinkai light** as the recommended look; `build-method.md`; read `styles-<engine>.md` headings first; the message before it lists every family with counts). Record `runtime: 60` and `format: 1920x1080@30` as lines in `brief.md` (`gate.py` checks them). Format options: 16:9 1920x1080 (1080p, default), 16:9 3840x2160 (4K, only if the engine allows), 9:16 1080x1920; 1:1 1080x1080 and other sizes go under Other, never below 1080p (H6); ask fps (24, 30 or 60) only if the user cares.
3. **Dialog 3:** the style inside that family (full list posted first, 3-4 best fits as options with links, Other = any name or number), voice provider, sound source (one answer for music, ambience and SFX; drop sources the style forbids), asset source (`look.md`; depends on the style's sample art).
4. **Dialog 4:** run mode (one session to the end, default; or split sessions), **captions** (three options: burned into the picture, a separate SRT file only, or no subtitles at all; say that with none, a viewer with the sound off gets no spoken words; offer all three even when the style bans burned text, since H7 overrides the style, and write the answer as `captions:` on the style card), plus voice details when needed (**API key entry** for Google TTS, ElevenLabs or Azure, always asked: `voice-choose.md`, Microsoft Thai voice (male or female, none preselected) and route, VoxCPM2 character). Then render test clips (one generic sentence in the script language) and let the user pick, so the voice is locked before the long run: 1/2/3 for VoxCPM2, for Google or ElevenLabs two voices you pick to fit the clip (`voice-choose.md`). With run to the end, also ask the **style proof stop**: stop once at the start of stage 6 to approve the look (keep), or run without stopping (skip); record it as `style_proof_stop` in `choices.json` and `Style proof stop: on|off` in `brief.md`. Then run `gate.py preflight <work>` and ask for every missing install in one message.

- **Run to the end (default):** after stage 0 run stages 1-10 with no questions. Stop only for a gate still failing after two fixes, a commercial-use or licence block, a missing key or tool, an H26 disagreement that changes what gets made, or a planned stop. Judgement calls (name pronunciation, mood fit) are not stops: they are listed under "Please spot-check" in the final report with file names.
- **Split sessions (optional, lower token use):** only if the user picks it. After stage 2b and after stage 6 (long videos: after every chapter, with the scenes already reviewed), write `work/<slug>/handoff.md` (what the user said in chat that no file holds, open spot-checks, the next stage) and stop with one line: `Checkpoint done. Open a fresh session and say: resume work/<slug>`. A long context is the main cost; the skill text is a small part of it. Never use this to cut quality: the default stays one session to the end.
- **Pause at checkpoints:** the user names steps to hear or see. Ask only there.
- **Planned stops:** the 3D preview stop before the full render (H19; cannot be turned off; record `preview_3d` with answer, who and when in `manifest.json`), the script proof after stage 2 (on by default; off only if the request says so), the chapter proof on long videos (`## Long videos`), the style proof at the start of stage 6 (on by default; off only on the user's answer in Dialog 4 or words in the request), and approvals A and B, which exist only when the brief names an approver.

Shell habits that keep permission prompts rare: work only inside `work/<slug>/` with relative paths; edit files with Edit and Write, not heredocs; use fixed commands (`scripts/gate.py`, the engine's render command), one per step, no chained `cd`; never delete (overwrite with `ffmpeg -y` or use a new name). Prompts and hooks belong to the user's own setup; the skill never changes them.

## Long videos (runtime over 180 s)

Shorter videos ignore this section.

- **Say the size at stage 0**, before the first stage runs: the engine must reach the runtime (claude-shorts-skills cannot); about runtime / 10 scenes; one voice request per script line, checked against the provider's quota and price; render time is unknown until the first scene is timed (report the measured estimate then). In Dialog 4 recommend split sessions (the user still picks).
- **Chapters (stage 2):** `## Title` headings in `script.md`, 3 or more, about 1-3 minutes each, every line under one. Open each chapter with a short hook that pulls the viewer on, close it with a one-line recap; neither goes beyond the facts.
- **Pacing (2b):** one scene per 8-15 s, never over 20 s of voice; hook and peak lines stay at 5-8 s. Something new (element, camera move, reveal) every 5-8 s. Far and mid layers may be shared across a chapter: list them in every scene, draw them once. The item minimums do not change.
- **Voice (4):** tell the user the line count before the batch. Keep clips already made and request only missing ones.
- **Chapter proof (6), a planned stop:** after the style proof, render every scene of chapter 1, join them with their voice clips, burned subtitles and music bed into `06_scene/chapter_proof.mp4`, and show it. Record `chapter_proof` (answer, who, when) in `manifest.json` and run `gate.py <work> approvals` before drawing chapter 2. Off only if the request says so (brief `Chapter proof stop: off`, choices `chapter_proof_stop`). In split sessions, stop here too.
- **QA (9):** work chapter by chapter; after a fix, view again only that chapter's sheets.
- **Publish (10):** the Description carries the chapter list, one `0:00 Title` line per chapter, first at 0:00, 10 s or more apart, times taken from the scene lengths.

## Setup

- Version: at stage 0, when the plugin repository can be read, compare its `.claude-plugin/plugin.json` version with the loaded skill; if the repository is newer, read the newer rules, and tell the user.
- Work dir `work/<slug>/` with the stage folders above, plus `manifest.json` (per stage: `status` todo/done/failed, `gate_checked_at`, one-line note, approvals and the style-proof answer with who/when).
- Fonts by language in `references/language.md` (Thai: Sarabun) unless the brief names a brand font.
- Voice comes from an external TTS chosen at stage 0. API keys come from environment variables and are never written to any file.
- `licence.md`: every image, music track, sound effect and voice, with commercial-use status and expiry. Confidential facts never go to an external service the contract does not cover.
- Render once per request. Fix one scene by re-rendering only that scene (and the next if it holds a crossfade).

## Mode A: Run

Run `python scripts/gate.py status work/<slug>` (files are the truth; the manifest can be stale), start at its NEXT stage, do it, run its gate, write the result. On a fail, fix inside the stage and rerun; never advance on a fail. The same gate still failing after two fixes, or back again after two loop-backs: stop and report it, do not keep looping. Repeat to stage 10.

**Resume after any stop** (usage limit, closed session, crash): nothing is lost, because every stage writes its output to disk before the next starts and every scene is its own file. Start a new session, give the work folder, read `handoff.md` if it exists, and continue from `status`. Re-render only scene files that are missing or fail the gate. Never redo a stage whose output exists and passes, except one `status` marks stale (an input is newer than it: a loop-back stopped half way). A usage limit stops Claude until it resets and nothing in the skill can wake it; resume by hand, or schedule a task for the reset time of your own.

## Mode B: Recheck an existing video

A folder made before `choices.json` existed gets `{"legacy": true}` there; its missing choices, emotion tags and house-rule lines are then not failures.

1. List which stage folders exist and which are empty.
2. Run `scripts/gate.py` for stages 1 up, then the manual items. Ignore old manifest status.
3. Report: stage, pass/fail, one-line reason, file.
4. The earliest fail is the root; everything after it is stale. Fix the root, rerun only what follows.
5. Detail added to a finished video: update the storyboard first, redraw only affected scenes, always redo 8 and 9; redo 7 and 7b too if timing changed.

## Vertical clips from a long video

Only when the user asks: `references/cutdown.md`.

## Stage 9 QA checklist

Run `scripts/gate.py` first. Then view contact sheets, not single frames: `python scripts/gate.py sheet work/<slug>/08_mix/final.mp4 work/<slug>/09_qa/sheets` (9 frames per image, one frame every 2 s; `--from 120 --to 240` views one chapter). Craft, hero and detail were fully checked at stage 6, so compare the final with the approved previews and open a full-size crop only where a sheet looks different or wrong. Write `qa_report.md`: pass/fail per item, plus the loop-back stage for each fail.

- **Story:** the checks at the end of `references/storytelling.md`.
- **Composition:** the checks at the end of `references/composition.md`, scene by scene.
- **Frames:** text inside the safe area of the shape (`references/scene-rules.md` `## Frames`).
- **Text:** no overlap or collision, no cut-off Thai tone marks, subs do not cover map labels or key visuals.
- **Style:** sheets look like the style sample and card (line, texture, palette, characters the same in every scene), not like generic vector art.
- **Contact and world (H23-H25):** at least 5 moments of every scene, a full-size crop of each contact point; sizes and backgrounds fit the words; same-family items share one design.
- **Facts:** every number, name, date matches `facts.md`. **Sync:** sample 5 points; sub text shows while the voice says it (N/A with `captions: none`).
- **Audio:** no pop or clipping, voice clear over music and effects, effects land on the visible action, no sound at line ends, no cut-off word endings at scene cuts. A gate pass is not listening: the report names what Claude could not hear and lists the spots to listen to (first line end, every line end that changed, the SFX and music balance).
- **Runtime** within target. The picture of each line matches its storyboard tone.
- **Scenes:** counts come from `gate.py` (every scene); the sheets cover every scene for empty areas, crowding and changes since the approved previews.
- **Licence** check done for images, music, voice; approvals recorded.
- **House standard:** one line per rule in `qa_report.md`, `H1 PASS: evidence` (or `FAIL`, or `N/A` with the reason). A FAIL loops back like any other; `gate.py publish` needs every id.
- **3D builds:** report every 3D rule (H12-H20 and H27-H29, plus H3 and H8 where they apply) on its own line as PASS or FAIL (N/A only as the rule allows, with the reason). Any FAIL: do not deliver `final.mp4`; fix it and check again.

## Loop-back rule

Name the earliest stage that caused the fail, redo from there. Never patch only `final.mp4`.

- Any change to voice timing (trim, pad, shift by even 50 ms): redo 6 length, 7 subs, 7b cues, 8, 9. Subs and cues follow the voice.
- Wrong pronunciation: stage 3, then 4, 6, 7, 7b, 8, 9 (voice length changes scene and cue timing).
- Wrong fact: stage 1, then everything.
- Wrong mood, missing or too-loud sound: 7b, then 8, 9.
- Thin or weak scenes: 2b (list) or 6 (draw), then 7b if moving items changed, 8, 9.
- Off the style, or a character drawn differently: 0 (style card) or 2b (character sheet), then 6, 8, 9.

## Token economy

- Read a reference when its first stage arrives; again only if its text has left the context (new or split session, context summary). Voice: only the file matching the chosen voice.
- Style files: read the catalog headings and the picked family only; one subagent may read the 3-4 shortlisted style files (picked engine only), reply in 10 lines or fewer. Give every stage subagent the same limit. Never paste whole READMEs.
- Stage files are tables or bullets. Manifest notes are one line. Keep large output (ffmpeg, scrape) in files and read the tail.
- Images cost the most: contact sheets at reduced size, full size only for hero crops and anything a sheet or script flags; several small crops on one sheet.
- No subagent for a one-command job (log tail, link check): run it, send large output to a file, print only the result. A cheaper-model subagent that returns 10 lines is for multi-page reading such as source search; storyboard, drawing and every picture judgement stay on the main model.
- Use `scripts/gate.py` instead of reading files or logs. Do not re-read files you just wrote or recap between stages. After a fix, rerun only the failed stage's gate and later stages, and view only the contact sheets that cover re-rendered scenes or shifted timing.

## Done means

Stage 9 report has zero open fails, `final.mp4` is delivered, stage 10 checklist complete. One-line summary of what shipped and any known limits.
