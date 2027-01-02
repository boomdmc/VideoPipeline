<div align="center">

<img src="docs/banner.svg" alt="VideoPipeline: gated news and marketing videos, from brief to publish" width="100%">

### A Claude plugin that makes a video the same careful way, every time.

**Facts → Script → Voice → Storyboard → Scenes → Subtitles → Sound → QA → Publish**<br>
Every stage has a pass/fail gate, and Claude never moves on until it passes.

[![License: MIT](https://img.shields.io/badge/License-MIT-22c55e.svg)](LICENSE)
![Claude Code plugin](https://img.shields.io/badge/Claude_Code-plugin-d97757)
![Languages: English, Thai, Chinese](https://img.shields.io/badge/languages-EN_%7C_TH_%7C_ZH-8b5cf6)
![Output: 1080p or higher](https://img.shields.io/badge/output-1080p%2B-0ea5e9)
![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-3776ab)

[Quick start](#-quick-start) · [Why](#-why-videopipeline) · [How it works](#-how-it-works) · [Engines](#-scene-engines) · [Voices](#-languages-and-voices) · [Gates](#-scripted-gates) · [Limits](#-limits)

</div>

---

## 🚀 Quick start

**1. Install** (in Claude Code)

```text
/plugin marketplace add boomdmc/VideoPipeline
/plugin install VideoPipeline@videopipeline
```

**2. Ask**

```text
Run the VideoPipeline skill. Topic: our Q3 product launch. 60 seconds, 16:9, English, for B2B buyers.
```

**3. Answer the questions.** Anything your request already says is skipped.

| Order | You choose |
|:---:|---|
| 1 | What the video is about, who it is for, its one goal and call to action |
| 2 | Script language, build engine, runtime |
| 3 | Video format (only what that engine can make) and art family |
| 4 | Style, voice, sound source, where the pictures come from |
| 5 | Run mode, subtitles: burned in, a separate SRT file, or none |

**4. Get the video.** Claude runs every stage to the end, stops only on a real problem, and hands you `final.mp4` with a report that lists what to spot-check.

### Codex and Antigravity

The same skill follows the open Agent Skills layout. Clone the repository, then copy it into place with one command (Python 3):

```powershell
git clone https://github.com/boomdmc/VideoPipeline
```

```powershell
python VideoPipeline/install.py codex
```

```powershell
python VideoPipeline/install.py antigravity
```

| Tool | Installed to | Start it |
|---|---|---|
| Codex | `~/.agents/skills/video-pipeline` | type `$video-pipeline`, or just ask for a video |
| Antigravity | `~/.gemini/config/skills/video-pipeline` | type `/video-pipeline`, or just ask for a video |

Add `--project <folder>` to install for one project only (`.agents/skills/`), and `--force` to update an older copy.
The paths come from each tool's documentation. **Not yet run inside Codex or Antigravity.**

> [!TIP]
> Already have a video folder? Ask Claude to **recheck** it. It reruns every gate and names the earliest failing stage.

---

## 💡 Why VideoPipeline

Built for marketing and communications teams, creators and agencies who need videos that are accurate, on brand and licence-safe, and who would rather review a plan than redo a finished video.

| Instead of this… | You get this |
|---|---|
| A wrong number reaches the final video | Every fact has an id, a source and a date. Every script line cites its facts. |
| Errors found at the end, everything redone | Gates catch a problem at the stage that causes it. You redo only what follows. |
| Text-to-speech misreads years and names | A "reading" stage writes them in spoken form before any voice is made. |
| Empty or generic scenes | Each scene lists its detail items in four depth layers (26 minimum, 40 for wide shots). |
| A video that ignores the style you picked | A style card, one character sheet, and a style proof you see before the rest is drawn. |
| Music buries the voice | The mix is measured: effects 10 dB and music 12 dB or more under speech. |
| A voice you may not use commercially | Each voice option shows whether commercial use is allowed. |
| Licence problems after publishing | A licence log for every image, track and voice, plus approval checkpoints. |

---

## 🧭 How it works

| 📝 Plan | 🎬 Make | ✅ Ship |
|:---:|:---:|:---:|
| **0** Brief<br>**1** Facts<br>**2** Script<br>**3** Reading<br>**4** Voice | **2b** Storyboard<br>**5** Map<br>**6** Scenes<br>**7** Subtitles<br>**7b** Sound | **8** Mix<br>**9** QA<br>**10** Publish |

A failed check sends the work back to the stage that caused it, then forward again.

Claude works in `work/<slug>/`, one folder per stage, with a `manifest.json` that records status and approvals.

<details>
<summary><b>Every stage: output and pass condition</b></summary>
<br>

| # | Stage | What you get | Passes when |
|:---:|---|---|---|
| 0 | **Brief** | `00_brief/brief.md`, `choices.json`, `style.json` | Topic, goal and KPI, audience, call to action, format, language, voice, sound, style, licence plan, approver and data class are recorded, and every choice came from you. |
| 1 | **Facts** | `01_news/facts.md` | Each fact has an id, source and date. Key facts have two or more sources. A company claim with no public page needs an owner sign-off. |
| 2 | **Script** | `02_script/script.md` | Every line cites fact ids and carries an emotion. You check the script and facts before any voice is made. Approval A if the brief names an approver. |
| 3 | **Reading** | `03_reading/reading.md` | Thai: no digits or Latin letters. English: numbers as words. Chinese: no Latin letters. |
| 4 | **Voice** | `line_NN.wav`, `voice_all.wav`, `durations.json` | One voice throughout, no clipping, no long silence, no cut-off word endings. |
| 2b | **Storyboard** | `02_script/storyboard.json`, `characters.json` | Planned on the real voice length. Every line is in exactly one scene. Every scene meets the detail minimums. |
| 5 | **Map** | `05_map/*.png` | Only places the script names, spelled as in the script. |
| 6 | **Scenes** | `scene_NN.mp4`, `preview_NN.png` | Length matches the voice, 1080p or higher, palette, contrast and empty areas checked. You approve the style proof first. |
| 7 | **Subtitles** | `07_sub/subs.srt` | At most 2 lines per cue, no overlap, timing matches the voice. |
| 7b | **Sound** | `07_sound/cues.json` | Every scene has music or ambience. Every file exists and is licensed. |
| 8 | **Mix** | `08_mix/final.mp4` | About -14 LUFS, true peak under -1 dB, voice on top. |
| 9 | **QA** | `09_qa/qa_report.md` | Zero open fails. |
| 10 | **Publish** | `10_publish/publish.md` | Title, description, thumbnail, subtitles, tracking links, AI-voice disclosure and licence log are complete. |

</details>

### Four rules that never bend

- 🚦 **Gate first.** A failing stage is fixed inside that stage. It never moves on.
- ↩️ **Loop back.** A late problem goes back to the stage that caused it. The final mp4 is never patched.
- 🎨 **Detail is never traded away.** Scene minimums apply on every run, including when saving tokens.
- 🙋 **Claude never picks for you.** Every choice is asked, or quoted from your own words.

---

## 🎬 Scene engines

You pick the engine first. Claude then opens only that engine's style catalog and lists every style with a preview link.

| Engine | Best for | Catalog |
|---|---|---|
| [bang-motion](https://github.com/bangtutorial/bang-motion) | Brand promos, product demos, kinetic text | 6 explainer styles, 10 directions, 19 concepts |
| [weilanx-claude-videos](https://github.com/Azure12355/weilanx-claude-videos) | Dense hand-drawn explainers timed to subtitles | 35 art styles, 10 house styles, 3 grammars |
| [explainer-video](https://github.com/doorlessai/explainer-video) | Recognisable YouTube styles | 132 styles in 8 families |
| [claude-shorts-skills](https://github.com/fahniazz/claude-shorts-skills) | Vertical 9:16 character story shorts | 4 skills, 6 looks |
| [cpp-3d-styles](https://github.com/petergpt/cpp-3d-styles) | 3D films rendered in C++ (16:9, needs a C++20 compiler) | 630 styles in 15 families |

<details>
<summary><b>Matching the style you picked</b></summary>
<br>

Counting detail items does not make a video look like your style. Five steps do ([`look.md`](skills/VideoPipeline/references/look.md)):

1. **Style card:** palette, line, texture, forbidden things and on-screen text rule, read from the style's own file.
2. **Asset source:** drawn in code, generated illustrations, or files you supply.
3. **Character sheet:** 30 or more parts for a hero and 5 or more expressions, so characters stay the same in every scene.
4. **Storyboard fields:** acting, expression and readable text for each scene.
5. **Style proof:** the style sample, one proof scene and the character sheet, side by side, before the rest is drawn.

The gate cannot tell whether a drawing looks like the style. That judgement stays with the style proof, which is yours.

</details>

<details>
<summary><b>House standard: quality rules for every video</b></summary>
<br>

[`house-standard.md`](skills/VideoPipeline/references/house-standard.md) holds the rules every video must meet:

- **Quality:** highest picture and sound, and **1080p for everything shown to you**, drafts included.
- **Clear story:** the subject of each scene is what you see first, and each scene reads within 1 second with sound off.
- **Comfortable to watch:** a quiet background, little text on screen, and no step or flow bar unless you ask for one.
- **Presenters:** a narrator or recurring character appears only where it belongs (opening, summary, teaching, a line about them, or a presenter format).
- **On-screen text:** phone-readable, never over a face or hiding the subject.
- **Sound:** clear speech at -14 LUFS, effects on time, music and effects licensed for commercial use.
- **Characters:** fully detailed and drawn for the video. On claude-shorts-skills: 3D backgrounds with 2D characters that interact with 3D objects.
- **3D realism:** 3D builds meet rules for models, light, camera and performance, and get PBR materials and film finishing by default, whatever the look (off only for a toy cartoon look) ([`realism-3d.md`](skills/VideoPipeline/references/realism-3d.md)).

Stage 9 reports each rule and publishing is blocked until all pass. Edit the file to set your own standard.

- **Composition:** every scene names its shot, layout and light; depth in three planes, motivated light, a colour script ([`composition.md`](skills/VideoPipeline/references/composition.md)).
- **Storytelling:** one question per video, a hook, turns and a payoff, shot sizes and camera moves with a reason ([`storytelling.md`](skills/VideoPipeline/references/storytelling.md)).
- **Long and vertical:** long videos get chapters and a chapter 1 proof; vertical clips are composed again from a long video, never cropped ([`cutdown.md`](skills/VideoPipeline/references/cutdown.md)).

</details>

---

## 🎤 Languages and voices

| | 🇹🇭 Thai | 🇬🇧 English | 🇨🇳 Chinese (Mandarin) |
|---|---|---|---|
| Reading rule | No digits, no Latin letters | Numbers as words | No Latin letters |
| Subtitle characters per line | 44 | 42 | 18 |
| Font | Sarabun | Brand font or clean sans | Noto Sans SC or brand font |
| Voices | Microsoft Thai neural, VoxCPM2, Google, ElevenLabs (check) | VoxCPM2, Google, ElevenLabs | VoxCPM2, Google (check), ElevenLabs |

| Voice | Needs | Commercial use |
|---|---|---|
| **Google Gemini TTS** (newest model, never Lite) | API key or Google Cloud credentials | ✅ As a paid Google Cloud service (confirm current terms) |
| **ElevenLabs** | API key | 💳 Paid plans only |
| **Microsoft Thai neural** (Niwat or Premwadee) | Azure AI Speech key, or the free edge-tts route | ⚠️ Only through Azure. edge-tts is for test or personal use |
| **VoxCPM2** (local) | Nothing, runs on your PC | ✅ Apache-2.0. Label it AI-made, clone only a voice you may use |

Sources for language support were read in December 2026, not tested. Provider lists and terms change, so check them before publishing.

<details>
<summary><b>API keys</b></summary>
<br>

Keys are read from environment variables (`GOOGLE_TTS_API_KEY`, `ELEVENLABS_API_KEY`, `AZURE_SPEECH_KEY`, `AZURE_SPEECH_REGION`) and are never written to a project file. Claude gives you a one-line PowerShell command that takes the key with hidden input and saves it as a user environment variable (stored in plain text on your PC). You can also paste it into the chat text field, which keeps it in the chat history. Details: [`voice-choose.md`](skills/VideoPipeline/references/voice-choose.md).

</details>

---

## 🔊 Sound

Three layers: **music**, **ambience** and **sound effects** tied to visible actions.

| Source | Commercial use |
|---|---|
| Generated in code (synth, ffmpeg or the engine) | ✅ No third-party licence |
| Your own or purchased files | Depends on the licence, which is logged |
| Free-library tracks | Depends on each track |
| AI music or sound generator | Depends on the service and plan |

Optional: [earshot](https://github.com/Leonxlnx/earshot) (MIT) renders sound effects and ambience in code, not music. Claude asks before installing it.

Details: [`sound.md`](skills/VideoPipeline/references/sound.md).

---

## ✅ Scripted gates

[`scripts/gate.py`](skills/VideoPipeline/scripts/gate.py) checks what a script can measure, so Claude does not have to read files or logs.

For the storyboard it checks scene detail, the size and position of each scene's declared subject, and that a presenter beside the subject is small and has a stated reason (`host_reason`).

It also checks subtitle timing and the final video's length, size and frame rate against the rendered scenes, and catches a clip or scene left behind by a changed line.

```powershell
python skills/VideoPipeline/scripts/gate.py preflight work/my-video     # tools, packages, font and key
python skills/VideoPipeline/scripts/gate.py status work/my-video        # what exists, what is out of date, what is next
python skills/VideoPipeline/scripts/gate.py work/my-video               # all stages with files
python skills/VideoPipeline/scripts/gate.py work/my-video voice sub     # chosen stages
```

```text
PASS facts: 12 facts (2+ sources for key facts: check by hand)
FAIL board: scene 2 (normal) near 3<8, total 21<26
GATE: 7 pass, 1 fail
```

> [!IMPORTANT]
> A gate pass is not the whole review. The script cannot judge name pronunciation, joins between clips, Thai word breaks, tone, picture quality, or whether a drawing looks like the chosen style. Check those by eye and ear.

<details>
<summary><b>Image helpers</b></summary>
<br>

```powershell
python skills/VideoPipeline/scripts/gate.py flat scene_03.png                 # large empty areas
python skills/VideoPipeline/scripts/gate.py sheet final.mp4 sheets            # contact sheets, 9 frames each
python skills/VideoPipeline/scripts/gate.py palette scene_03.png style.json   # share of pixels near the palette
python skills/VideoPipeline/scripts/gate.py contrast scene_03.png 0.1,0.05,0.4,0.08 --large   # text contrast
```

File formats: [`formats.md`](skills/VideoPipeline/references/formats.md).

</details>

---

## 🧰 Requirements

- **Python 3.9+** with Pillow and numpy
- **ffmpeg** and **ffprobe** (with libass to burn subtitles)
- **Node.js** for the web-based engines, or **clang++** for cpp-3d-styles

`gate.py preflight` lists what is missing before the long part of a run starts.

<details>
<summary><b>If a run stops</b></summary>
<br>

Every stage writes its output to disk before the next starts, so a usage limit, a closed window or a crash loses nothing. Open a new session, name the work folder and ask Claude to resume. It re-renders only scenes that are missing or fail their gate.

A skill cannot wake itself after a usage limit. You can schedule a task for the reset time with the prompt "Resume the VideoPipeline run in work/&lt;slug&gt;" (untested).

</details>

<details>
<summary><b>Fewer permission prompts</b></summary>
<br>

The skill works only inside `work/<slug>/`, uses fixed commands and never deletes files. The prompts you still see come from your own Claude Code setup, which the skill never changes. Your options:

1. Run `/fewer-permission-prompts` and review its proposed allowlist.
2. Add narrow allow rules in `.claude/settings.json`, for example `"Bash(ffmpeg:*)"`. Avoid blanket `python` or `rm` rules.
3. Pick a permission mode that asks less, if you accept what it allows.
4. Keep your safety hooks unless you are sure.

</details>

---

## 📁 Repository

```text
skills/VideoPipeline/
├── SKILL.md              short core: stages, gates, scene-detail and token rules
├── references/           loaded only when a stage needs them
│   ├── scene-rules.md    look.md          sound.md         formats.md
│   ├── voice-choose.md   voice-phrasing.md   voxcpm2.md    language.md
│   ├── house-standard.md build-method.md
│   ├── storytelling.md   composition.md   cutdown.md   other-agents.md
│   ├── realism-3d.md     collision-check.md
│   ├── engine-*.md       one playbook per engine
│   └── styles-*.md       every style of one engine
└── scripts/
    ├── gate.py                 the scripted gates
    ├── cutdown.py              a vertical clip project from a long video
    ├── subs_ass.py             subtitle backing and size for clips up to 180 s
    ├── loudness.py             -14 LUFS with constant gain and a peak limiter
    ├── collide.py              finds 3D props that pass into each other
    └── win_binary_stdout.h     Windows fix for C++ frame output
```

## 🚧 Limits

- `gate.py` was tested on small synthetic projects, **not yet on a full real video**.
- Language support for voices and engines was read from their docs, not tested. Thai and Chinese text needs a font that has the glyphs.
- Styles whose samples use generated art look plainer when drawn in code.
- Token savings are meant to come from scripted checks and fewer images viewed. They have not been measured on a real video.
- No API keys are stored here. Voice, image and music licences are yours to confirm.

## 📄 License

[MIT](LICENSE). The scene engines, voices and sound sources you choose have their own licences. The pipeline records them in `licence.md` for each video.
