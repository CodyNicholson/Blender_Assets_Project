#!/usr/bin/env python3
"""Shows assets the way the game draws them, before anyone approves or ships them. Changes nothing in either project:
it exports to a temporary folder and renders in a throwaway clone of the Unity project, so the open editor is safe.

    python3 tools/unity_preview.py SK_Name                      # one picture: the game's current model, new HQ, new LQ
    python3 tools/unity_preview.py SK_New --look scrap_hand     # a new model, shown in place of that look's current one
    python3 tools/unity_preview.py SK_New --weapon SM_Prop_X    # a model no look uses yet (or --gun SM_Prop_X)
    python3 tools/unity_preview.py SK_Name SM_Prop_New          # several at once, props and ships too
        [--with syndicate_hand scrap_bruiser]   also a line-up of these looks beside it, for size and style
        [--pose AnchorSlam:18]                  frames (24 a second) to show instead of the two AttackMelee ones
        [--shipped]                             what is in the Unity project now; exports nothing
        [--out DIR] [--keep-clone]

Uses the game's own shader and daylight. Unity shows what Blender hides: one-sided faces vanish, buried trim shows as
flecks. It takes one to three minutes, mostly Unity compiling the clone, so preview related assets in one run.
The export goes through the same budget check as tools/gate.py, but this is only a preview: tools/gate.py still ships it.
"""
import argparse
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from blender_launch import BLENDER, in_blender, script_args  # noqa: E402

UNITY = Path(os.environ.get("RANSOM_UNITY", ROOT.parent / "Ransom_Skies_Unity_Project")).resolve()
QUALITIES = ("HQ", "LQ")
CLIP_FPS = 24
UNITY_TIMEOUT = 420
QUALITY_LINE = 'public static string Quality => HighDefinition ? "HQ" : "LQ";'
CHARACTER_VIEWS = "front, back, {poses}, walk, close up, close up in the dark"
STATIC_VIEWS = "front, three-quarter, side, back, top, in the dark"


class PreviewError(Exception):
    pass


# ---- Inside Blender: export the variants and write down what the manifest would say about them.

def export_in_blender(folder, bases):
    sys.path.insert(0, str(ROOT / "tools/blender"))
    import catalog
    import gate
    import palette
    emb, tiers, entries = gate.enforcer(), dict(catalog.all_variants()), {}
    for base in bases:
        entry = entries[base] = {"variants": {}, "sockets": {}, "default_faction": catalog.DEFAULT_FACTIONS.get(base, palette.DEFAULT_FACTION)}
        for quality in QUALITIES:
            name = f"{base}_{quality}"
            if name not in tiers:
                print(f"[preview] FAIL {name}: not in the catalog")
                continue
            report = gate.export_variant(emb, name, tiers[name], folder)
            state = "ok" if report.get("passed") else "FAIL " + "; ".join(map(str, report.get("violations") or ["no reason given"]))
            print(f"[preview] {name}: {report.get('final_tris', '?')} / {report.get('max_tris', '?')} tris, {state}")
            entry["variants"][quality] = {"tier": tiers[name], "tris": report.get("final_tris", 0)}
            entry["sockets"][quality] = catalog.sockets_for(name)
    (Path(folder) / "entries.json").write_text(json.dumps(entries))


# ---- Outside Blender.

def export(folder, bases):
    folder.mkdir()
    cmd = [BLENDER, "-b", "--factory-startup", "--python", str(Path(__file__).resolve()), "--", "--export-to", str(folder), *bases]
    run = subprocess.run(cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    lines = [line for line in run.stdout.splitlines() if line.startswith("[preview]")]
    print("\n".join(lines))
    missing = [f"{b}_{q}" for b in bases for q in QUALITIES if not (folder / f"{b}_{q}.glb").exists()]
    if missing or not (folder / "entries.json").exists() or any("FAIL" in line for line in lines):
        if not any("FAIL" in line for line in lines):
            print("\n".join(run.stdout.splitlines()[-25:]))
        raise PreviewError(f"Blender didn't export {', '.join(missing) or 'everything'}")
    return json.loads((folder / "entries.json").read_text())


def clone_project(clone):
    (clone / "Library").mkdir()
    # Left out: the script build cache, which only works at the original path, and the editor's MCP bridge, which
    # stalls batch runs.
    library = [p for p in (UNITY / "Library").iterdir() if p.name not in ("Bee", "AI.MCP")]
    parts = [UNITY / p for p in ("Assets", "Packages", "ProjectSettings")] + library
    with ThreadPoolExecutor() as pool:
        list(pool.map(lambda p: subprocess.run(["cp", "-c", "-R", "-p", str(p), str(clone / p.relative_to(UNITY))], check=True), parts))
    kit = clone / "Assets/Game/Scripts/KitArt.cs"
    text = kit.read_text()
    if text.count(QUALITY_LINE) != 1:
        raise PreviewError("KitArt.Quality has changed in Unity; update QUALITY_LINE in tools/unity_preview.py")
    kit.write_text(text.replace(QUALITY_LINE, 'public static bool ForceLow; public static string Quality => HighDefinition && !ForceLow ? "HQ" : "LQ";'))
    shutil.copy2(ROOT / "tools/unity/AssetPreview.cs", clone / "Assets/Game/Editor/AssetPreview.cs")


def plan(options, entries, manifest, content):
    """What to draw, and the game data with every asset wired in. Returns (items, changed content or None)."""
    items, changed = [], False
    looks = {look["id"]: look for look in content["looks"]}
    prefabs = UNITY / "Assets/Game/Resources/Art"
    for asset in options.assets:
        faction = (entries.get(asset) or manifest["assets"].get(asset) or {}).get("default_faction", "Crimson")
        if not asset.startswith("SK_"):
            items.append({"asset": asset, "look": "", "faction": faction, "before": not options.shipped and (prefabs / f"{asset}_HQ.prefab").exists()})
            continue
        owners = [look for look in content["looks"] if look["asset"] == asset]
        look = looks[options.look] if options.look else next((o for o in owners if not o.get("variantOf")), owners[0] if owners else None)
        known = look is not None
        if not known:
            look = {"id": f"preview_{asset}", "asset": asset, "faction": faction, "weaponR": "", "weaponL": "", "gunR": "", "gunL": "", "portrait": ""}
            content["looks"].append(look)
            changed = True
        before = known and not options.shipped and (prefabs / f"{look['asset']}_HQ.prefab").exists()
        for key, value in (("asset", asset), ("weaponR", options.weapon), ("gunR", options.gun)):
            if value and look.get(key) != value:
                look[key], changed = value, True
        items.append({"asset": asset, "look": look["id"], "faction": look["faction"], "before": before})
    return items, content if changed else None


def check_names(options, content):
    """Catches a mistyped name now rather than after the slow part."""
    known = {look["id"] for look in content["looks"]}
    unknown = [name for name in options.crew + ([options.look] if options.look else []) if name not in known]
    if unknown:
        sys.exit(f"[preview] no such look in game_content.json: {', '.join(unknown)}")
    absent = [a for a in options.assets if options.shipped and not (UNITY / f"Assets/Game/Resources/Art/{a}_HQ.prefab").exists()]
    if absent:
        sys.exit(f"[preview] not in the Unity project yet: {', '.join(absent)}")


def stage(staging, exported, entries, manifest, content):
    """The files the clone gets after its 'before' pictures, laid out as under Assets/Game."""
    models, resources = staging / "Art/Kit/Models", staging / "Resources"
    models.mkdir(parents=True)
    resources.mkdir()
    for glb in exported.glob("*.glb"):
        shutil.copy2(glb, models / glb.name)
    manifest["assets"].update(entries)
    (staging / "Art/Kit/asset_manifest.json").write_text(json.dumps(manifest))
    # The importer bakes only what this lists, and the project's own copy still lists the last thing synced.
    (staging / "Art/Kit/.sync_request.json").write_text(json.dumps({"assets": list(entries)}))
    if content:
        (resources / "game_content.json").write_text(json.dumps(content))


def render(clone, request, log):
    version = re.search(r"m_EditorVersion:\s*(\S+)", (UNITY / "ProjectSettings/ProjectVersion.txt").read_text()).group(1)
    unity = f"/Applications/Unity/Hub/Editor/{version}/Unity.app/Contents/MacOS/Unity"
    env = {**os.environ, "UNITY_MCP_DISABLE_BATCH": "1", "PREVIEW_REQUEST": str(request)}
    cmd = [unity, "-batchmode", "-quit", "-projectPath", str(clone), "-executeMethod", "Airships.EditorTools.AssetPreview.Run", "-logFile", str(log)]
    try:
        subprocess.run(cmd, env=env, timeout=UNITY_TIMEOUT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except subprocess.TimeoutExpired:
        raise PreviewError(f"Unity took over {UNITY_TIMEOUT}s and was stopped; log: {log}")
    text = log.read_text(errors="ignore") if log.exists() else ""
    for note in sorted(set(re.findall(r"^\[preview\] note: .*", text, re.M))):
        print(note)
    if "[preview] done" not in text:
        reasons = list(dict.fromkeys(re.findall(r"^.*(?:error CS\d+|Exception: ).*$", text, re.M)))[:6]
        raise PreviewError("Unity didn't finish:\n  " + "\n  ".join(reasons or ["no error found in the log"]) + f"\n  log: {log}")


def remove(folder):
    for _ in range(4):  # Unity's helpers can still be writing for a moment after it quits.
        shutil.rmtree(folder, ignore_errors=True)
        if not folder.exists():
            return
        time.sleep(2)
    print(f"[preview] couldn't delete {folder}; it's safe to delete by hand")


def parse(args):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("assets", nargs="+")
    parser.add_argument("--look")
    parser.add_argument("--weapon")
    parser.add_argument("--gun")
    parser.add_argument("--with", dest="crew", nargs="+", default=[], metavar="LOOK")
    parser.add_argument("--pose", action="append", default=[], metavar="CLIP:FRAME")
    parser.add_argument("--shipped", action="store_true")
    parser.add_argument("--out", type=Path, default=Path(tempfile.gettempdir()) / "unity_preview")
    parser.add_argument("--keep-clone", action="store_true")
    options = parser.parse_args(args)
    options.assets = list(dict.fromkeys(re.sub(r"_(HQ|LQ)$", "", a) for a in options.assets))
    characters = [a for a in options.assets if a.startswith("SK_")]
    if len(characters) != 1 and (options.look or options.weapon or options.gun):
        parser.error("--look, --weapon and --gun need exactly one SK_ asset")
    if options.shipped and (options.look or options.weapon or options.gun):
        parser.error("--shipped shows the game as it is, so it can't take --look, --weapon or --gun")
    return options


def main():
    options = parse(sys.argv[1:])
    signal.signal(signal.SIGTERM, lambda *_: sys.exit("[preview] stopped"))  # So the clone is still deleted.
    started = time.time()
    options.out.mkdir(parents=True, exist_ok=True)
    out = options.out.resolve()
    for old in [out / f"{a}.png" for a in options.assets] + [out / "lineup.png"]:
        old.unlink(missing_ok=True)  # So a failed run can't pass off an old picture as new.
    game = UNITY / "Assets/Game"
    manifest = json.loads((game / "Art/Kit/asset_manifest.json").read_text())
    content = json.loads((game / "Resources/game_content.json").read_text())
    poses = [p.partition(":") for p in options.pose] or [("AttackMelee", ":", "9"), ("AttackMelee", ":", "14")]
    check_names(options, content)
    work = Path(tempfile.mkdtemp(prefix="unity_preview_")).resolve()
    clone = work / "project"
    clone.mkdir()
    try:
        with ThreadPoolExecutor() as pool:
            cloning = pool.submit(clone_project, clone)
            entries = {} if options.shipped else pool.submit(export, work / "export", options.assets).result()
            cloning.result()
        items, new_content = plan(options, entries, manifest, content)
        if not options.shipped:
            stage(work / "staging", work / "export", entries, manifest, new_content)
        request = work / "request.json"
        request.write_text(json.dumps({
            "staging": "" if options.shipped else str(work / "staging"), "output": str(out), "items": items,
            "crew": options.crew, "poses": [{"clip": clip, "time": int(frame or 0) / CLIP_FPS} for clip, _, frame in poses]}))
        render(clone, request, out / f"{options.assets[0]}.log")
    except PreviewError as error:
        sys.exit(f"[preview] {error}")
    finally:
        if options.keep_clone:
            print(f"[preview] clone kept at {clone}")
        else:
            remove(work)
    for item in items:
        views = CHARACTER_VIEWS.format(poses=", ".join(f"{c} {f or 0}" for c, _, f in poses)) if item["look"] else STATIC_VIEWS
        rows = (["in the game now"] if item["before"] else []) + (["HQ", "LQ"] if options.shipped else ["new HQ", "new LQ"])
        print(f"[preview] {out / (item['asset'] + '.png')}\n[preview]   rows: {', '.join(rows)}; columns: {views}")
    if options.crew:
        print(f"[preview] {out / 'lineup.png'}: {', '.join(options.crew)}")
    print(f"[preview] {time.time() - started:.0f}s")


if __name__ == "__main__":
    if in_blender():
        arguments = script_args()
        export_in_blender(arguments[1], arguments[2:])
    else:
        main()
