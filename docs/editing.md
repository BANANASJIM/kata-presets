# Change a preset

Run the examples from the root of this repository. They write to `out/`, which Git ignores.

Three things are the same for all presets:

- Lengths are in metres. +Y is up, a character faces +Z, and her left is +X.
- `use` opens a recipe. `replace` swaps it for another one or changes one of its steps. What depends on that step is made again.
- Where two curves meet, both hold the same point. Move it in both.

## Where things are

| Preset | Step with the curves | Cage | Finished surface |
| --- | --- | --- | --- |
| `head.start_<name>` | `<name>`, in `settings["curves"]` | `start/cage` | add `head.skin`, as in the [README](../README.md#try-it) |
| `hand.start_*` | `drawing` | `start/cage` | add `surface.subd_evaluate` |
| `foot.start*` | `drawing` | `foot/cage.L` | add `surface.subd_evaluate` |
| `body.start*` | `body_lines`, `hand_lines`, `foot_lines` | `body/cage` | `body/skin` |
| `hair.start_side_part_bob`, `hair.start_wolf_cut`, `hair.start_short_layered` | see [Hairstyles](hair.md#change-one-lock) | | `hair/<layer>`, on `head/skin` |
| `hair.start_changli` | `inner_draw`, `middle_draw`, `outer_draw`, `fine_draw` | | `hair/inner`, `hair/middle`, `hair/outer`, `hair/fine`, on `head/skin` |
| `garment.start_*` | `cut` | `garment/cage` | `garment/shell` |

`hand.start` is `hand.start_zankou` under another name, and `body.start` is `body.start_daffodill`. To change their curves, open the one with the long name.

## A hand or a foot

Open one, swap it for another, then make that one a little wider:

```python
from pathlib import Path

import kata
from kata.algorithms import surface

library = kata.Library("library")
hand = kata.Character(library).use(library.get("hand.start"), id="start")
hand = hand.apply(surface.subd_evaluate, "skin", id="skin", cage=kata.Live("start/cage"), level=2)

qin = library.get("hand.start_qin")
hand = hand.replace("start", qin)

curves = hand["hand/curves"].to_plain()["curves"]
for line in curves.values():
    for point in line["points"]:
        point[0] *= 1.05
wider = hand.replace("start", qin, changes=[{"revise": "drawing", "parameters": {"curves": curves}}])

Path("out").mkdir(exist_ok=True)
kata.sheet({"qin": hand["skin"], "wider": wider["skin"]}).save("out/hand.png")
```

A foot works the same way, with `foot/curves` and `foot/cage.L`. Keep the names of the lines and the number of points. Look at the webs between the fingers and at the nails after a change.

## A body

Make the waist a little wider:

```python
from pathlib import Path

import numpy as np

import kata

library = kata.Library("library")
start = library.get("body.start_daffodill")
body = kata.Character(library).use(start, id="start")

lines = body["body/drawing"].to_plain()["curves"]
for line in lines.values():
    for point in line["points"]:
        x, y, _ = point
        if abs(x) < 0.15 and 1.06 < y < 1.28:
            point[0] *= 1 + 0.15 * np.sin(np.pi * (y - 1.06) / 0.22) ** 2
wider = body.replace("start", start, changes=[{"revise": "body_lines", "parameters": {"curves": lines}}])

Path("out").mkdir(exist_ok=True)
kata.sheet({"start": body["body/skin"], "wider": wider["body/skin"]}, {"front": (0, 0), "turned": (40, 0)}).save("out/body.png")
kata.save(wider, "out/Wider.kata", cache="none")
```

The torso has named lines and, between them, lines called `support_...`. Move both, or the surface between the named lines stays behind. If you move a wrist or an ankle, move the hand or the foot with it.

### Put on a head, other hands and other feet

`body/torso` is the body without hands and feet. Bring each part to its opening, then weld:

```python
from pathlib import Path

import numpy as np

import kata
from kata.algorithms import mesh, shape, surface
from kata.core import packing

library = kata.Library("library")
body = kata.Character(library).use(library.get("body.start_feixiao"), id="body")


def rim(part, count):
    """The points of the opening with this many points."""
    ids = next(ring for ring in mesh.boundary_loops(part) if len(ring) == count)
    return part.point["position"][packing.id_rows(part.point["id"], ids)].astype(float)


def fit(name, slot, old, count):
    """Turn, scale and move a hand or a foot so that its opening lies on the old one."""
    part = kata.Character(library).use(library.get(name), id="part")[slot]
    a, b = rim(part, count), rim(old, count)
    u, _, vt = np.linalg.svd((a - a.mean(0)).T @ (b - b.mean(0)))
    turn = u @ np.diag([1, 1, np.linalg.det(u @ vt)]) @ vt
    scale = np.linalg.norm(b - b.mean(0)) / np.linalg.norm(a - a.mean(0))
    return part.replace(point={"position": ((part.point["position"] - a.mean(0)) @ turn * scale + b.mean(0)).astype("f")})


torso = body["body/torso"]
hand = fit("hand.start_qin", "start/cage", body["hand/start/cage"], 20)
foot = fit("foot.start_jingliu", "foot/cage.L", body["foot/foot/cage.L"], 18)
head = kata.Character(library).use(library.get("head.start_nelly"), id="head")["start/cage"]
head = head.replace(corner={k: None for k in head.corner if k.startswith("uv")})  # the body has no UVs
move = np.eye(4)
move[:3, 3] = rim(torso, 30).mean(0) - rim(head, 30).mean(0)
head = shape.transform(head, matrix=move)

whole, report = mesh.combine(stitch="body", mirror=True, body=torso, head=head, **{"hand.L": hand, "foot.L": foot})
print(report["warnings"])
skin, _ = surface.subd_evaluate(whole, level=2)
Path("out").mkdir(exist_ok=True)
kata.sheet({"whole": skin}, {"front": (0, 0), "turned": (40, 0), "side": (90, 0)}).save("out/whole.png")
```

Scale the head first if it looks too large or too small. Look at the neck, the wrists and the ankles, and check that both feet stand on the ground.

The openings are 30 points at the neck, 20 at a wrist and 18 at an ankle. `manifest.json` lists their IDs under `openings`.

## Hair

For the three haircuts, [Hairstyles](hair.md) tells how to change a lock, take back a correction and change the head. This is for `hair.start_changli`.

Every lock has three lines from root to tip: the edges `A` and `B`, and the crest `T`. Lift the crest of one lock and leave out the flyaways:

```python
from pathlib import Path

import kata
from kata.core import store

library = kata.Library("library")
start = library.get("hair.start_changli")
style = kata.Character(library).use(start, id="style")

draw = next(step for step in start.content["entries"] if step["id"] == "outer_draw")
table = library.get("hair.start_changli/arrays").content.arrays
guides = store.Store().resolve(draw["parameters"]["guides"], extra=table)
crest = guides["heart/T"]["points"]
crest[len(crest) // 2][2] += 0.005
lifted = style.replace("style", start, changes=[{"revise": "outer_draw", "parameters": {"guides": guides}}])

parts = ("head/skin", "hair/inner", "hair/middle", "hair/outer")
Path("out").mkdir(exist_ok=True)
kata.sheet({"before": {k: style[k] for k in parts}, "after": {k: lifted[k] for k in parts}}).save("out/hair.png")
```

The hair stays where it is when the head changes. For another head, match size and position first, then move the roots onto its scalp.

## Clothes

A garment is a set of panels, each with named lines from top to bottom. Pull one fold forward and make the cloth thinner:

```python
from pathlib import Path

import kata

library = kata.Library("library")
start = library.get("garment.start_jacket")
jacket = kata.Character(library).use(start, id="jacket")

panels = start.content["entries"][0]["parameters"]["panels_by_name"]
curve = panels["sleeve.L"]["lines"]["pleatA"]["curve"]
middle = curve["order"][len(curve["order"]) // 2]
curve["controls"][middle][2] += 0.004
changes = [
    {"revise": "cut", "parameters": {"panels_by_name": panels}},
    {"revise": "finish", "parameters": {"thickness_m": 0.0007, "roll_m": 0.0009}},
]
edited = jacket.replace("jacket", start, changes=changes)

Path("out").mkdir(exist_ok=True)
kata.sheet({"before": jacket["garment/shell"], "after": edited["garment/shell"]}).save("out/jacket.png")
```

Keep the order of the panels and of their lines. `sew` names which edge follows which, so change the edge that leads. On the skirt, move `fanRidge` and `fanReturn` of `wing.L` together for the large pleat, and `tailValley` and `tailRidge` for the fold at the back.

## Known faults

| Preset | Fault |
| --- | --- |
| All heads | The lining of the mouth and of the eye sockets crosses itself in places. Closed, it does not show |
| `head.start_terara` | A hidden fold in the lower lip. Mend it before you open the mouth |
| `hand.start*`, `foot.start*` | Nails are part of the skin. Webs between fingers are rounder than in life |
| `body.start_*` | Some turn sharply at a wrist or an ankle. Kata names the place in a warning |
| `hair.start_side_part_bob` | From near, edges along the parting and the left temple are a millimetre or two uneven, and a thin dark slit shows between two locks on the right |
| `hair.start_wolf_cut` | From the front, slits of 1 to 2 mm below some locks at the top. The fringe begins in one point |
| `hair.start_short_layered` | From near, one or two small dark slits beside the cowlicks. The hair above the ears ends in a rather straight line |
| `hair.start_changli` | Joins between layers show above the ears. Locks cross in the tail |
