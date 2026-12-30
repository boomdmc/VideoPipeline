# Composition: shoot it like a cinema film

Read at 2b (decide each frame) and stage 6 (draw it). The house standard and the style card win. Numbers are starting values, checked by eye.

## Decide each scene before drawing (2b)

Write `frame` in every scene of `storyboard.json`:

```json
"frame": {"shot": "wide", "angle": "eye", "layout": "rider on the left third, road leads in from the right", "light": "low sun from the left, 4:1, long shadows"}
```

`shot` is `wide`, `medium`, `close` or `detail`. Never three scenes in a row with the same shot (`gate.py board` checks; a format built on one framing writes why in `frame.repeat_reason`).

Ask, in this order: what is this shot about, what should the viewer feel, where does the eye land first.

## Placement

- One focal point. It sits on a third line or crossing; the centre and mirror symmetry are choices for power, unease, ceremony or order.
- Eyes about one third from the top. The tighter the shot, the less headroom; a close-up may cut the top of the head.
- More room in front of a gaze or movement than behind it. Reverse that only to show someone trapped or followed.
- Level horizon unless the tilt means something.

## Depth: three planes, always

- Foreground, midground and background in every wide and medium shot, with overlap between them.
- Each step back: less contrast (about 0.7x), less saturation (about 0.8x), less detail, 15-25% mixed toward the sky or air colour, slower parallax.
- The subject's plane has the most detail and the strongest contrast.
- Shallow focus to isolate: blur background and foreground, foreground 2-3 times more. Deep focus when two planes act together. Shift focus to move attention.

## Leading the eye

- Pull order: motion, face and eyes, light-dark contrast, saturation, sharpness. Give the subject the top two it can have.
- Lines (road, rail, beam of light, a look) end at the subject.
- A frame inside the frame (door, window, arch, branches) isolates or traps.
- Empty space is for loneliness, scale or mystery, not a default.
- Test each frame in grey at 10% size: the subject still reads first. A character's pose reads as a solid black silhouette.

## Shot sizes

| Shot | Figure crop | Says |
|---|---|---|
| extreme wide | tiny figure | place, scale, being alone |
| wide | whole body with air | the person and where they are |
| full / cowboy | head to feet, or mid-thigh | what the body does |
| medium / medium close | waist, or chest | talk, gesture and face |
| close | face | feeling |
| detail | eyes, hand, object | the thing that matters |

Never crop at a joint. Big-headed cartoons follow the crop line, not the head size.

## Angle

Eye level is neutral and warm. Low gives power or threat (a little below the eyes is enough). High makes small or weak. Overhead watches from outside. Tilted means something is wrong: rarely.

## Lens feel

- Distance to the camera makes perspective; the lens only frames. Far camera with a long lens stacks planes; near camera with a wide lens stretches space.
- In three.js, `camera.fov` is vertical degrees:

| Full-frame lens | 16:9 fov | 9:16 fov | Use |
|---|---|---|---|
| 24 mm | 46 | 74 | place, depth, energy; distorts near faces |
| 35 mm | 32 | 54 | natural, story default |
| 50 mm | 23 | 40 | calm, portraits |
| 85 mm | 14 | 24 | isolation, intimacy |

- Keep the subject the same size when changing lens: distance = subject height in frame / (2 x tan(fov / 2)).
- In 2D: wide = big size gap between near and far, converging lines, fast foreground. Long = background nearly as big as the subject, flat, soft, slow.

## Camera movement: a reason or hold still

| Move | Reason |
|---|---|
| push in | a discovery, tension |
| pull out | reveal, being left alone |
| pan / tilt | new information, following, height |
| track | going with someone |
| arc | a heightened moment |
| crane up / down | opening or closing a place |
| hand-held | disorder, being there |

- Ease in and out. A slow push on a still picture: 3-8% scale over 4-8 s.
- Panning across detail: one frame width in 7 s or more (at 1080p about 270 px/s on 16:9, 150 px/s on 9:16). Faster only as a deliberate whip.

## Light

- Each light has one job: key shapes, fill lifts, rim separates. Use as few as will do it, and give each a visible or implied source (window, sun, lamp, screen). Same direction through a scene.
- Key to fill: 1:1 flat, 2:1 natural or comic, 4:1 drama, 8:1 noir or fear.
- Shadow colour = lit sRGB colour x 0.73 (2:1), 0.53 (4:1), 0.39 (8:1), tinted with the sky or fill colour. No pure black without reason.
- Rim light on the far side lifts a figure off the background. Silhouette: bright background, no front light.

## Colour script

- Before drawing, make one strip of swatches, one per scene, following the emotional arc; save it as `06_scene/colour_script.png` and show it with the style proof.
- Per chapter: one dominant hue, one accent kept for what the story is about (about 60 / 30 / 10). Warm and saturated for joy and hope, drained for loss. All inside the style card's palette.

## From shot to shot

- Stay on one side of the line between two people or along a path; cross it only with a visible camera move or a straight-on shot.
- Leave frame right, arrive frame left.
- Same subject again: change the angle by 30 degrees or more, or change the shot size clearly.
- Looks meet across shots; an action starts where the last shot left it; a shape or movement may carry into the next scene (match cut).
- In fast cuts keep the point of interest in about the same place.

## 16:9

Good for two people, landscapes, sideways movement and space around a subject. Text inside 5%, action inside 3.5% of each edge.

## 9:16

Compose again from the same layers; never crop the 16:9 frame. Favour closer shots; show scale with height; stack top, middle, bottom. Two people: one near, one deep, or take turns. Prefer push, pull, tilt and vertical reveals.

## Faults that look amateur

Too much headroom; everyone on one baseline facing the camera; everything centred and the same size; edges that just touch; poles growing out of heads; twin poses; the same detail and saturation everywhere; drifting camera with no reason; light changing direction between shots; wide after wide.

## Check every preview (stage 6 and 9)

1. Where does the eye go first, and is that the subject?
2. Are there three planes, and does the far one recede?
3. Does the light have a source and one direction?
4. Would this frame hold up as a still on a wall?
5. Beside the previous and next preview: does the cut work?
