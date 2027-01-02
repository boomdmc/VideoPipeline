# 3D realism

Read at 2b, 6 and 9 for 3D builds only. It adds to `scene-rules.md` and `house-standard.md` and replaces nothing in them. Part 1 applies to every 3D build (H28). Part 2 applies only when the chosen style is realistic (H29).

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

## Part 2: realistic styles only

**Surfaces**
- PBR materials with colour, roughness, metalness and normal maps. Wear, dust and scratches where real use would leave them.
- Glass refracts and reflects. Water has waves and reflections. Cloth, leather, wood and metal can be told apart by eye.

**Characters and living things** (only where the engine and house rules allow 3D characters; see H3)
- A skeleton with joints that bend without pinching; face and eyes that change with the feeling.
- Light passing through skin, strand detail in hair and fur, creases in clothes.

**Light**
- An environment map. Ambient occlusion and tone mapping. Bloom only on light sources. Shallow depth of field. The floor reflects only when wet or polished.

**Finishing**
- A film colour grade, moderate motion blur and anti-aliasing.

## What the engines can do (checked 2027-01-02 from their code and documents)

| Engine | Can | Cannot, or only roughly |
|---|---|---|
| Three.js (`claude-shorts-skills`; 3D parts of `bang-motion`) | Everything in part 1. PBR maps, glass, water, environment maps, ambient occlusion, tone mapping, bloom, depth of field, motion blur from sub-frames, skinned characters. The scene code has to add them: the shorts templates carry shadows, bloom, ambient occlusion, AgX tone mapping, GLB and HDRI loaders and instancing, but no depth of field, motion blur, reflections or roughness and normal maps. | Skin light transport is an approximation. Strand hair and cloth simulation are not built in: model the creases and use normal maps. Physics is animated by hand. |
| `cpp-3d-styles` | Whatever the scene's own C++ computes. | The catalogue sources have no GLB or HDRI loader. Check each item against the chosen study before promising it. Renders on the CPU, 16:9 only. |
| `weilanx`, `explainer-video` | 2D only: H28 and H29 are N/A. | |

An item the engine cannot do is named to the user before the build, and stays listed as not met on the H28 or H29 line of `qa_report.md`.
