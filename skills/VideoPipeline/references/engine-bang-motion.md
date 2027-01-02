# Engine playbook: bang-motion

Checked on 2026-12-21 by reading the repo's own docs, not by running it. Re-check when the repo changes. Common rules for all engines are in `build-method.md` ("Driving the engine").

- Start from the style's starter in `assets/`: Cartoon Collage = `starter-explainer-kartun.html`, Kartun panggung = the panggung starter. One `index.html` plus GSAP, autoplay; `?debug=1` shows a scrub bar.
- Collage art is generated flat cutouts (one style prompt per batch, thick brown outline, background removed) on cream paper with grain: choose the generated asset source or it will look plainer. Panggung is code-drawn vector: jointed puppets, at least 10 moving objects per scene, camera zoom 1.08 to 1.95, flat fills with no outline or grain, generated head plus vector body. House rules override the engine look: its repo draws no captions, but H7 applies (`text_on_screen: free`, ask the captions question as usual), and characters still need 3+ light levels and hands with fingers (H9) and every scene its `scene-rules.md` minimums.
- Export: `scripts/export-frames.mjs` (puppeteer, 1920x1080, no audio, no per-scene range, 9:16 needs an edit). Long videos: one HTML per scene, so a fix re-renders one scene. Mux the voice with ffmpeg. QA: `snap.mjs` contact sheet and its grep checks for forbidden patterns.
- Thai: its font stack is Latin and `say()` splits on spaces, so add a Thai font and use `Intl.Segmenter`; minimum text 30 px (body 44) with extra line height.
- 3D scenes (Three.js): read `realism-3d.md` (H28 and H29; realism is on for every look).
