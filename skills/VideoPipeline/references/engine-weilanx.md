# Engine playbook: weilanx-claude-videos

Checked on 2026-12-21 by reading the repo's own docs, not by running it. Re-check when the repo changes. Common rules for all engines are in `build-method.md` ("Driving the engine").

- Reuse the style kit in `src/library/<style>/` with its fixed palette (for example blackgold, desk); each skill writes a Remotion project. Voice wav plus SRT become `cues.json` (`npm run cues`); everything is locked to subtitles. Turn the engine's caption layer off: stage 8 burns the captions once, ships only the SRT, or (with `captions: none`) neither. Every scene needs one hero visual plus one helper element. Export `npm run export -- <ep>` (1920x1080, 30 fps). Only single frames are documented (`remotion still`); try `--frames=a-b` for scene ranges, else cut by ffmpeg.
- Chinese first: bundled fonts have no Thai. Swap a Thai font into `fonts.ts`; subtitle limits are character counts (18 for blackgold), and word timing by character position is unreliable for Thai.

## Flat illustration recipe ("modern flat 2026", drawn in code)

House rules and `scene-rules.md` override this recipe: characters need 3+ light levels, hands with fingers and clothes with folds (H9), and every scene its full item minimums. "One hero plus one helper" above is the engine's habit, not the limit.

From the Nanotyrannus run (React + SVG in Remotion). The user rated its drafts "detailed and cute". Read from the code and two stills, not rendered by this skill. Use it when the style card says flat, or the user wants a light, friendly look.

- **One palette object** (`F`) for the whole film: warm cream wall and floor, navy, coral, lavender, mustard, greens. No colour outside it (the `palette` gate checks the previews).
- **Solid colour blocks, no outlines.** Depth comes from darker and lighter tones (3 or more levels), not a stroke. Faces and small marks may use navy.
- **Grain by seeded stipple:** 2 px square dots, density a gradient of position (`dens(x, y)`), positions from Remotion `random(seed + i)` so every frame is identical (no flicker). Plus one faint full-frame noise layer set to multiply.
- **Large soft blobs** (pink, lavender circles with stipple) behind the hero for depth; a blob is background, not one of the scene's counted items.
- **Few heroes, drawn well:** a face with an expression, a pose that tells the beat, a contact shadow. Frame the shot with a plant on each side; plants and hair sway a little (a sine of the frame number).
- **One shared kit file** (`flatkit`): the colour object, `Stipple`, `Grain`, and reusable parts (plant, cat, woman, skeleton, window, lamp). Scenes only compose them. Scene data comes from `storyboard.json` (on-screen text as a box in frame fractions).
- **Text:** a navy sticker label turned about -1.5 degrees with a soft shadow, white Sarabun 800, only where H7 puts text. Up to 180 s burned captions are H7's black box (`scripts/subs_ass.py`), not the engine's own pill.
- **Known faults in the drafts, so check them:** the sticker covered the window and sun, the caption touched the pot rims, and the held prop (laptop, keyboard) was drawn rougher than the animal and person. The gate cannot see these; look at the preview.

The recipe card the code cites is `styles/艺术风格/06_卡通与动画/16_2026_当代扁平插画/配方卡.md` in the weilanx repo (with `场景代码.js` and `预览.jpg`). Read it before building a flat look; this section only records what the Nanotyrannus run did with it.
