# Engine playbook: claude-shorts-skills

Checked on 2026-12-21 by reading the repo's own docs, not by running it. Re-check when the repo changes. Common rules for all engines are in `build-method.md` ("Driving the engine").

- 9:16 only, 55-70 s. Needs Node 20+, Remotion with `@remotion/three`, `three@0.170.0`; keep the project path short. Input: `SCRIPT.md` table (`| # | Beat | Narasi | Gambar |`) with a `Language:` line, the voice wav and `words.json` (word times from any STT). Draft a scene with `render_draft.mjs <Comp> out.mp4 --range a-b`; final only with `render_final.mjs` (plain `remotion render` drops effects). Check a draft's pixel size before showing it: below 1080p it is for your own checks only (H6).
- The repo bans captions and title labels in the picture. House rule H7 overrides this: draw the headline and secondary label, set `text_on_screen: free`, and ask the captions question as usual (burned, or SRT file only). SFX must be recordings, not synthesized, so remove "generated in code" from the sound options (`forbid`). Keep subjects inside the Shorts safe zone. It has its own gates (`fx_gate`, `short_qa`, phone and sound-off tests).
- Thai: word matching drops Thai characters and caption fonts have no Thai glyphs (`--font`); not verified.
