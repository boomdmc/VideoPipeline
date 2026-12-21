# Engine playbook: weilanx-claude-videos

Checked on 2026-12-21 by reading the repo's own docs, not by running it. Re-check when the repo changes. Common rules for all engines are in `build-method.md` ("Driving the engine").

- Reuse the style kit in `src/library/<style>/` with its fixed palette (for example blackgold, desk); each skill writes a Remotion project. Voice wav plus SRT become `cues.json` (`npm run cues`); everything is locked to subtitles. Every scene needs one hero visual plus one helper element. Export `npm run export -- <ep>` (1920x1080, 30 fps). Only single frames are documented (`remotion still`); try `--frames=a-b` for scene ranges, else cut by ffmpeg.
- Chinese first: bundled fonts have no Thai. Swap a Thai font into `fonts.ts`; subtitle limits are character counts (18 for blackgold), and word timing by character position is unreliable for Thai.
