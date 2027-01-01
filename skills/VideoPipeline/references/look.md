# Look: style card, assets, characters, proof (stages 0, 2b, 6)

Read at stage 0, 2b (character sheet) and the start of stage 6 (proof). Counting items (`scene-rules.md`) does not make a video look like the chosen style; these five steps do.

## 1. Style card (stage 0)

After the user picks engine and style, a subagent reads the style file and sample and replies in 10 lines (ask the shortlist subagent again if it ran; do not start a second one). Write `00_brief/style.json`:

```json
{"engine": "explainer-video", "style": "teded-editorial-cutout",
 "preview": "https://doorlessai.github.io/explainer-video/cards/teded-editorial-cutout.webp",
 "palette": ["#A5AF9D", "#5C6D45", "#86AEA2", "#5FB7A5", "#F4AC9C", "#D76343", "#B5DAE3", "#272849", "#DACD7E", "#F3AF45"],
 "line": "fine irregular contours; darkest line only on eyes, hands, joints",
 "texture": "paper noise at 3 scales plus fibers, fixed while the camera moves",
 "forbid": ["gradients", "glossy 3D"],
 "text_on_screen": "free", "captions": "burn", "sample_assets": "code", "asset_source": "code", "flat_std": 6}
```

- `palette`: 8-12 hex colours from the style file or sample, with shade and highlight tones. The preview check counts pixels near them.
- `text_on_screen`: `none` (no readable word anywhere, signs and screens too: draw pictograms), `short` (one phrase, 40 chars) or `free`. House rule H7 puts words on screen (how much depends on the runtime), so write `free` even when the style's own file bans or limits text; `none` and `short` are only for a house standard without H7.
- `captions`: `burn` (default) puts subtitles in the picture; `sidecar` ships the SRT only; `none` means no subtitles in the picture and no SRT in the publish pack. The user chooses in Dialog 4. A style's ban on captions does not remove `burn` (H7).
- `forbid` also lists sources or habits the engine bans (for example "synthesized SFX"): the sound chooser drops a source the card forbids.
- `sample_assets`: what the style's own samples use: `code`, `generated` (AI illustration, background removed) or `mixed`.
- `flat_std`: optional. Lower it (about 3) for fine paper grain so texture is not flagged as empty.
- Every scene, character and prop follows `line`, `texture` and `forbid`.

## 2. Asset source (stage 0, asked with the style)

| Option | Commercial use | Note to show the user |
|--------|----------------|-----------------------|
| Draw in code (vector; `asset_source: code`) | Yes, nothing third-party | Looks plainer than any style whose sample uses generated art. When `sample_assets` is `generated` or `mixed`, say so in the option. Set `lower_quality_accepted: true` only after the user says yes. |
| Generated illustrations, background removed (`asset_source: generated`) | Depends on the generator's plan and terms | The user names the generator. Generate each character once as a sheet and reuse the cutouts; never regenerate per scene. Log every file in `licence.md`. |
| Files the user supplies (`asset_source: supplied`) | Depends on their licence | Log every file in `licence.md`. |

Never store a key. Generated-art sample plus "code" fails the gate until the user accepts the lower quality.

## 3. Character sheet (stage 2b)

`00_brief/characters.json` for every recurring character (not needed when no hero appears in two scenes); `00_brief/character_sheet.png` (every hero, all expressions, one image) is drawn at the start of stage 6 as part of the style proof.

```json
{"characters": [{"name": "Traveler", "kind": "person", "hero": true, "head_to_body": "1:5",
  "expressions": ["neutral", "speaking", "worried", "surprised", "relieved"],
  "parts": [{"z": 1, "name": "back hair mass", "note": "behind head and torso"},
            {"z": 2, "name": "torso"}, {"z": 3, "name": "head"}]}]}
```

- `parts`: one entry per part with its own whole-number `z`, back to front. Hero person or animal 30+ parts, any other character or hero object 15+.
- Any hair or beard part says in `note` whether it sits **behind** or **in front of** the body (a hair mass drawn over the torso reads as a beard).
- `kind`: `person`, `animal` or `object`.
- Hero people and animals have 5+ `expressions` (names only, as scenes use them); describe each by eye, brow and mouth shape in `expression_notes`: `{"worried": "..."}`. People have a `head_to_body` ratio. Outfit colours come from the style palette.
- Scene code draws every character from this one definition. Never redraw a character per scene.

## 4. Storyboard fields (stage 2b)

Each scene adds `acting` (pose and action), `expression` (one from the hero's sheet) and `screen_text`: `[]` when none, else one entry per readable word, in-world signs included: `{"text": "...", "role": "headline", "at": 0, "for": 3, "box": [x, y, w, h], "large": true}`; `role` is `headline`, `label`, `pop` (also `"reason": "peak"` or `"takeaway"`) or `sign` (text inside the picture, never large, no times). The box is tight around that text and nothing else, in frame pixels or fractions 0-1. `large` means title-size text. H7 decides by runtime: up to 180 s only the opening scene has a large headline (`large: true`) and a secondary label, gone by 5 s, and later scenes have `[]` except signs and at most two pop words of about 1.5 s in the whole clip; over 180 s a headline only where a section opens, for a key number and for the summary, and a label only for a name or term the picture cannot show by itself, so most scenes are `[]`.

## 5. Style proof (start of stage 6)

1. Draw `character_sheet.png` and the busiest scene as `06_scene/preview_NN.png`.
2. Run `gate.py look`. Fix every FAIL.
3. Show the user three images: the style sample (its link), the proof scene, the character sheet. In a 2D build also send the opening line's voice clip. Stop and ask: go on, or change?
4. Record the answer in `manifest.json`, then draw the other scenes.

The stop is on by default. If the user switched it off at stage 0, skip the stop, still run step 2, and compare the proof with the sample yourself.

## What the gate cannot do

`gate.py look` catches a missing card or sheet, wrong fields, off-palette colour, hard-to-read text and empty areas. It cannot tell whether a drawing looks like the style (the palette is broad): that is the proof's job, by eye. Text contrast needs a tight box on a settled frame (not mid-fade, no nearby dark objects).
