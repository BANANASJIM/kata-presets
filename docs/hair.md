# Hairstyles

![A side-part bob, a wolf cut, a short layered cut and a high ponytail, from the front left and from behind](images/hair.webp)

Three haircuts by what they look like. Each was read from a finished game hairstyle, lock by lock, and then corrected by hand on our own head, so each is a place to start from and a picture of how such hair is put together.

## Find one by its look

<!-- looks -->
|  | `hair.start_side_part_bob` | `hair.start_wolf_cut` | `hair.start_short_layered` |
| --- | --- | --- | --- |
| Length | shoulder, longest 68 mm below the chin | shoulder, longest 160 mm below the chin | short, longest 13 mm below the chin |
| Parting | left | middle | right |
| Fringe | off the forehead | choppy | choppy |
| Layers | two or three | two or three | many |
| Tips | in | out | both ways |
| Locks | 83 | 97 | 231 |
| Width of a lock, mm | 8.8 – 25.7 – 43 | 10.9 – 30 – 44.7 | 7.1 – 17.3 – 32 |
| Height of a lock, mm | 1 – 3.7 – 9.1 | 1.7 – 4.5 – 7.3 | 0.3 – 1.6 – 4.9 |
<!-- /looks -->

Width and height are those of the widest and the highest place of a lock: the smallest tenth, the middle, the largest tenth. All of it is measured on the finished locks. It stands in `asset.json` under `extra`, `look`, with a few more numbers, so you can search for it:

```python
import kata

library = kata.Library("library")
looks = {name: library.get(name).extra.get("look", {}) for name in library.ids() if name.startswith("hair.start_")}
print([name for name, look in looks.items() if look.get("parting") == "left" and look.get("length") == "shoulder"])
```

| Word | Values |
| --- | --- |
| `length` | `short`, `shoulder`, `chest`, `waist`, `below the waist` |
| `parting` | `left`, `middle`, `right`, `none`, by the side of the character |
| `fringe` | `off the forehead`, `half over the forehead`, `straight`, `choppy` |
| `layers` | `one`, `two or three`, `many`, lying over each other at the sides and the back |
| `tips` | `in`, `out`, `both ways`, `straight`, `curled` |

`hair.start_changli` is older and has no such entry yet.

### `hair.start_side_part_bob`

![The side-part bob from five sides](images/hair-side_part_bob.webp)

### `hair.start_wolf_cut`

![The wolf cut from five sides](images/hair-wolf_cut.webp)

### `hair.start_short_layered`

![The short layered cut from five sides](images/hair-short_layered.webp)

## Change one lock

The lines are in `rails/<layer>`, the finished locks in `hair/<layer>`. `main` holds the locks that were read, the other layers those that were drawn. Each lock has a name that says where it is, such as `fringe/3` or `side.L/2`. Lengths are in metres, and a fraction counts from the root, 0, to the tip, 1. Move the tip of one lock out and make another wider:

```python
from pathlib import Path

import kata
from kata.algorithms import curve

library = kata.Library("library")
style = kata.Character(library).use(library.get("hair.start_wolf_cut"), id="style")
lines = style["rails/fringe"]
print(sorted(key[7:-2] for key in lines.edge if key.startswith("region/") and key.endswith("/T")))

edits = {"fringe/0": {"move_m": [[0.5, 0, 0, 0], [1, 0.02, 0.005, 0]]}, "fringe/5": {"width_scale": [1, 1.3, 1]}}
changed = style.apply(curve.curve_edit, "rails/fringe", id="my_fringe", edits=edits)


def parts(c):
    return {k: c[k] for k in c.values if k == "head/skin" or k.startswith("hair/")}


Path("out").mkdir(exist_ok=True)
kata.sheet({"before": parts(style), "after": parts(changed)}, {"front": (0, 3), "turned": (40, 8)}).save("out/lock.png")
kata.save(changed, "out/MyHair.kata", cache="none")
```

`changed.remove("my_fringe")` takes it back. In `edits`, `{"fringe/3": None}` takes a lock out.

## Take back a correction

Every correction by hand is a step with the name of its place. This lists them and leaves one out:

```python
start = library.get("hair.start_wolf_cut")
print([step["id"] for step in start.content["entries"]])
without = style.replace("style", start, changes=[{"remove": "turn_down_side_flicks"}])
```

Steps called `drop_...` take out locks that were read and are not wanted. Remove one and the locks are back. Where a layer was drawn in their place, take out that layer as well.

## Put it on another head

![The three haircuts on all six heads](images/hair-heads.webp)

```python
head = library.get("head.start_haniel")
step = {"id": "start", "recipe": head.id, "version": head.version, "sha256": head.sha256}
other = style.replace("style", start, changes=[{"replace": "start", "step": step}])
```

The steps called `..._fit` then move the lines with the shape of the skull, through the part `hair.on_head`. The hair keeps its length below the chin. It was looked at on the six heads of this library. On a head of another size or in another place, scale and move the head first, then look from all sides.
