# Engine playbook: claude-shorts-skills

Checked on 2026-12-21 by reading the repo's own docs, not by running it. Re-check when the repo changes. Common rules for all engines are in `build-method.md` ("Driving the engine").

- 9:16 only, 55-70 s. Needs Node 20+, Remotion with `@remotion/three`, `three@0.170.0`; keep the project path short. Input: `SCRIPT.md` table (`| # | Beat | Narasi | Gambar |`) with a `Language:` line, the voice wav and `words.json` (word times from any STT). Draft a scene with `render_draft.mjs <Comp> out.mp4 --range a-b`; final only with `render_final.mjs` (plain `remotion render` drops effects).
- No captions or labels in the picture (captions come as a separate clip). Pipeline exception: map labels and in-world sign text are allowed; only captions and title labels are banned. Captions question: "SRT file" or "none". SFX must be recordings, not synthesized, so remove "generated in code" from the sound options (`forbid`). Keep subjects inside the Shorts safe zone. It has its own gates (`fx_gate`, `short_qa`, phone and sound-off tests).
- Thai: word matching drops Thai characters and caption fonts have no Thai glyphs (`--font`); not verified.
