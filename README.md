# VideoPipeline

A Claude plugin that makes a news or marketing video the same way every time, in **English, Thai or Chinese**: **facts, script, storyboard, voice, scenes, subtitles, sound, mix, QA, publish**. Each stage has a pass/fail gate, and Claude never moves on until the gate passes.

**Who it is for:** marketing and communications teams, creators and agencies who need videos that are accurate, on brand and licence-safe, and who want to review a plan instead of redoing a finished video.

**Quick start**

1. Install it (see [Install](#install)).
2. Ask Claude, for example: `Run the VideoPipeline skill. Topic: our Q3 product launch. 60 seconds, 16:9, English, for B2B buyers.`
3. Answer the choices at the start, skipping any your request already states, in this order: what the video is about, who it is for, its one goal and call to action; then script language, build engine and runtime; then the video format (only what that engine can make) and the art family of the engine you picked; then the style inside that family, the voice, the sound source and where the pictures come from (these depend on the style); last, the run mode and whether captions are burned into the picture or shipped as an SRT file.
4. Claude runs every stage to the end, stops only on a real problem, and hands you `final.mp4` with a report that lists what to spot-check.
5. To audit an existing video folder, ask Claude to recheck it. It reruns every gate and names the earliest failing stage.


```
Brief → Facts → Script → Storyboard → Reading → Voice → Map → Scene → Sub → Sound → Mix → QA → Publish
  0       1        2         2b          3         4      5      6       7     7b     8     9      10
```

## What it helps with

| Problem on a video project | How the pipeline handles it |
|---|---|
| A wrong number or name reaches the final video | Every fact has an id, a source URL and a date. Every script line cites its fact ids. A line with no fact id cannot pass. |
| The error is found at the end and everything must be redone | Gates catch problems at the stage that causes them. A loop-back rule names the earliest bad stage, so you redo only what follows it. |
| Text-to-speech reads numbers, years or names wrongly | A separate "reading" stage turns digits, years, percentages, acronyms and names into spoken form for the chosen language (Thai, English or Chinese) before any voice is made. |
| You want the same story for a different market | Pick English, Thai or Chinese at the start. Facts are reused, and the script, reading, voice options, subtitle limits and fonts follow the language. |
| The voice sounds choppy, changes between lines, or swallows the first word | Rules for phrase splitting and pauses, one voice for the whole video, and a check that every clip starts with the right word. |
| Scenes look empty or generic | Each scene must list its detail items one by one, in four depth layers, with minimum counts (26 items per scene, 40 for wide shots). Every scene has a named hero drawn in detail. |
| The video looks like generic vector art, not the style you picked | A style card (palette, line, texture, forbidden things, on-screen text rule) is written from the chosen style's own file. Characters are drawn from one sheet with layered parts and expressions, so they stay the same in every scene. A style proof, one scene plus the character sheet, is shown next to the style sample before the rest is drawn. |
| The video feels flat or silent, or music buries the voice | A Sound stage plans background music, ambience and sound effects per scene, ties each effect to a visible action and a time, and the mix keeps the voice on top. |
| Pictures, subtitles and voice drift out of sync | Scene length must match voice length within 0.3 seconds, and all scenes share one size, frame rate and encoder so they join without re-encoding. |
| A voice that cannot be used commercially is picked by mistake | The voice dialog shows, per option, what it needs and whether commercial use is allowed. A business video on a non-commercial route stops until you switch or accept the risk. |
| Legal, brand or licence problems found after publishing | The brief records the goal, KPI, approver and data class. There are two approval checkpoints, and a licence log for every image, music track and voice. |
| Checking takes too many tokens and too much time | A script runs the measurable checks and prints one PASS or FAIL line per stage. Detailed rules load only when a stage needs them. |

## How the pipeline works, stage by stage

Claude works in a folder `work/<slug>/` with one sub-folder per stage and a `manifest.json` that records each stage's status and approvals.

| # | Stage | What happens | What you get | Passes when |
|---|-------|--------------|--------------|-------------|
| 0 | **Brief** | Decide what the video is for. | `00_brief/brief.md` | Goal and one KPI, audience, call to action, runtime, aspect ratio, language, tone, voice, sound, build method and style, asset source, licence plan, approver and data class are written down. The voice, the sound source, the build method and style, and the asset source are each picked from a choice dialog (see below); the voice choice records the provider, key source and commercial-use status. The chosen style becomes a style card, `00_brief/style.json`. |
| 1 | **Facts** | Collect what is true and where it came from. | `01_news/facts.md` | Each fact has an id, source URL and date. Key facts have two or more sources. |
| 2 | **Script** | Write numbered lines that fit the runtime. | `02_script/script.md` | Every line cites fact ids and carries an emotion, which the voice stage delivers as far as the chosen voice allows. Approval A (brand or legal) is done if the brief names an approver. |
| 2b | **Storyboard** | Plan each scene: camera, hero, acting, expression, on-screen text, and every detail item in four layers (far, mid, near, foreground and effects). Draw up the character sheet. | `02_script/storyboard.json`, `00_brief/characters.json` | Every script line is in exactly one scene. Every scene meets the detail minimums. Every part of every character has its own layer order, heroes have 5+ expressions, and on-screen text follows the style's rule. |
| 3 | **Reading** | Rewrite the script as spoken form for the voice, by language rules. | `03_reading/reading.md` | Thai: no digits, Latin letters or abbreviations. English: numbers written as words. Chinese: no Latin letters. Brand and product names follow the pronunciation list. |
| 4 | **Voice** | Make one clip per line with the chosen TTS. | `04_voice/line_NN.wav`, `durations.json` | One voice throughout, no clipping, no silence over 1.5 s, no click at the joins, and a one-line test approved first. |
| 5 | **Map** | Draw maps for places named in the script. | `05_map/*.png` | Only named places appear, and Thai labels match the script spelling. |
| 6 | **Scene** | Draw and render each scene with the engine chosen in the brief, starting with a style proof. | `06_scene/scene_NN.mp4`, `06_scene/preview_NN.png` | Scene length matches voice length. Every detail item is drawn. Heroes and items are checked up close. Each preview is checked for palette, text contrast and empty areas. You approve the style proof before the other scenes are drawn. Approval B (rough cut) is done before the full render. |
| 7 | **Sub** | Make subtitles from the script text. | `07_sub/subs.srt` | At most 2 lines per cue (Thai 44, English 42, Chinese 18 characters per line), no overlap, timing matches the voice. |
| 7b | **Sound** | Plan and source background music, ambience and sound effects. Each effect is tied to a scene and a time. | `07_sound/cues.json` and audio files | Every scene has music or ambience. Every cue is inside its scene. Every file exists, covers its scenes and is listed in `licence.md`. |
| 8 | **Mix** | Combine voice, ducked music, ambience and sound effects. | `08_mix/final.mp4` | About -14 LUFS, true peak under -1 dB, no clipping. |
| 9 | **QA** | Review the finished video. | `09_qa/qa_report.md` | Zero open fails. Each fail names the stage to loop back to. |
| 10 | **Publish** | Prepare the release. | `10_publish/publish.md` | Title, description, thumbnail, subtitles, tracking links, AI-voice disclosure and licence log are complete. |

### Rules that run through every stage

- **Gate first.** A stage that fails its gate is fixed inside that stage. It never moves on.
- **Loop-back.** A late problem is traced to the earliest stage that caused it, and work restarts there. The final mp4 is never patched to hide an upstream error. For example, a wrong pronunciation goes back to stage 3, a wrong fact goes back to stage 1.
- **Scene detail is never traded away.** Scene detail minimums apply to every scene on every run, including when saving tokens.
- **Recheck mode.** Point the pipeline at an existing video and it reruns every gate from stage 1 and reports the earliest failing stage.

## If a run stops

Every stage writes its output to disk before the next one starts, and every scene is its own file, so a stop loses nothing: a usage limit, a closed window or a crash. To continue, open a new session, name the work folder and ask Claude to resume. It runs `python scripts/gate.py status work/<slug>` (which lists the stage files that exist and the next stage), then carries on from there and re-renders only scenes that are missing or fail their gate.

A usage limit stops Claude until it resets, and a skill cannot wake itself. If you want the run to continue by itself after the reset, schedule a task for that time with the prompt "Resume the VideoPipeline run in work/<slug>" (for example with the scheduled tasks of the Claude app or the `/schedule` skill). This is untested here, and a scheduled run still needs the tools and permissions of your own setup.

## Running without constant approvals

Claude never picks a choice for you. Topic, audience, goal, call to action, language, engine, format, length, style, voice, sound, artwork, run mode and captions are asked first (or taken from your own words in the request), recorded in `00_brief/choices.json`, and checked by `gate.py` before any stage runs.

The pipeline asks all its questions at the start: voice and its details, sound source, build method and run mode. For VoxCPM2 it also renders three candidate voices (1, 2, 3) for you to pick. After that it runs to the end. It stops only for a gate that keeps failing, a licence or commercial-use block, a missing key or tool, and approvals A and B when the brief names an approver. Doubtful calls it would otherwise ask about (a VoxCPM2 line, a name's pronunciation, music mood) are listed under "Please spot-check" in the final report. If you prefer to hear or see certain steps, choose "pause at checkpoints" and name them.

To keep shell prompts rare, the skill works only inside `work/<slug>/`, edits files with the Edit tool instead of shell heredocs, runs repeatable work through fixed commands, and never deletes files (it overwrites or writes a new name).

The permission prompts you still see come from your own Claude Code setup and hooks, not from this skill. The skill never changes them. If you want fewer, these are your choices:

1. Run `/fewer-permission-prompts`. It scans your past sessions and proposes an allowlist of common safe commands. Review it before accepting.
2. Add narrow allow rules in `.claude/settings.json`, for example `"permissions": {"allow": ["Bash(ffmpeg:*)", "Bash(ffprobe:*)", "Bash(python skills/VideoPipeline/scripts/gate.py:*)"]}`. Keep them narrow: avoid blanket `python` or `rm` rules.
3. Pick a permission mode that asks less in the app's mode picker, if you accept what that mode allows.
4. Safety hooks, such as the gstack destructive-command guard that asks before deletes outside the session folder, are your own tools' safety nets. Keep them unless you are sure. This skill avoids triggering them.

## Scripted gates

`scripts/gate.py` checks what a script can measure, so Claude does not need to read files or logs.

```powershell
python skills/VideoPipeline/scripts/gate.py work/my-video              # all stages with files
python skills/VideoPipeline/scripts/gate.py work/my-video voice sub     # chosen stages (names or numbers; a named stage fails if its output is missing)
python skills/VideoPipeline/scripts/gate.py preflight work/my-video     # tools, packages, font and key the chosen engine and voice need
python skills/VideoPipeline/scripts/gate.py flat scene_03.png           # empty area of 1/8 frame or more
python skills/VideoPipeline/scripts/gate.py sheet final.mp4 sheets      # contact sheets, 9 frames each
python skills/VideoPipeline/scripts/gate.py palette scene_03.png style.json   # share of pixels near the style palette
python skills/VideoPipeline/scripts/gate.py contrast scene_03.png 0.1,0.05,0.4,0.08 --large   # text contrast in a box
```

Output is one line per check:

```
PASS facts: 12 facts (2+ sources for key facts: check by hand)
FAIL board: scene 2 (normal) near 3<8, total 21<26
GATE: 7 pass, 1 fail
```

It checks fact ids and URLs, script citations, scene-detail counts and line coverage, digits and Latin letters in the reading text, voice clipping, silence, duration, abrupt line ends and stray or missing words at line ends (from an ASR transcript you supply), scene length against voice, subtitle length and overlap, sound cue coverage, timing and licence entries, loudness and how loud SFX, music and ambience are against the voice while speech plays, approvals A and B and the style proof answer recorded in `manifest.json`, the publish pack (title, description, AI disclosure, thumbnail, SRT, UTM links, licence log), and the `look` stage: style card and character sheet fields, each scene's acting, expression and on-screen text against the style's rule, and each preview's palette, text contrast and empty areas. It cannot judge name pronunciation, joins between clips, Thai word breaks, tone, picture quality, or whether a drawing looks like the chosen style, so those stay manual. It needs Python 3.9+ and ffmpeg; `flat`, `palette`, `contrast` and the `look` stage also need Pillow and numpy. File formats are in [`references/formats.md`](skills/VideoPipeline/references/formats.md).

## Sound: music, ambience and effects

Sound has three layers: **background music** (instrumental, matching the story's mood), **ambience** (the quiet sound of the place) and **sound effects** (short sounds on visible actions). At the start, Claude asks where each comes from, and every option shows whether commercial use is allowed.

| Source | Commercial use |
|---|---|
| Generated in code (synth, ffmpeg or the engine's own audio) | Yes, no third-party licence |
| Your own or purchased files | Depends on the licence; it is logged |
| Free-library tracks | Depends on each track: some need credit or forbid commercial use |
| AI music or sound generator | Depends on the service and plan; free plans can be non-commercial |

Cues go in `07_sound/cues.json`, and every file is listed in `licence.md`. The mix ducks music under the voice and checks loudness at -14 LUFS. Sound effects are mixed at `sfx_gain` 0.6 by default (40% lower than the file as supplied), and `gate.py mix` checks by loudness, while speech plays, that effects sit at least 10 dB under the voice and music and ambience at least 12 dB. Change `sfx_gain` in `cues.json` if you want them quieter or louder. Details are in [`references/sound.md`](skills/VideoPipeline/references/sound.md).

## Choosing how to build the scenes

The brief records a build method. You pick the engine first. Then Claude opens only that engine's style catalog (`styles-<engine>.md`, every look the engine has, in families). It lists every family with its count and asks which family fits; then it lists every style in that family with a direct preview link and a link to its style file, offers the three or four best fits as buttons, and you can also type any name or number from the list. So the dialog's four-button limit never hides a style. Catalog sizes: explainer-video 132 styles in 8 families, weilanx 35 art styles in 7 families plus 10 house styles and 3 narration grammars, bang-motion 6 explainer styles, 10 style directions and 19 concepts, claude-shorts-skills 4 skills with 6 looks, cpp-3d-styles 630 styles in 15 families. The five candidates:

| Engine | Best for |
|---|---|
| [bang-motion](https://github.com/bangtutorial/bang-motion) | Brand promos, product demos, openers, kinetic text |
| [weilanx-claude-videos](https://github.com/Azure12355/weilanx-claude-videos) | Dense hand-drawn explainers timed to subtitles |
| [explainer-video](https://github.com/doorlessai/explainer-video) | The widest menu of recognisable YouTube styles |
| [claude-shorts-skills](https://github.com/fahniazz/claude-shorts-skills) | Vertical 9:16 character story shorts |
| [cpp-3d-styles](https://github.com/petergpt/cpp-3d-styles) | 3D films rendered in C++ from 630 styles, 16:9; needs a C++20 compiler |

Each engine also has a short playbook (entry point, inputs, quality rules, pitfalls, Thai and Chinese font notes) that Claude follows when it builds the scenes, and it uses the engine's own installed skill when there is one. Only the chosen engine's playbook is read. Examples: [`engine-bang-motion.md`](skills/VideoPipeline/references/engine-bang-motion.md), [`engine-explainer-video.md`](skills/VideoPipeline/references/engine-explainer-video.md).

Whichever engine is chosen, the pipeline rules still apply: one mp4 per scene in a shared format, scene length equal to voice length, and the full scene-detail minimums. Details are in [`references/build-method.md`](skills/VideoPipeline/references/build-method.md).

With Weilanx the first question is the kind of look: Art style (recommended), House style or Narration grammar. The recommended art style is **2016 Shinkai light**.

## Matching the chosen style

Counting detail items does not make a video look like the style you picked. Five steps do, in [`references/look.md`](skills/VideoPipeline/references/look.md):

1. **Style card.** After you pick a style, a subagent reads its style file and sample and Claude writes `00_brief/style.json`: palette as hex colours, line, texture, forbidden things, whether any words may appear on screen, and whether the style's own samples use generated art or code-drawn art.
2. **Asset source.** You choose how the art is made: drawn in code (free, plainer than styles whose samples use generated illustrations), generated illustrations with the background removed (you name the generator; its terms decide commercial use), or files you supply. If the style's sample is generated art and you choose code, the gate stays red until you accept the lower quality.
3. **Character sheet.** Each recurring character has a list of parts in back-to-front order, 30 or more for a hero, 5 or more expressions, a head-to-body ratio, and a note saying whether hair sits behind or in front of the body. Scenes draw from that one sheet.
4. **Storyboard fields.** Each scene has acting, expression and the list of readable text with a box for each. A style that allows no words allows none on screens and signs either.
5. **Style proof.** Before the other scenes are drawn, you see the style sample, one proof scene and the character sheet side by side. This is the one planned stop in run-to-the-end mode, and you can switch it off at the start.

The gate catches missing fields, off-palette colour, text that is hard to read and empty areas. It cannot tell whether a drawing looks like the style: the palette is broad, so a generic drawing can still pass. That judgement stays with the style proof.

## Looking at styles in the browser

In the Claude desktop app, style galleries, previews and source articles open in the built-in browser (or Claude in Chrome if you ask), so you can look before you choose. Sessions without a browser give you the links.

## House standard

`skills/VideoPipeline/references/house-standard.md` holds the quality rules for every video: highest picture and sound quality, a main character that stands out with well-drawn supporting characters, 3D backgrounds with 2D characters on claude-shorts-skills, clear speech at -14 LUFS with on-time effects, commercial-use music and effects, 1080p for everything shown to you (drafts included), phone-readable on-screen text, 3D objects that interact with the 2D hero on claude-shorts-skills, and fully detailed characters drawn for the video. It answers no question for you. Stage 9 reports each rule, and publishing is blocked until every one passes. Edit the file to set your own standard.

## Script language

Claude asks for the language first, because the voice options depend on it. It is saved as a `language: th`, `en` or `zh` line in the brief, and the scripted gates read it.

| | Thai | English | Chinese (Mandarin) |
|---|---|---|---|
| Reading rule | No digits, no Latin letters | Numbers as words, no Thai or Chinese characters | No Latin letters, digits allowed |
| Subtitle line limit | 44 | 42 | 18 |
| Font | Sarabun | Brand font or clean sans | Noto Sans SC or brand font |
| Voices | Microsoft Thai neural, VoxCPM2, Google, ElevenLabs (check) | VoxCPM2, Google, ElevenLabs | VoxCPM2, Google (check), ElevenLabs |

Language support was checked in December 2026 and provider lists change, so Claude opens the live list before offering a voice marked "check". Details: [`references/language.md`](skills/VideoPipeline/references/language.md).

## Voice options

After the language, Claude shows a choice dialog for the voice. Only voices that support the language are offered. Each option says what it needs and whether commercial use is allowed.

| Voice | Needs | Commercial use |
|---|---|---|
| Google TTS (Chirp 3 HD or Gemini TTS) | API key or Google Cloud credentials | Yes, as a paid Google Cloud service (confirm the current terms) |
| ElevenLabs | API key | Paid plans only. The free plan is non-commercial and requires credit in the title |
| Microsoft Thai neural: male (Niwat) or female (Premwadee), you pick | Azure AI Speech key and region, or the free edge-tts route | Only through Azure AI Speech. The free edge-tts route has no official commercial terms: test or personal use only |
| VoxCPM2 (local) | Nothing, runs on your PC. After choosing it you pick a voice character: A adult man, B adult woman, C boy or D girl | Yes (Apache-2.0). Label the narration as AI-made, and clone only a voice you may use |

API keys are read from environment variables (`GOOGLE_TTS_API_KEY`, `ELEVENLABS_API_KEY`, `AZURE_SPEECH_KEY` and `AZURE_SPEECH_REGION`) and are never written to a project file. Choosing Google TTS or ElevenLabs always asks for the key: you get a one-line PowerShell command that takes it with hidden input and saves it as a user environment variable (stored in plain text on your PC), or you can paste it into the text field, which keeps it in the chat history. With either one Claude picks two voices that suit the clip, and you listen and decide. If the video is for business and the chosen route is non-commercial, the pipeline stops and asks you to switch or accept the risk. Voices that do not handle long text well (Niwat and other local models) get hand-split phrases with set pauses; For VoxCPM2, Claude renders three candidate clips (1, 2, 3) of your chosen character for you to listen to; the one you pick is cloned for all lines, and every clip is checked for a swallowed first word. Terms change, so confirm them before publishing. See [`references/voice-choose.md`](skills/VideoPipeline/references/voice-choose.md).

## Install

In Claude Code:

```
/plugin marketplace add boomdmc/VideoPipeline
/plugin install VideoPipeline@videopipeline
```

Then ask Claude to run the VideoPipeline skill on a topic, or to recheck an existing video folder.

## What is in this repository

```
skills/VideoPipeline/
  SKILL.md                    short core: stages, gates, scene-detail rule, token rules
  references/
    scene-rules.md            storyboard and scene detail, item craft, hero rule, checks
    sound.md                  music, ambience and effects: source choice, cues, mixing
    voice-choose.md           voice chooser, API-key handling, commercial-use status
    house-standard.md         rules applied to every video
    voice-phrasing.md         Thai phrase splitting and pauses (Microsoft Thai neural and other local voices)
    voxcpm2.md                VoxCPM2 setup and fixes
    build-method.md           how to choose a scene engine, rules for driving any engine
    engine-*.md               one playbook per engine (bang-motion, explainer-video, weilanx, shorts, cpp-3d)
    styles-*.md               every style of one engine, in families, with link patterns (read only for the chosen engine)
    language.md               English, Thai and Chinese: reading rules, subtitle limits, fonts, voices
    look.md                   style card, asset source, character sheet, style proof
    formats.md                file formats read by gate.py
  scripts/gate.py             scripted gates, look checks, flat-area, palette and contrast checks, contact sheets
  scripts/win_binary_stdout.h  Windows fix for C++ frame output (cpp-3d-styles engine)
```

Claude reads the core file on every run and a reference file only when a stage needs it, once per video. Only the voice file that matches the chosen voice is read. Engine research is handed to subagents that return a short summary, so raw READMEs stay out of the main context. Rough estimates from character counts, not measured with a tokenizer: the text loaded at the start is about two thirds of the original single file (about 3,400 against 5,200 tokens), but a full run that reads every reference it needs is about twice that file (about 10,400 to 11,200 tokens), because the pipeline now does much more (choosers, sound, scripted gates, style matching). The saving is meant to come from elsewhere: checks done by script instead of read by Claude, and far fewer images viewed. That saving has not been measured on a real video.

## License

[MIT](LICENSE). The scene engines, voices and sound sources you choose have their own licences; the pipeline records them in `licence.md` for each video.

## Limits

- Estimated cost of the skill text, from character counts and not a tokenizer: about 3,900 tokens always loaded and about 13,000 to 15,000 for a full run including the references it reads (the original single-file skill was about 5,200, so the skill text itself is now larger because of the added features). Savings come from viewing fewer images and from scripts doing the checks, and those are not yet measured on a real video.
- Language support for voices and engines was read from their docs, not tested. Thai and Chinese text in the engines needs a font that has the glyphs.

- `gate.py` was tested on small synthetic projects, not yet on a full real video.
- Whether a chosen engine can read scene items from `storyboard.json` must be checked when the engine is chosen.
- The `look` checks are only as good as their inputs: the palette is taken from the style's own file, text contrast needs a tight box around the text on a settled frame, and none of it replaces looking at the style proof.
- Styles whose samples use generated art look plainer when drawn in code.
- No API keys are stored here. Provide your own TTS keys at run time.
- Voice, image and music licences are yours to confirm; the pipeline records them but does not grant them.
