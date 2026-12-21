# Build method (choose in stage 0, used in stage 6)

Read once at stage 0. The user has four candidate engines for drawing and rendering scenes. Do not pick from this table alone: **read each repo first, then let the user choose a style from options that carry direct links.** Summaries come from the READMEs (checked 2026-12-18); all four are MIT-licensed. Repos change, so use the live README.

| Engine | Makes, and best for | Preview link | Style or skill file |
|--------|--------------------|--------------|---------------------|
| [bang-motion](https://github.com/bangtutorial/bang-motion) | One `index.html` (HTML, CSS, GSAP, optional Three.js) that plays like video: openers, promos, SaaS demos, kinetic text, explainers. 16:9 or 9:16, optional voice-over sync, frame-by-frame MP4 export. **Brand and product content.** | `https://github.com/bangtutorial/bang-motion#style-gallery`, or an image like `.../blob/main/docs/gallery/01-grainy-gradient.jpg` | `.../blob/main/SKILL.md` and `references/` |
| [weilanx-claude-videos](https://github.com/Azure12355/weilanx-claude-videos) | Remotion + React + SVG: hand-drawn and pixel-art explainers, 8 style kits (black-gold, tactical HUD, lamplight history, warm-paper desk, halftone case file, others), procedural music and SFX, animation locked to subtitles. Mostly Chinese-language examples. **Dense hand-drawn, subtitle-timed explainers.** | `https://github.com/Azure12355/weilanx-claude-videos#style-gallery`, or an image like `.../blob/main/docs/assets/styles/blackgold.jpg` | Recipe cards `.../blob/main/styles/README.md`; kits in `src/library/<kit>/` |
| [explainer-video](https://github.com/doorlessai/explainer-video) | 132 Three.js, WebGL and Canvas templates: 100+ recreating known explainer-channel looks, 32 for SaaS, CLI demos and Shorts. Local 1080p MP4 with voice, captions, sound and automatic overlap QA. **The widest style menu.** | Live gallery `https://doorlessai.github.io/explainer-video/`; card image `.../cards/<style>.webp` | `https://github.com/doorlessai/explainer-video/blob/main/styles/<style>/STYLE.md`; all styles in `.../styles/INDEX.md` |
| [claude-shorts-skills](https://github.com/fahniazz/claude-shorts-skills) | Four skills for vertical shorts: `cartoon-3d-short`, `captions`, `minecraft-shorts`, `minecraft-story`. three.js inside Remotion. **9:16 character story shorts.** | Demo clips (YouTube links) in the README | `https://github.com/fahniazz/claude-shorts-skills/blob/main/skills/<skill>/SKILL.md` |

## How to choose

1. Read the brief: goal, audience, aspect ratio, runtime, tone, brand rules.
2. Read each candidate's README gallery and the one style file per shortlisted look, not whole repos. Give this to one subagent per engine, each returning at most 10 lines (style names, preview link, style-file link, palette hex list, whether the sample art is generated or drawn in code, the style's text-on-screen rule, one-line fit), so raw READMEs never enter the main context.
3. Show the user 2-3 options. **Every option carries its own links** (see below).
4. The user picks. Record in `brief.md`: engine, style, repo commit hash, extra installs. Write the style card `00_brief/style.json` and ask the asset source (`references/look.md`).
5. The style proof at the start of stage 6 (`references/look.md`) is the trial scene. If it fails the checks below or the user rejects it, go back to step 3.

## Links for each option

A style name alone is not enough to choose from. Each option needs a **preview link**, the **style or skill file link**, and one line on why it fits this brief.

- Write full URLs inside the option text. The choice dialog may not render links or show earlier messages. Also list the options with clickable links in a message just before the dialog.
- Open every link first. Never offer a style whose link you have not checked.
- Example: `Storybook Paper-Cut Animation. Preview: https://doorlessai.github.io/explainer-video/cards/teded-editorial-cutout.webp  File: https://github.com/doorlessai/explainer-video/blob/main/styles/teded-editorial-cutout/STYLE.md  Fits: warm, editorial, calm explainer.`

## The chosen engine must still meet the pipeline

- One mp4 per scene, same size, fps and encoder, joinable with concat `-c copy`. Single-page engines need frame-by-frame export per scene.
- Scene length equals voice length within 0.3 s, never shorter.
- Thai text renders correctly (Sarabun or the brand font). Test a line with tone marks before building.
- **Scene detail rules are not relaxed by any engine.** If an engine's own rules or starter give fewer items than `references/scene-rules.md`, the pipeline rule wins. Check that the engine can draw from `storyboard.json`; if not, write a small loader.
- Every font, image, music and sound asset the engine bundles or generates goes into `licence.md`. MIT covers the code, not necessarily the assets.
- Use the engine's own QA (for example overlap checks) in addition to stage 9.
