# Working on Kata presets

English only: code, docs, commits and pull requests. No AI attribution.

## What belongs here

- **Starting points** that someone can open and reshape, and the parts that their recipes use. Nothing else: no drafts, no steps in between, no finished characters, no files that only served to make a preset.
- **One version of each asset.** A new version replaces the old one in the same commit.
- **Never change a published version.** Its name, number and digest stay together. Add the next number through Kata, and bring along the recipes that pin the old one.
- **No game files**, and nothing copied from one: no meshes, points, UVs, weights, textures or screenshots. A check cannot prove where numbers come from, so look yourself.
- **A public source for everything.** `asset.json` names the source, the author and a license that `scripts/verify.py` accepts. Write it for a stranger: no paths, no names of internal files, no dates of work.
- **Pictures** go into `docs/images` as `.webp`. Show only presets of this library, in plain grey.
- **The README is for a first visit.** Short and plain. Details go into `docs`, credits into `CREDITS.md`.

## Add or change a preset

1. Make it with `Character.share` or `Library.add`, from a script outside this repository. Share a part only if several recipes use it. A hairstyle says what it looks like in `extra`, `look`, in the words of `docs/hair.md`, measured on the finished locks.
2. Delete the version that it replaces.
3. Write it into the manifest: `python scripts/verify.py --record --jobs 4`. This builds every recipe and refuses if a published version gives another result. Never edit a digest by hand.
4. Look at it, beside the old version and from several sides.
5. Update the tables in `README.md` and `CREDITS.md`, and run the examples you touched.

## When Kata changes

A tool of Kata that gets another name, or a setting of it that does, stops the presets that use it. So the two go out together: have the new presets ready and checked before that change to Kata is merged, and publish them right after it.

Every recipe also names the digest of each tool it uses. When a tool changed, even only its description, the recipe needs a new version with the new digest, and so do the recipes that use that recipe. `verify.py --record` names the first one that is behind.

Record with the Kata commit that is on its main branch, and write the same commit into `README.md`, in "Try it" and in "What to expect".

## Before a commit

```sh
python scripts/verify.py --cold-rebuild --jobs 4
sh scripts/verify-isolated.sh --jobs 4   # the same with no other folder in sight; needs Bubblewrap
git lfs fsck
```

Use the Python of your Kata checkout. Only `content.npz` goes into Git LFS.

If Kata changed and a recipe gives another result, find out why before you record anything. Compare old and new with `kata.sheet`. A change for the worse is not published.
