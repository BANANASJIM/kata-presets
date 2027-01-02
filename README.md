# Kata presets

**Heads, hands, feet, bodies, hair and clothes that an AI agent can open and reshape.**

**[Kata](https://github.com/BANANASJIM/kata) · [Documentation](https://bananasjim.github.io/kata/)**

![A ponytail, two heads, a body, a hand, a foot, a jacket and a skirt, all in plain grey](docs/images/overview.webp)

Starting a character from nothing is slow. Open one of these instead and pull it into your own. Each one is a recipe for [Kata](https://github.com/BANANASJIM/kata): a drawing of curves and the steps that turn it into a surface. Move a curve, and the surface follows.

This repository holds only such starting points and the parts they are built from. Drafts, finished characters and game files have no place here.

## Try it

You need [Git LFS](https://git-lfs.com) and everything that [Kata needs](https://github.com/BANANASJIM/kata#try-it): Linux on a 64-bit PC, Git and [Pixi](https://pixi.sh).

```sh
git clone --recursive https://github.com/BANANASJIM/kata.git
cd kata
git checkout 22cd698017a08333509547955a9f1817cb5c6ab4   # the Kata these presets were built with
git submodule update --init --recursive
pixi run develop   # builds Kata, which takes a while the first time
cd ..

git lfs install
git clone https://github.com/BANANASJIM/kata-presets.git
cd kata-presets
```

Want only a part of it? Heads and clothes work without the large files, so leave those out and fetch a kind when you need it:

```sh
GIT_LFS_SKIP_SMUDGE=1 git clone https://github.com/BANANASJIM/kata-presets.git
cd kata-presets
git lfs pull --include="library/hand*"                    # or foot*, hair*
git lfs pull --include="library/body*,library/*.neutral"  # the bodies
```

Put this in `chin.py`, then run `pixi run --manifest-path ../kata/pixi.toml python chin.py`:

```python
import math
from pathlib import Path

import kata

library = kata.Library("library")
start = library.get("head.start_nelly")
head = kata.Character(library).use(start, id="start")
smooth = kata.algorithm.from_asset(library.get("head.skin"))
head = head.apply(smooth, "skin", id="skin", cage=kata.Live("start/cage"), level=3)

# Pull the chin 8 mm down. The lines near it come along.
pull = next(step for step in start.content["entries"] if step["id"] == "nelly")
settings = pull["parameters"]["settings"]
chin = (0, 0, 0.03)  # metres
for line in settings["curves"].values():
    for point in line["curve"]["controls"].values():
        point[1] -= 0.008 * math.exp(-((math.dist(point, chin) / 0.025) ** 2))
longer = head.replace("start", start, changes=[{"revise": "nelly", "parameters": {"settings": settings}}])

out = Path("out")
out.mkdir(exist_ok=True)
views = {"front": (0, 0), "side": (90, 0)}
kata.sheet({"before": head["skin"], "after": longer["skin"]}, views).save(out / "chin.png")
kata.save(longer, out / "MyHead.kata", cache="none")
```

![A head from the front and the side, and the same head with a longer chin](docs/images/chin.webp)

It takes about half a minute. Kata prints a few warnings about the inside of the mouth. They are known, and nothing of it shows. `kata.open("out/MyHead.kata", library)` opens your head again.

[Change a preset](docs/editing.md) has an example like this for hands, bodies, hair and clothes, and shows how to put a head, a hand and a foot on a body.

## Where the recipes are

Every preset is a folder in `library`, named after what you ask for:

| You write | You get |
| --- | --- |
| `library.get("head.start_nelly")` | `library/head.start_nelly/6/content.json`, the recipe |
| | `library/head.start_nelly/6/asset.json`, who made it, from what and under which license |

The number is the version. There is one of each. Names begin with the kind, `head`, `hand`, `foot`, `body`, `hair` or `garment`, then `.start`, then the one you pick. A folder `arrays` inside holds the longer curves of that recipe. Folders without `start` in their name are parts that the recipes share.

Most are named after a game character that was looked at while drawing, and haircuts after what they look like. The [credits](CREDITS.md) say which character it was.

## Heads

`library/head.start_*`

![Six bald heads with open eyes, seen from the front left](docs/images/heads.webp)

| Name | Good for |
| --- | --- |
| `head.start_nelly` | A slim face, narrow eyes, a fine nose |
| `head.start_haniel` | A round, young face with large eyes |
| `head.start_ashley` | A short face with a small chin and large eyes |
| `head.start_pelica` | A high skull, a pointed chin, ears with folds |
| `head.start_terara` | A high, wide skull with a large forehead, ears with folds |
| `head.start_changli` | A small, grown-up head with narrow eyes |

All six have the same points and the same named lines. What you make for one fits the others.

## Hands

`library/hand.start*`

![Six left hands](docs/images/hands.webp)

| Name | Good for |
| --- | --- |
| `hand.start` | The one to begin with. The same as `hand.start_zankou` |
| `hand.start_zankou` | Long nails, a narrow wrist, slightly bent fingers |
| `hand.start_qin` | Straight fingers with round tips, an open thumb |
| `hand.start_clukay` | A short hand with visible knuckles |
| `hand.start_yae_miko` | A broad palm, fingers close together |
| `hand.start_ye` | Short nails, the thumb close to the hand |
| `hand.start_changli` | Pointed tips, curling toward the little finger |

They are left hands. `mesh.mirror` makes a right one.

## Feet

`library/foot.start*`

![Seven left feet, from flat to standing on the toes](docs/images/feet.webp)

| Name | Good for |
| --- | --- |
| `foot.start` | Barefoot and flat, with long toes |
| `foot.start_clukay` | A short, round foot, the heel a little up |
| `foot.start_blackbird` | A narrow heel, raised for a low shoe |
| `foot.start_belle` | A low arch, toes turned up |
| `foot.start_mavuika` | A fuller foot with a high arch |
| `foot.start_jingliu` | Nearly flat, slender toes |
| `foot.start_hsin` | High heels |

## Bodies

`library/body.start*`

![Twenty plain mannequins without heads](docs/images/bodies.webp)

Smooth mannequins with hands and feet, open at the neck. Look at the first three before the others.

| Name | Good for |
| --- | --- |
| `body.start` | The one to begin with. The same as `body.start_daffodill` |
| `body.start_daffodill` | Broad hips, legs close together |
| `body.start_zhuang` | Long arms and legs, legs close together |
| `body.start_feixiao` | Straight shoulders, firm arms |
| `body.start_ashley` | Narrow shoulders, slim |
| `body.start_augulia` | Tall, long legs |
| `body.start_chen` | A shorter frame with round thighs |
| `body.start_daiyan` | Long forearms, small hands |
| `body.start_eula` | Long legs close together, high heels |
| `body.start_evelyn` | Small and strong, legs apart |
| `body.start_ganyu` | Small, sloping shoulders |
| `body.start_hotori` | Narrow shoulders, high calves |
| `body.start_jiuyuan` | Long lower legs, legs close together |
| `body.start_mifu` | Strong shoulders, round thighs |
| `body.start_miyabi` | Small and muscular, legs apart |
| `body.start_nita` | Tall, long arms |
| `body.start_qu` | Narrow hips, slender legs |
| `body.start_rosy` | A high waist, high heels |
| `body.start_shorekeeper` | Narrow, arms forward, high heels |
| `body.start_venus` | Sloping shoulders, high heels |
| `body.start_zhu_yuan` | Broad hips and thighs, legs apart |

## Hair

`library/hair.start_*`

![A side-part bob, a wolf cut, a short layered cut and a high ponytail, from the front left and from behind](docs/images/hair.webp)

| Name | Good for |
| --- | --- |
| `hair.start_side_part_bob` | A bob to the shoulders, parted on the left, tucked behind one ear, tips turned in |
| `hair.start_wolf_cut` | A middle parting, a choppy fringe, tips that flick out, a long lock before each shoulder |
| `hair.start_short_layered` | Short hair in many layers, parted on the right, with cowlicks |
| `hair.start_changli` | A high, crossed ponytail with two thin braids and a layered fringe, on `head.start_changli` |

The three haircuts fit all six heads. [Hairstyles](docs/hair.md) shows each from five sides, compares length, parting, fringe, layers and tips, and tells how to change a lock or the head.

## Clothes

`library/garment.start_*`

![A short open jacket and a skirt that is short in front and long at the sides, from the front and the back](docs/images/garments.webp)

| Name | Good for |
| --- | --- |
| `garment.start_jacket` | A short, open jacket with wide sleeves and a standing collar |
| `garment.start_skirt` | A skirt with fan pleats, short in front and long at the sides |

## What to expect

- **They do not move.** No skeleton, no weights, no expressions. The heads have no eyeballs, brows or lashes.
- **They have no color.** No textures or materials. Only the heads have UVs.
- **Sizes differ.** Each head and body has the size of its reference. Scale a head before you put it on a body.
- **Some of it is a guess.** Where clothes or hair hid the reference, we filled in the shape. On several bodies that is most of the trunk.
- **Left hands and feet only.** The right ones are mirrored.
- **Clothes fit no body exactly.** Check them against yours.
- **Use the right Kata.** Everything was built with Kata commit `22cd698`, the one you check out above. `manifest.json` names it too. An older Kata cannot open the hair, because tools it uses are new. A later one may fail for the same kind of reason, so stay on this one if it does.

## Check your copy

```sh
pixi run --manifest-path ../kata/pixi.toml python scripts/verify.py
```

With `--cold-rebuild --jobs 4` it also builds every recipe anew and compares the result. [AGENTS.md](AGENTS.md) tells how to add a preset.

## License and credits

Each preset carries its own license. Hands, feet, bodies and clothes are free for any use ([CC0](https://creativecommons.org/publicdomain/zero/1.0/)). Heads and hair need a credit ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)). The code inside is [MIT](https://opensource.org/license/mit).

[CREDITS.md](CREDITS.md) names the people whose work this stands on and the characters that were studied. [LICENSE](LICENSE) has the terms.

The characters belong to their publishers, who have no part in this project. No game model or texture is in this repository.
