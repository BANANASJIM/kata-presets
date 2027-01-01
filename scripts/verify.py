#!/usr/bin/env python3
"""Check every file of this library, and with --cold-rebuild build every recipe anew and compare the results."""

import argparse
import hashlib
import json
import multiprocessing
import re
import subprocess
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from zipfile import ZipFile

import kata
import numpy as np
from kata.algorithms import mesh, surface, topology
from kata.core import algorithm, asset, recipe, store, value

ROOT = Path(__file__).resolve().parents[1]
LIBRARY = ROOT / "library"
MANIFEST = ROOT / "manifest.json"
LICENSES = ("CC0-1.0", "CC-BY-4.0", "MIT")
PRIVATE = re.compile(
    r"~/|/home/|/Users/|/run/media/|\b[a-z]:\\|data:|[\w.+-]+@[\w-]+\.[a-z]{2,}|"
    r"\.(?:py|kata|glb|gltf|obj|fbx|vrm|pmx|pmd|blend|uasset|pak|dds|ktx2?|tga|png|jpe?g|webp)\b",
    re.IGNORECASE,
)
CAGES = {
    "head": "start/cage",
    "hair": "start/cage",
    "hand": "start/cage",
    "foot": "foot/cage.L",
    "body": "body/cage",
}
SHARP_TURN = re.compile(r"start/(\w+/)?join: seam (hand|foot)\.[LR]: sharp turn of ")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def part_of(name):
    return re.split(r"[./]", name)[0]


def files_of(name, version, form):
    folder = LIBRARY / name / str(version)
    return folder / "asset.json", folder / asset.FILES[form]


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def describe(item):
    """The manifest entry of an asset."""
    about, content = files_of(item.id, item.version, item.form)
    return {
        "id": item.id,
        "version": item.version,
        "kind": item.kind,
        "license": item.license,
        "sha256": item.sha256,
        "content_file_sha256": sha256(content),
        "asset_file_sha256": sha256(about),
    }


def check_asset(item):
    """Public, credited, free of private paths, and nothing in the archive but the value."""
    name = f"{item.id}@{item.version}"
    about, content = files_of(item.id, item.version, item.form)
    require(item.public and item.source and item.author, f"{name} needs a source, an author and public=True")
    require(item.license in LICENSES, f"{name} has the license {item.license}")
    texts = [about.read_text(encoding="utf-8")]
    if item.form == "value":
        meta, columns = value.pack(item.content)
        texts += [json.dumps(meta), *columns]
        members = {"|.npy", *(f"{key}.npy" for key in value.pack_named({"": item.content})[1])}
        with ZipFile(content) as archive:
            require(sorted(archive.namelist()) == sorted(members), f"Other data in the archive of {name}")
        require(all(a.dtype.kind in "biuf" for a in columns.values()), f"{name} has columns without numbers")
        require(value.digest(item.content) == item.sha256, f"The value of {name} does not match its digest")
    else:
        texts.append(content.read_text(encoding="utf-8"))
    for text in texts:
        found = PRIVATE.search(text)
        require(not found, f"Private path or file name in {name}: {found}")


def dependencies(item, known, tested):
    """What a recipe uses, read from its steps, each pinned to the version that is here."""
    found = set()

    def pin(name, version, digest):
        here = known.get((name, version))
        require(here is not None and here.sha256 == digest, f"{item.id} uses {name}@{version}, not in the library")
        found.add((name, version))

    for entry in recipe.Recipe.from_json(item.content).entries:
        require(not entry.source, f"{item.id}: step {entry.id} names a source file")
        if isinstance(entry, recipe.Use):
            pin(entry.recipe, entry.version, entry.sha256)
            continue
        require(entry.freeze is None, f"{item.id}: step {entry.id} is frozen")
        for ref in asset.refs(entry.parameters):
            pin(ref["asset"], ref["version"], ref["sha256"])
        if entry.origin == "library":
            pin(entry.algorithm, entry.version, entry.sha256)
        elif tested:
            built_in = algorithm.TABLE.get((entry.algorithm, entry.version))
            same = built_in is not None and built_in.sha256 == entry.sha256
            require(same, f"{item.id}: {entry.algorithm} changed in Kata")
    if arrays := item.content.get("arrays"):
        pin(arrays["asset"], arrays["version"], arrays["sha256"])
        table = known[arrays["asset"], arrays["version"]].content.arrays
        require(set(store.refs(item.content)) == set(table), f"{item.id} does not use all of its table")
    require(set(item.uses) == found, f"{item.id} declares other uses than it has")
    return found


def check_library(lib, tested):
    """Every file is known, every asset is sound and every shared part is used."""
    known = {}
    for name in lib.ids():
        versions = lib.versions(name)
        for version in versions:
            known[name, version] = lib.get(name, version)
            check_asset(known[name, version])
    wanted = {p for (name, version), item in known.items() for p in files_of(name, version, item.form)}
    stray = {p for p in LIBRARY.rglob("*") if not p.is_dir() or p.is_symlink()} - wanted
    require(not stray, f"Files that belong to no asset: {sorted(map(str, stray))[:4]}")
    used = set()
    for item in known.values():
        if item.form == "recipe":
            used |= dependencies(item, known, tested)
    idle = {
        f"{name}@{version}"
        for (name, version), item in known.items()
        if item.form != "recipe" and (name, version) not in used
    }
    return known, idle


def check_surface(g, label):
    """Every face is a convex quad and the surface does not touch itself."""
    require((g.face["size"] == 4).all(), f"{label} has faces that are not quads")
    corners = g.point["position"][g.corner["point"].reshape(-1, 4)].astype(float)
    sides = np.roll(corners, -1, axis=1) - corners
    normals = np.cross(sides, np.roll(sides, -1, axis=1))
    require(((normals * normals.mean(1)[:, None]).sum(2) > 0).all(), f"{label} has a folded face")
    contacts = mesh.intersecting_faces(g)
    require(not len(contacts["crossing"]) and not len(contacts["touching"]), f"{label} touches itself")


def build(lib, name, version):
    """A recipe from an empty store, with the smooth surface of a cage that has none."""
    part = part_of(name)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", kata.StepWarning)
        made = kata.Character(lib, store=store.Store()).use(lib.get(name, version), id="start")
        if part == "head":
            skin = algorithm.from_asset(lib.get("head.skin"))
            made = made.apply(skin, "start/skin", id="skin", cage=kata.Live("start/cage"), level=3)
        elif part in ("hand", "foot"):
            cage = kata.Live(CAGES[part])
            made = made.apply(surface.subd_evaluate, f"{part}/skin.L", id="skin", cage=cage, level=2)
        require(not made.pending, f"{name} has steps that did not run: {made.pending}")
        notes = (*made.warnings, *made.earlier_warnings)
    if part == "body":
        notes = [note for note in notes if not SHARP_TURN.match(note)]
    require(part in ("head", "hair") or not notes, f"{name} warns: {notes}")
    return made


def rebuild(name, version, outputs, openings):
    """Build a recipe, compare each output with the record if there is one, and inspect the mesh."""
    made = build(kata.Library(LIBRARY), name, version)
    part = part_of(name)
    digests = {slot: value.digest(v) for slot, v in made.values.items()}
    if outputs is not None:
        differ = sorted(s for s in outputs.keys() | digests.keys() if outputs.get(s) != digests.get(s))
        require(not differ, f"{name}: {len(differ)} outputs differ from the record: {differ[:8]}")
    if part == "garment":
        shell = made["garment/shell"]
        info = topology.cage_topology(shell)
        require(info["valid"] and not info["loops"], f"The shell of {name} is open")
        pairs = mesh.intersecting_pairs({"cloth": shell}, pairs=[("cloth", "cloth")])
        require(not pairs["pairs"], f"The shell of {name} crosses itself")
    else:
        loops = {frozenset(ring.tolist()) for ring in mesh.boundary_loops(made[CAGES[part]])}
        wanted = {frozenset(ring) for ring in openings["head" if part == "hair" else part].values()}
        # A head is also open at the eyes.
        require(wanted <= loops if part in ("head", "hair") else wanted == loops, f"{name} has other openings")
    if part == "body":
        loops = {frozenset(ring.tolist()) for ring in mesh.boundary_loops(made["body/torso"])}
        require(
            loops == {frozenset(ring) for ring in openings["torso"].values()}, f"{name}: openings of the torso"
        )
    if part in ("hand", "foot", "body"):
        for slot in (CAGES[part], "body/skin" if part == "body" else f"{part}/skin.L"):
            check_surface(made[slot], f"{name} {slot}")
    return name, digests


def kata_commit():
    """The commit of the Kata checkout that was imported."""
    folder = Path(kata.__file__).resolve().parent
    run = subprocess.run(["git", "-C", folder, "rev-parse", "HEAD"], text=True, capture_output=True, check=False)
    return run.stdout.strip() or None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cold-rebuild", action="store_true", help="build every recipe from an empty store")
    parser.add_argument("--jobs", type=int, default=1, help="recipes to build at once")
    parser.add_argument("--record", action="store_true", help="write new assets and recipes into the manifest")
    args = parser.parse_args()
    manifest = json.loads(MANIFEST.read_bytes())
    commit = kata_commit()
    lib = kata.Library(LIBRARY)
    known, idle = check_library(lib, args.record or commit == manifest["kata_commit"])
    require(not idle, f"No recipe uses {sorted(idle)}")
    require(all(len(lib.versions(name)) == 1 for name in lib.ids()), "Keep one version of each asset")
    entries = [describe(known[key]) for key in sorted(known)]
    recipes = {name: version for (name, version), item in known.items() if item.form == "recipe"}
    recorded = manifest["recipes"]
    published = {(entry["id"], entry["version"]): entry for entry in manifest["assets"]}
    if args.record:
        changed = [f"{e['id']}@{e['version']}" for e in entries if published.get((e["id"], e["version"]), e) != e]
        require(not changed, f"Published versions never change. Add a new version of {changed}")
        recorded = {
            name: recorded[name] if (name, version) in published else None for name, version in recipes.items()
        }
    else:
        require(entries == manifest["assets"], "The files differ from the manifest. Did `git lfs pull` run?")
        require(recorded.keys() == recipes.keys(), "The manifest lists other recipes")
    print(f"Checked {len(known)} assets, {len(recipes)} of them recipes.", flush=True)
    if not (args.cold_rebuild or args.record):
        return
    print(f"Building with Kata {commit}. The manifest was made with {manifest['kata_commit']}.", flush=True)
    results = {}
    # Fresh interpreters do not inherit the thread pool of the native module.
    with ProcessPoolExecutor(args.jobs, mp_context=multiprocessing.get_context("spawn")) as pool:
        jobs = [
            pool.submit(rebuild, name, version, recorded[name], manifest["openings"])
            for name, version in recipes.items()
        ]
        for job in jobs:
            name, results[name] = job.result()
            print(f"{name}: {len(results[name])} outputs.", flush=True)
    if args.record:
        manifest |= {"kata_commit": commit, "recipes": results, "assets": entries}
        MANIFEST.write_text(json.dumps(manifest, indent=1) + "\n", encoding="utf-8")
    print(f"{'Recorded' if args.record else 'Rebuilt and matched'} {len(results)} recipes.", flush=True)


if __name__ == "__main__":
    main()
