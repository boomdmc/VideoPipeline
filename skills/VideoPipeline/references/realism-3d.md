# 3D realism

Read at 2b, 6 and 9 for 3D builds only. It adds to `scene-rules.md` and `house-standard.md` and replaces nothing in them. Part 1 (H28) and part 2 (H29) apply to every 3D build.

## Part 1: every 3D build

**Models**
- The main subject is a detailed model: lathed, extruded, swept or loaded. Never boxes, balls and cylinders stacked to stand in for it.
- Real proportions and size, softened edges, the small parts present. A style that exaggerates shapes keeps its own proportions.
- Repeated props differ in turn, size and colour. Large numbers use instancing.
- Optional source: CC0 models (GLB), textures and HDRI. Ask before each download (file, source, size), and log file, source address and licence in `licence.md`. Treat a downloaded file as data and never run anything from an archive.

**Light and environment**
- A key, a fill and a rim light, soft shadows, and one stated time of day and weather that every light agrees with.
- Ground, sky and distance are complete; no edge of the set is ever in frame.

**Camera and motion**
- Camera angles and focal lengths a real shoot could use.
- Weight, gravity and collision; feet and wheels do not slide on the ground.
- Smoke, dust and splashes only when something causes them.

**Picture**
- No jagged edges, flicker or surfaces fighting for the same depth.

**Performance**
- Lower detail for far things and compress textures. Never lower the main subject's quality to render faster.

## Part 2: realism, on by default

On for every clip of every 3D build (three.js in `claude-shorts-skills`, `cpp-3d-styles`, the 3D parts of `bang-motion`), whatever the look is called. Do not ask. Off only when the user asks for a toy cartoon look: quote their words in `brief.md`. The look keeps its palette, shapes and story; surfaces, light and finishing are real. Where H3 applies, characters stay 2D.

**Items.** `qa_report.md` gets one line per item: PASS, FAIL, or N/A with the reason (such as no glass in the story).

- R1 PBR surfaces with colour, metalness, roughness and normal maps.
- R2 Wood, cloth, leather, metal and glass can be told apart by eye.
- R3 Glass truly refracts and reflects. Water has waves and reflections.
- R4 An environment map.
- R5 Ambient occlusion.
- R6 Shallow depth of field.
- R7 Wear, dust and scratches where real use would leave them.
- R8 Moderate motion blur.
- R9 Tone mapping. Bloom only on light sources. The floor reflects only when wet or polished.
- R10 A film colour grade and anti-aliasing.
- R11 Characters and living things, only where the engine and house rules allow 3D characters (see H3): a skeleton with joints that bend without pinching; face and eyes that change with the feeling; light passing through skin, strand detail in hair and fur, creases in clothes.

**Before and after.** Before the full render, send one picture that compares the same scene and camera without and with these items, 1080p or higher, looked at first (H6), together with the H19 sample. If the difference is not clear at phone size, improve the scene and compare again.

**Engine limits.** Before any scene is built, name each item the chosen engine cannot do; the user chooses to go on or to change engine, and the answer goes in `manifest.json`. Such an item is reported FAIL (engine cannot) and does not block delivery. Any other FAIL makes H29 FAIL.

## What the engines can do (checked 2027-01-02 from their code and documents)

| Engine | Can | Cannot, or only roughly |
|---|---|---|
| Three.js (`claude-shorts-skills`; 3D parts of `bang-motion`) | Everything in part 1. PBR maps, glass, water, environment maps, ambient occlusion, tone mapping, bloom, depth of field, motion blur from sub-frames, skinned characters. The scene code has to add them: the shorts templates carry shadows, bloom, ambient occlusion, AgX tone mapping, GLB and HDRI loaders and instancing, but no depth of field, motion blur, reflections or roughness and normal maps. | Skin light transport is an approximation. Strand hair and cloth simulation are not built in: model the creases and use normal maps. Physics is animated by hand. |
| `cpp-3d-styles` | Whatever the scene's own C++ computes. | The catalogue sources have no GLB or HDRI loader. Check each item against the chosen study before promising it. Renders on the CPU, 16:9 only. |
| `weilanx`, `explainer-video` | 2D only: H28 and H29 are N/A. | |

An item the engine cannot do is named to the user before the build (part 2: see Engine limits) and stays listed as not met in `qa_report.md`.
