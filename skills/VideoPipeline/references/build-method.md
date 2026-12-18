# Build method (choose in stage 0, used in stage 6)

Read at stage 0. The user has four candidate engines for drawing and rendering scenes. Do not pick from this table alone. **Open each candidate repo and read it first, then let the user choose a style.**

Summary below is from the READMEs, checked 2026-12-18. All four are MIT-licensed. Repos change, so re-read the live README.

| Engine | Makes | Strong for | Read before choosing |
|--------|-------|-----------|----------------------|
| [bang-motion](https://github.com/bangtutorial/bang-motion) | One `index.html` (HTML, CSS, GSAP, optional Three.js) that plays like video: openers, promos, SaaS demos, kinetic typography, bumpers, explainers (visual journalism, continuous action, cartoon collage). 16:9 or 9:16, optional voice-over sync, frame-by-frame MP4 export. | Brand, marketing and product content with a style derived from the brand. | `README.md` style gallery, `SKILL.md`, `references/` |
| [weilanx-claude-videos](https://github.com/Azure12355/weilanx-claude-videos) | Remotion + React + SVG episodes: hand-drawn and pixel-art explainers, 8 style kits (black-gold, tactical HUD, lamplight history, warm-paper desk, halftone case file, others), procedural music and SFX, animation locked to subtitles or beats. Mostly Chinese-language examples. | Dense, hand-drawn, subtitle-timed explainers with a ready component library and 50+ worked episodes. | `README.md` style gallery, `styles/README.md`, `.claude/` workflow skills, one sample episode |
| [explainer-video](https://github.com/doorlessai/explainer-video) | 132 Three.js, WebGL and Canvas templates: 100+ recreating well-known explainer channel looks (flat vector science, paper-cut storybook, stickman, and more) and 32 for SaaS launches, CLI demos and Shorts. Local 1080p MP4 with voice, captions, sound and automatic overlap QA. | The widest style menu; pick a look by channel style, then fill it. | Live gallery linked in the README, and `styles/<style>/STYLE.md` for each shortlisted look |
| [claude-shorts-skills](https://github.com/fahniazz/claude-shorts-skills) | Four skills for vertical shorts: `cartoon-3d-short` (2D characters in a 3D world), `captions` (word-synced green-screen), `minecraft-shorts`, `minecraft-story`. three.js inside Remotion. | 9:16 story shorts with characters and a narrative arc. | `README.md` demo clips, then `skills/<skill>/SKILL.md` |

## How to choose

1. Read the brief: goal, audience, aspect ratio, runtime, tone, brand rules.
2. Open the four READMEs and their galleries. Read only the gallery and the one style file per shortlisted look, not whole repos.
3. Show the user 2-3 candidates. **Every option carries its own direct links** so the user can open it and look before choosing (see "Links for each option" below).
4. The user picks. Record in `brief.md`: engine, style, repo commit hash, and any extra install.
5. Try one scene first. If it fails the checks below, go back to step 3.

## Links for each option

A style name alone is not enough to choose from. Each option must include:

- a **preview** link (live gallery, gallery image or demo clip), and
- the **style or skill file** link, and
- one line on why it fits this brief.

Write the full URLs inside the option text. The choice dialog may not render links and may hide earlier messages. Also list the same options with clickable links in a message just before the dialog. Open each link first; never offer a style whose link you have not checked.

| Engine | Preview link | Style or skill file |
|--------|--------------|---------------------|
| bang-motion | `https://github.com/bangtutorial/bang-motion#style-gallery`, or an image such as `https://github.com/bangtutorial/bang-motion/blob/main/docs/gallery/01-grainy-gradient.jpg` | `https://github.com/bangtutorial/bang-motion/blob/main/SKILL.md` and the `references/` folder |
| weilanx-claude-videos | `https://github.com/Azure12355/weilanx-claude-videos#style-gallery`, or an image such as `https://github.com/Azure12355/weilanx-claude-videos/blob/main/docs/assets/styles/blackgold.jpg` | Style recipe cards: `https://github.com/Azure12355/weilanx-claude-videos/blob/main/styles/README.md`. Style kit: `src/library/<kit>/` |
| explainer-video | Live gallery `https://doorlessai.github.io/explainer-video/`, and the card image `https://doorlessai.github.io/explainer-video/cards/<style>.webp` | `https://github.com/doorlessai/explainer-video/blob/main/styles/<style>/STYLE.md`. All styles: `.../styles/INDEX.md` |
| claude-shorts-skills | Demo clips (YouTube links) in `https://github.com/fahniazz/claude-shorts-skills#readme` | `https://github.com/fahniazz/claude-shorts-skills/blob/main/skills/<skill>/SKILL.md` |

Example option (explainer-video):
`Storybook Paper-Cut Animation. Preview: https://doorlessai.github.io/explainer-video/cards/teded-editorial-cutout.webp  File: https://github.com/doorlessai/explainer-video/blob/main/styles/teded-editorial-cutout/STYLE.md  Fits: warm, editorial, good for a calm explainer.`

Fit guide (a starting point, the live READMEs decide):
- News or explainer with many drawn elements and subtitle-driven timing: weilanx-claude-videos.
- Wide choice of recognised looks, or SaaS, CLI and Shorts: explainer-video.
- Brand promo, product demo, opener, kinetic text: bang-motion.
- Vertical character story: claude-shorts-skills.

## The chosen engine must still meet the pipeline

- Output one mp4 per scene, same size, fps and encoder, joinable with concat `-c copy`. Single-page engines need frame-by-frame export per scene.
- Scene length equals voice length within 0.3 s, never shorter.
- Thai text renders correctly (Sarabun or the brand font). Test a line with tone marks before building.
- **Scene detail rules are not relaxed by any engine.** If an engine's own rules or starter give fewer items than `references/scene-rules.md`, the pipeline rule wins.
- Every font, image, music and sound asset the engine bundles or generates goes into `licence.md`. MIT covers the code, not necessarily the assets.
- Check the engine's own QA (for example overlap checks) in addition to stage 9.
