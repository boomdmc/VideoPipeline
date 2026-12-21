# Engine playbook: explainer-video

Checked on 2026-12-21 by reading the repo's own docs, not by running it. Re-check when the repo changes. Common rules for all engines are in `build-method.md` ("Driving the engine").

- Flow: write `index.html` with `ExplainerStage`, then `node core/render/readcheck.mjs <html> --aspect both`, then `node core/build-film.mjs <html> --aspect 16:9 --fps 30 --out x.mp4`. One aspect per run. `build-film` makes its own voice: use `--no-voice` and mix yours with `mix_master.py --voice <wav>`, then `render-video.mjs --audio`. Stage 8 needs per-layer stems (`sound.md`): if `mix_master.py` does not write them, build them with ffmpeg and mix from them. There is no start-time flag, so use one HTML per scene or the full render plus ffmpeg cuts.
- Code rules from its demo: pure function of `t` (seeded `createRng`, never `Math.random`), one shared character function with pose inputs used in every shot, hinged cutout parts, irregular Bezier contours with a second cut shape for shade, a stationary grain canvas drawn last, multiplane parallax, readcheck-registered text only, content inside `st.safe`.
- Thai: its font stack has no Thai font; set `family` to an installed Thai font in `st.drawText`. Thai line-breaking in readcheck is not verified.
