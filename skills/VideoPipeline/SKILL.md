---
name: "VideoPipeline"
description: "Run or recheck a 9-stage Thai news video pipeline (news, script, reading, voice, map, scene, sub, mix, QA) with a gate at each stage. Use for news video production or auditing its flow."
---

# News Video Pipeline

Nine core stages, fixed order, plus stage 0 (Brief) before stage 1 and stage 2b (Storyboard) between Script and Reading. Never skip. Never advance until stage gate passes.

| # | Stage | Thai | Output | Gate (must pass) |
|---|-------|------|--------|------------------|
| 0 | Brief | บรีฟ | `00_brief/brief.md` | Goal, audience, target runtime, aspect ratio, language, overall tone, voice provider, music/image license plan all written. |
| 1 | News | ข่าว | `01_news/facts.md` | Every fact has id + source URL + date. Key facts confirmed by 2+ sources. |
| 2 | Script | บท | `02_script/script.md` | Lines numbered. Each line cites fact id(s). No claim without a fact id. Length fits target runtime. |
| 2b | Storyboard | สตอรี่บอร์ด | `02_script/storyboard.md` | One row per scene: scene no. / visual and camera / on-screen elements (text, graphics, map, characters) / **detail items (รายละเอียดประกอบฉาก) written out one by one in four layers with a count per layer, meeting the Scene detail rule minimums** / script line no. / voice tone / duration / SFX and music. Every script line appears in exactly one scene. No scene thin or empty (โล่ง). Hero of every scene named (see Hero character rule); recurring heroes have a character sheet. |
| 3 | Reading | คำอ่าน | `03_reading/reading.md` | TTS text has no digits, no Latin letters, no abbreviations left. Numbers, years (พ.ศ.), %, acronyms, names written as Thai spoken form. |
| 4 | Voice | เสียง | `04_voice/line_NN.wav` + `durations.json` | With VoxCPM2: one cloned voice for all lines, and every clip transcribed with Thai ASR to confirm the first word is not swallowed (VoxCPM2 voice rule). With Niwat (or any provider other than Google or ElevenLabs): phrases split per the Thai TTS phrasing rule, none too short or too long, joins with the set pauses and no audible seam. One clip per line, tone taken from the storyboard tone column (prompt or tag per provider), one voice for the whole video. 1-line test clip approved before the full batch. Leading/trailing silence trimmed, 30-50 ms fade-out on every clip end. No clipping. No silence over 1.5 s. No click, pop, breath or artifact at clip ends (listen to every line join). Mispronunciation spot-check done on names and numbers. |
| 5 | Map | แผนที่ | `05_map/*.png` | Only for places named in script. Thai labels match script spelling. |
| 6 | Scene | ฉาก | `06_scene/scene_NN.*` | Every script line has a scene. Scene length = voice clip length within 0.3 s, never shorter than the voice (no cut-off word endings). Every detail item from the storyboard is drawn, and the drawn count per layer meets the Scene detail rule minimums; every item drawn to the Item craft rule (no plain boxes or circles) and every hero to the Hero character rule; one preview still per scene (not only the busiest) plus full-size crops of heroes and random items checked for emptiness, flat empty areas, clutter and text collision before the full render. 2-3 preview frames of the busiest scenes also checked. One encoded mp4 per scene, same size, fps and encoder settings, joined later with concat `-c copy`. |
| 7 | Sub | ซับ | `07_sub/subs.srt` | Text from script (not reading text). Max 2 lines, about 42 chars per line. No overlap. Timing matches voice durations. Thai word breaks sane. |
| 8 | Mix | มิกซ์ | `08_mix/final.mp4` | Voice + music (ducked under voice) + SFX. Loudness measured with ffmpeg loudnorm, target -14 LUFS, true peak under -1 dB. No clipping. |
| 9 | QA | QA | `09_qa/qa_report.md` | See QA stage below. |

## Setup

- Work dir: `work/<slug>/` with the folders above.
- Keep `manifest.json`: per stage `status` (todo / done / failed), `gate_checked_at`, notes.
- Thai text in graphics and subs: use Sarabun font unless user says otherwise.
- Large tool output (ffmpeg logs, scrape dumps): keep out of context; run in sandbox, read only the summary or tail.
- Claude cannot make voice itself. Voice comes from an external TTS chosen in the Brief: ElevenLabs (strong emotion control, tone tags per segment), Google TTS (Chirp / Gemini TTS, tone set by a style prompt, cheaper, good for news), or Niwat, the Thai male neural voice (assumed Microsoft th-TH-NiwatNeural; the user's current choice, used instead of ThonburianTTS, which is dropped; check its licence and terms before YouTube monetization). Any other local or open-source TTS follows the same phrasing rule. VoxCPM2 (local, Apache-2.0) is also supported: see the VoxCPM2 voice rule (lock one cloned voice for all lines, and transcribe every clip to catch a swallowed first word).
- Before the full run, test one sentence with the chosen voice for sound quality, name and number pronunciation, and tone.
- Check license for every image, music track and AI voice before publishing (commercial use, YouTube monetization).
- Render once per request when possible; fix a single scene by re-rendering only that scene file (and the next if it holds a crossfade).

## Scene detail rule (always on, no need for the user to ask)

User wants every scene packed with scene elements (ประกอบฉาก), rich and cinematic, never bare. A recent check found far too few items, so the bar below is high on purpose. Apply at stage 2b (plan and list every item) and stage 6 (draw them) on every run, without being told. When in doubt, add more.

Four layers per scene, each with a written list in `storyboard.md`:
1. Far: sky, skyline or horizon, smoke, clouds, birds, aircraft, light source (sun, rays, window light), distant buildings, distant crowd or traffic.
2. Mid: buildings, shopfronts, vehicles, signs with real in-world text, poles and cables, trees, fences, billboards, stalls, background crowd or people, parked or wrecked things.
3. Near: the action, plus props that belong to the place (desk items, shelves, stock, stalls, barriers, laundry, shrine, tools, bags, furniture, litter, tipped or broken objects, puddles, cracks, stains).
4. Foreground and effects: dust, papers, sparks, steam, smoke, droplets, light shafts, motion lines, falling ash or leaves, grass or plants in front, blur, flicker, pulse, colour wash.

Minimums per scene (count each separate object, not each type): layer 1 at least 5, layer 2 at least 8, layer 3 at least 8, layer 4 at least 5. Total at least 26 items. Establishing and wide scenes at least 40 items. Close-ups and inserts may drop layers 1-2 to 3 each, but keep layer 3 at least 6, layer 4 at least 5, and a detailed background texture.

Density: no flat empty area larger than about one eighth of the frame without a prop, texture, shadow or light. Every wall, floor and sky carries at least 2 pieces of detail (lines, stains, panels, clouds, signs). Repeated items vary in size, colour or pose. At least 3 depth planes with parallax or scale difference.

Motion: at least 3 separate moving or flickering items per scene (dust, flying papers, smoke, birds, blinking light, flags, extra people), so frames are never static.

Fit: every item must fit the scene's location, time and story, and must not hide the subject, the subtitle area or the on-screen text. When a scene gets busy, build contrast hierarchy (subject strongest, props mid, background softer) instead of removing items.

Storyboard record: for every scene write the numbered item list per layer plus a count line (L1 n / L2 n / L3 n / L4 n / total n). A scene below the minimums fails stage 2b.

Check at stage 6 and 9: render one still per scene, count items per layer against the storyboard list, look for flat empty areas bigger than one eighth of the frame, grey blocks with no texture, clutter that hides the subject, and text or label collisions (lower-thirds, route lines, signs, subtitles). If a scene is thin or crowded, fix it in the scene stage and list the change in the storyboard. Keep palette and style rules of the brief (for example accent colour reserved for the ending). Never add items by copying a known character, logo or brand.

## Item craft rule (every object well drawn, always on)

Every item, animal and person in a scene must be drawn in real detail so it reads as that thing and looks good. A plain rectangle, circle or triangle standing in for an object is a fail. Apply when listing items at stage 2b (write the key parts of hero items) and when drawing at stage 6.

- Parts: build each item from many shapes. Small props at least 4 parts, medium items (furniture, signs, stalls, shopfronts) at least 8, hero items and every person, animal and vehicle at least 15.
- Silhouette first: the outline must say what it is, even in solid black. Use curves, tapers, angles and characteristic cut-outs, not boxes.
- Shading: at least 3 tones per item (base, shadow side, highlight), lit from the scene's light source, plus a contact shadow under it. Add rim light where the scene has strong backlight.
- Identifying details: the small parts that make the thing real (handles, hinges, buttons, labels, screws, seams, straps, tread, stitching, grain, tiles, cables).
- Wear and story marks: dirt, rust, scratches, cracks, stains, dents where the story calls for them. Vary between copies of the same item.
- People: believable proportions; head, neck, shoulders, torso, arms, hands with fingers, legs, shoes; clothes with folds, collar, sleeves, belt, pockets, bag straps; hair shape; a readable face or expression and pose with weight and gesture; secondary motion (cloth, hair, bag swing). Crowds vary in height, clothes, colour and pose, never clones.
- Animals: correct anatomy from a real reference pose (body mass, jointed legs, head shape, ears, eyes, tail, hide or fur texture), a believable gait cycle, and a shadow.
- Vehicles: curved body panels, windows with reflection, wheels with tyre, rim and hub, lights, mirrors, plate, door seams and handles.
- Buildings and plants: window frames, doors, roofs, signs, vents, pipes; leaves and branches with varied shapes, never a circle on a stick.
- Style stays consistent across the film (palette, line weight, shape language). Detail adds richness, it does not change the style.
- Check: at stage 6 and 9 view full-size crops of the heroes and at least 3 random items per scene. Ask for each: would it read without a label, does the silhouette say what it is, does it have its parts, shading and wear? If not, redraw it and note the fix in the storyboard.

## Hero character rule (main subject of every scene, always on)

Each scene has a hero: the main character, animal or object the shot is about. The hero is the most detailed and best-looking thing in the frame. It is never a stick figure, a blob or a stack of plain shapes. This sits on top of the Item craft rule and is stricter.

- Name the hero of every scene in `storyboard.md` (scene no., hero, pose or action, expression or state). A hero that recurs across scenes gets one character sheet in `00_brief/characters.md`: proportions, face, hair, skin or fur, outfit and colours, accessories, props, and how dirt, damage or mood change across the story. Draw from the sheet every time so the character looks the same in every scene.
- Parts: at least 30 separate parts for a hero person or animal (head, face with eyes, brows, nose, mouth, ears, hair in several masses, neck, shoulders, torso, arms, hands with fingers, legs, feet with shoes or paws, clothes with collar, sleeves, folds, seams, pockets, belt, straps, bag, props held correctly).
- Face: readable emotion that fits the story beat. Eyes, brows and mouth change with the beat (fear, effort, relief). Not a blank circle.
- Acting: the pose tells the story beat at a glance, with weight, balance, anticipation and follow-through. Hands and body do something, they do not hang.
- Life: breathing, blinks, weight shift, and secondary motion of cloth, hair, bag and props in every frame where the hero is on screen.
- Light: lit from the scene's light source with 3 or more tones, rim light, a contact shadow, and cloth or skin highlights. Strongest contrast and cleanest silhouette in the frame, so the eye lands on the hero first.
- Scale: large enough on screen for the details to be seen at the delivery size. For wide shots, add a closer crop or a clearer pose so the hero stays readable.
- Check at stage 6 and 9: view a full-size crop of the hero in every scene. Fail if the hero looks stiff, flat, simplified, off model compared with the sheet, or less detailed than the props around it. Fail goes back to stage 2b (hero list, sheet) or 6 (redraw).

Detail added to an existing finished video is a Mode B rework: update the storyboard detail column first (stage 2b), then redraw only the affected scenes (stage 6), then rerun 7, 8, 9 only if timing changed.

## Thai TTS phrasing rule (วรรค) for Niwat and other non-Google, non-ElevenLabs voices

Applies when the Brief picks Niwat (the user's default Thai voice now), or any voice provider other than Google or ElevenLabs. Do not use ThonburianTTS unless the user asks for it again. Those two handle long text and pacing themselves; other local or open-source TTS does not, so the text is split into phrases by hand at stage 3 and joined at stage 4. Do this by default, without being asked.

- Split each script line in `03_reading/reading.md` into phrases (วรรค), one phrase per row, at natural speaking pauses: clause or meaning boundaries, after a subject, before a conjunction (และ, แต่, เพราะ, ซึ่ง, โดย), after a time or place phrase.
- Length: aim for about 20-50 Thai characters per phrase (roughly 2-6 s spoken). Hard ceiling 80 characters or 8 s. Under 10 characters, merge with a neighbour unless it is a deliberate short emphasis.
- Never split inside a word, a name, a number or date phrase, a title plus name, or between a verb and its object. Never leave a particle (ครับ, ค่ะ, นะ, ที่, ว่า) alone at the start of a phrase.
- Keep phrase lengths varied but even. No run of 3 or more very short phrases (choppy), no phrase that needs a breath in the middle (too long).
- Pauses when joining at stage 4: about 0.25-0.4 s between phrases of one sentence, 0.6-0.8 s at a sentence end, 1.0 s at a paragraph or topic change. Trim and fade every phrase clip end as in the stage 4 gate. With Niwat, pauses can be set with SSML break tags in one request or by joining separate phrase clips; either way listen to every join.
- Write the phrase list into `reading.md` so the split is visible and checked (one row per phrase: line no., phrase no., text, pause after). Keep the subtitle text from the script (stage 7), not the split text; subs follow their own 2-line rule.
- Test first: render the longest line and one short line with the chosen split, listen to the joins, adjust the split rule before the full batch.

## VoxCPM2 voice rule (local Thai TTS, OpenBMB, Apache-2.0)

Applies when the Brief picks VoxCPM2 (the user chose it for the Neanderthal video after hearing Niwat and ThonburianTTS). It is free, runs on CPU, and sounded the most natural to the user. It has two known faults, both fixed by the steps below. Do these by default.

- Setup: own venv in a short path (deep Windows paths fail). Install torch 2.8 CPU build (`--index-url https://download.pytorch.org/whl/cpu`), not the newest torch: torch 2.16 has no `torch.jit.script` and `import voxcpm` crashes. Then `pip install voxcpm soundfile`. Model load about 3 min. Speed on an Intel iGPU PC with 16 GB RAM: about 7 s compute per 1 s of audio, about 8-10 min for 8 lines. Run it in the background.
- Fault 1, a different voice on every line: voice design (a text description of the voice) creates a new person on each call. Fix: pick the best clip, then clone that voice for ALL lines with `model.generate(text=..., prompt_wav_path=ref, prompt_text=<exactly what the ref clip says>, reference_wav_path=ref, cfg_value=2.0, inference_timesteps=10)`. Ask the user to choose the clip by listening. Do not mix design-mode and clone-mode lines in one video.
- Fault 2, the first word is swallowed: the model can drop or garble the first syllable of a line (seen: "นักวิทยาศาสตร์" came out as "ทั้งวิทยาศาสตร์"). Silence trimming is NOT the cause (the raw model output already lacks the word). It is random, so any line can be hit, not only line 1.
  - Check every clip after generation: transcribe it with `biodatlab/whisper-th-small-combined` (transformers ASR pipeline, language th) and compare the first 2-3 words and the whole line with `reading.md`. Write the transcript to a UTF-8 file; the Windows console (cp874) garbles Thai output.
  - On a mismatch, regenerate the line 3-4 times (variants: the same text, a leading comma, a comma after the first word) and keep the one whose transcript matches best with no extra words at the end. Final trimmed clip is checked again, and so is the first 6 s of the final mp4.
  - When the reference clip is itself a faulty line, set `prompt_text` to what the clip really says, not the intended text.
  - The ASR is only a hint (it misreads words such as "จิตเภท" and unit words every time). The user's ear decides. Send the fixed line to the user and wait for a yes before rebuilding the video.
- Phrase breaks: commas in the reading text give natural pauses with VoxCPM2. Put them at the boundaries from the phrasing rule above, in `reading.md`.
- Loudness: VoxCPM2 output is 48 kHz mono. Resample once in the mix, then follow stage 8 (-14 LUFS, true peak under -1 dB).
- Licence: Apache-2.0, commercial use allowed. The model card asks that AI-generated content be labeled, so add "narration made with AI" to the video description.

## Mode A: Run

1. Read manifest. Find first stage not done.
2. Do that stage. Run its gate. Write result in manifest.
3. Gate fail: fix inside the stage, rerun gate. Do not advance.
4. Gate pass: next stage. Repeat until stage 9.

## Mode B: Recheck flow (audit existing work)

1. List which stage folders exist and which are empty.
2. Rerun every gate from stage 1 up. Do not trust old manifest status.
3. Report table: stage, pass or fail, one-line reason, file.
4. Find earliest failing stage. That is the root. Everything downstream of it is stale.
5. Fix root, then rerun only downstream stages.

## Stage 9: QA checklist

- Watch the render: extract frames every 2 s, view them. Look for overlapping or colliding text, cut-off Thai tone marks, subs covering map labels or key visuals.
- Facts: every number, name, date in final video matches `facts.md`.
- Sync: sample 5 points, sub text appears with the voice saying it.
- Audio: no pops, no clipping, voice clear over music, pronunciation of names correct.
- Runtime within target.
- Voice-to-picture: tone of each line matches its storyboard tone and the visual on screen.
- Scene density: per scene, count the items on screen in the four layers and compare with the storyboard list and the Scene detail rule minimums. Any scene below the minimums, with a flat empty area, or with an item that blocks the subject or text is a fail. Fail goes back to stage 2b (list) or 6 (draw).
- Item craft: full-size crops of every hero and at least 3 random items per scene look like what they are, with the parts, shading and detail the Item craft rule needs. Any item that is a plain box, circle or triangle, or any person or animal that looks stiff or wrong, is a fail. Fail goes back to stage 2b (key parts) or 6 (redraw).
- Hero character: the full-size crop of the hero in every scene is detailed, beautiful, on model with the character sheet, with a readable face and acting, and is the best-drawn thing in the frame. Fail goes back to stage 2b or 6.
- Line joins: no pop, click, breath or odd sound at the end of any spoken line in the final mix; scene cuts never clip a word ending.
- License check done for images, music, voice.
- Write `qa_report.md`: pass or fail per item, plus the stage to loop back to for each fail.

## Loop-back rule

Fail found late, cause early. Name the earliest stage that caused it.
Examples: wrong pronunciation goes back to stage 3 (reading), then redo 4, 6, 7, 8, 9. Wrong fact goes back to stage 1, then redo everything. Thin scenes go back to stage 2b (item list), then redo 6, 9.
Never patch only the final mp4 to hide an upstream error.

## Done means

Stage 9 report has zero open fails, `final.mp4` delivered, one-line summary of what shipped and any known limits.