# Scene rules (stages 2b, 6, 9)

Read at 2b, again at 6 and for the stage 9 scene checks. Three rules: detail (how many items), craft (how well each is drawn), hero (the main subject).

## 1. Scene detail: how many items

Every scene is packed and cinematic, never bare. Plan and list items at 2b, draw them at 6. When unsure, add more.

**Four layers, each listed in `storyboard.json`:**

| Layer | Contents |
|-------|----------|
| 1 Far | Sky, skyline, smoke, clouds, birds, aircraft, light source, distant buildings, distant crowd or traffic |
| 2 Mid | Buildings, shopfronts, vehicles, signs with real in-world text, poles, cables, trees, fences, stalls, background people, parked or wrecked things |
| 3 Near | The action, plus props that belong to the place (desk items, shelves, stock, barriers, shrine, tools, bags, furniture, litter, tipped or broken objects, puddles, cracks, stains) |
| 4 Foreground and effects | Dust, papers, sparks, steam, smoke, droplets, light shafts, motion lines, falling ash or leaves, plants in front, blur, flicker, colour wash |

**Minimums per scene** (count each object, not each type):

| Scene type | L1 | L2 | L3 | L4 | Total |
|------------|----|----|----|----|-------|
| Normal | 5 | 8 | 8 | 5 | 26 |
| Establishing or wide | | | | | 40 |
| Close-up or insert | 3 | 3 | 6 | 5 | detailed background texture |

**Density**
- No flat empty area larger than about 1/8 of the frame without a prop, texture, shadow or light.
- Every wall, floor and sky has at least 2 details (lines, stains, panels, clouds, signs).
- Repeated items vary in size, colour or pose.
- At least 3 depth planes with parallax or scale difference.

**Motion:** at least 3 separate moving or flickering items per scene. Frames are never static.

**Fit:** every item suits the scene's place, time and story, and never hides the subject, subtitle area or on-screen text. When busy, build contrast (subject strongest, props mid, background softer) instead of removing items. Keep the style card (`00_brief/style.json`): palette, line, texture, forbidden things, text rule. For 9:16 keep the subject and text inside the safe area in `## Frames`. Never copy a known character, logo or brand.

**Record:** `storyboard.json` lists every item by name, per layer, per scene (`formats.md`). `gate.py board` computes the counts; a scene below the minimums fails 2b. Scene code reads this file, so the list is never written twice.

## 2. Item craft: how each item is drawn

A plain rectangle, circle or triangle standing in for an object is a fail.

- **Parts:** small props 4+, medium items (furniture, signs, stalls, shopfronts) 8+, hero items and every person, animal and vehicle 15+.
- **Silhouette:** the outline reads as the object even in solid black.
- **Shading:** at least 3 tones (base, shadow, highlight) from the scene's light source, plus a contact shadow. Rim light under strong backlight.
- **Identifying details:** handles, hinges, buttons, labels, seams, straps, tread, grain, cables.
- **Wear:** dirt, rust, scratches, cracks, stains where the story calls for them. Vary between copies.
- **People:** believable proportions, hands with fingers, clothes with folds, readable face and pose, secondary motion. Crowds vary in height, clothes, colour, pose.
- **Animals:** correct anatomy from a real reference pose, believable gait, shadow.
- **Vehicles:** curved panels, window reflection, wheels with tyre, rim and hub, lights, mirrors, plate, door seams.
- **Buildings and plants:** window frames, doors, roofs, signs, vents; leaves of varied shapes, never a circle on a stick.
- Style stays consistent across the film and follows the style card. Detail adds richness, it does not change style.

## 3. Hero: the main subject of every scene

The hero is the most detailed and best-looking thing in the frame. Never a stick figure, blob or stack of plain shapes. Stricter than rule 2.

- **Subject first:** the hero of a scene is what its script line talks about. Story scenes make the people or things in the story the main characters. A presenter, narrator or recurring character does not have to be in every scene: put them on screen only in the opening scene, a summary or teaching scene, a scene about them, or when the format is built around them (talking head, vlog, presenter-led lesson). They are the hero only when the line is about them or the format is built around them; otherwise they stand aside and stay clearly smaller. Background detail stays lower in contrast, sharpness or motion than the subject.
- **Record:** name the hero per scene in `storyboard.json` with `acting` (pose or action) and `expression` (from the sheet). A recurring hero gets one entry in `00_brief/characters.json` and a `character_sheet.png` (parts back to front, expressions, proportions; format and checks in `references/look.md`). Draw from the sheet every time; never redraw a character per scene.
- **Parts:** 30+ for a person or animal (head, face with eyes, brows, nose, mouth, ears, hair in several masses, neck, shoulders, torso, arms, hands with fingers, legs, feet, clothes with collar, sleeves, folds, seams, pockets, belt, bag, props held correctly).
- **Face:** readable emotion that fits the story beat.
- **Acting:** the pose tells the beat at a glance; hands and body do something.
- **Life:** breathing, blinks, weight shift, cloth, hair and prop motion in every frame the hero is on screen.
- **Light:** 3+ tones, rim light, contact shadow. Strongest contrast and cleanest silhouette in the frame.
- **Scale:** large enough to see detail at delivery size. For wide shots add a closer crop or clearer pose.

## Checks (stage 6, before full render; stage 9 only compares the final against these)

1. One preview still per scene saved as `06_scene/preview_NN.png`, plus 2-3 frames of the busiest scenes. View all stills on contact sheets first.
2. Counts: `scripts/gate.py board` covers every scene. Confirm the drawn items match the list.
3. Empty areas, palette and text contrast: `python scripts/gate.py look` checks every `preview_NN.png` (`gate.py flat <still>` checks one image). Open only the flagged region. Also look for clutter hiding the subject and text or label collisions (lower-thirds, route lines, signs, subtitles).
4. Full-size crop of every hero (one image each), and at least 3 random items per scene. Put the 3 item crops of one scene on one sheet; crops are small, so no detail is lost. Ask: reads without a label? silhouette right? has its parts, shading, wear? Hero: stiff, flat, simplified, off the character sheet, or less detailed than its props means fail.
5. Fail goes back to 2b (list, key parts, hero, sheet) or 6 (redraw). Note the fix in the storyboard.

All checks apply to every scene, none are sampled.

## Frames: safe area and subtitle preset

Lay out each shape on its own; never crop or shrink one into the other. Starting values, checked on the first rendered frame at phone width.

| Frame | Keep text and faces out of | ASS preset (PlayRes = frame size) | Characters per line |
|---|---|---|---|
| 1920x1080, up to 180 s | outer 5% | 60 px, MarginL/R 120, MarginV 60 | th 44, en 42, zh 18 |
| 1920x1080, over 180 s | outer 5% | Fontsize 44, MarginL/R 160, MarginV 50 | th 44, en 42, zh 18 |
| 1080x1920 Instagram or Facebook Reels | top 14%, bottom 35%, sides 6% | 60 px, MarginL/R 80, MarginV 690 | th 25, en 28, zh 14 (over 180 s: th 28, zh 15) |
| 1080x1920 (Shorts, TikTok) | top 10%, bottom 22%, right 12% | 60 px, MarginL 80, MarginR 140, MarginV 440 | th 25, en 28, zh 14 (over 180 s: th 28, zh 15) |

Thai has no spaces between words: break lines by hand (`\N` in ASS) at phrase ends. Larger sizes such as 4K scale these values.

Up to 180 s the px sizes are letter sizes (H7: never under 56, scaled by the short side). `python scripts/subs_ass.py <work>` writes `07_sub/subs.ass` with these margins and the black backing; do not burn the SRT with another style.

Over 180 s write `07_sub/subs.ass` by hand with this style (`BorderStyle` 4: one slightly transparent black box per cue; size and margins from the table, here 1920x1080), and colour only the key words in the line: `Bread goes {\c&H00D7FF&}stale{\c&HFFFFFF&}`.

```
Style: Sub,Sarabun,44,&H00FFFFFF,&H00FFFFFF,&H00000000,&H40000000,-1,0,0,0,100,100,0,0,4,0,12,2,160,160,50,1
```
