# Object collision check (H27, 3D builds)

`python scripts/collide.py <work>` before the full render, and again after any change to a scene. `gate.py scene` repeats it. With claude-shorts-skills or cpp-3d-styles every scene needs a boxes file (a scene with no props: empty `objects`); with other engines, every scene that has a `gimmick`.

## What the scene code exports

`06_scene/boxes_NN.json`, one per 3D scene, sampled every 0.1 s from 0 to the end, motion included (fly-ins, exits, doors, sliding sets):

```json
{"sources": ["../src/Scene01.tsx"],
 "frames": [{"t": 0.0, "unnamed": 0, "skipped": ["presenter sprite", "power cable"],
             "objects": {"cup": [[-0.2, 0.0, -0.2, 0.2, 0.5, 0.2]], "table": [[-1, -0.1, -1, 1, 0.0, 1]]}}]}
```

- `objects`: prop name, then one box `[xmin, ymin, zmin, xmax, ymax, zmax]` in world units for each of its parts. Parts of one prop are not checked against each other.
- `unnamed`: parts without a prop name. Any such part fails the check.
- `skipped`: what the check cannot judge (2D characters, cables). Look at those by eye.
- `sources`: the scene code files (paths from the work folder, or full paths). A file newer than the boxes fails the check.

## Intended contacts

`06_scene/contacts.json`. Each entry needs a reason; `max_depth` keeps it from hiding a deeper fault:

```json
[{"scene": 1, "a": "hand", "b": "cup", "reason": "the hand holds the cup", "max_depth": 0.05}]
```

`scene` is a number or `"all"`.

## three.js export

Name each prop on its group: `group.userData.check = "cup"`. Set `userData.check = false` on what is not covered. Call `boxesAt(scene, t)` with the scene posed at time `t`, for every `t`, and write the frames to the file. Not tested against any one engine: confirm the box count matches the scene.

```js
import * as THREE from "three";

export function boxesAt(scene, t) {
  scene.updateMatrixWorld(true);
  const objects = {}, skipped = new Set();
  let unnamed = 0;
  scene.traverse((m) => {
    if (!m.isMesh) return;
    let name, visible = true;
    for (let p = m; p; p = p.parent) {
      if (!p.visible) visible = false;
      if (name === undefined) name = p.userData.check;
    }
    if (!visible) return;
    if (name === false) return void skipped.add(m.name || "unnamed part");
    if (!name) return void unnamed++;
    const b = new THREE.Box3().setFromObject(m, true);
    (objects[name] ||= []).push([b.min.x, b.min.y, b.min.z, b.max.x, b.max.y, b.max.z]);
  });
  return { t, unnamed, skipped: [...skipped], objects };
}
```

Instanced and skinned meshes need one box per instance or posed part. Other engines write the same file.

## Limits

- A box is bigger than a ring, an arch, an open container or a tilted thin part: such pairs can be flagged without touching. Look, then record the reason.
- Something fast can cross a thin part between two samples: watch fast moves in the frames.
