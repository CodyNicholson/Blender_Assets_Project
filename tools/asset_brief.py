#!/usr/bin/env python3
"""Everything needed to write one asset, in one read, so nobody has to explore tools/blender/ first: the
helpers to call (with signatures), the asset's own code if it exists, a finished example, its sockets, and
the exact lines to register it next to. Read live from the code, so it can't go stale. Changes nothing.

    python3 tools/asset_brief.py SK_NewName                     # new: shows a default example
    python3 tools/asset_brief.py SK_Hask SM_Prop_Linstock       # existing: shows their own code
    python3 tools/asset_brief.py SK_NewName --like SK_Odessa    # pick the example (--like none for no example)
    python3 tools/asset_brief.py SK_NewName --names             # also list every asset you could pass to --like

CLAUDE.md covers the conventions (axes, budgets, palette groups); this prints what's in the code.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from blender_launch import ROOT, ensure_blender, script_args  # noqa: E402

ensure_blender(__file__, tags=("",))  # Keep every line: this prints source code, not tagged log lines.

import inspect  # noqa: E402
import re  # noqa: E402

import catalog  # noqa: E402
import characters  # noqa: E402
import fleet_ships  # noqa: E402
import fx_catalog  # noqa: E402
import kit  # noqa: E402
import palette  # noqa: E402
import story_characters  # noqa: E402
import story_env  # noqa: E402
import story_props  # noqa: E402
import story_ships  # noqa: E402

KINDS = {  # prefix: (kind, default example, modules whose shared helpers are listed)
    "SK_": ("character", "SK_Odessa", [story_characters]),
    "SM_Prop_": ("prop", "SM_Prop_LightningStaff", [story_props]),
    "SM_Env_": ("environment", "SM_Env_CloudBreakPier", [story_env]),
    "SM_Ship_": ("ship", "SM_Ship_Mirage", [story_ships, fleet_ships]),
}
LONG = 160  # Lines of example code to print before cutting it off.


def kind_of(base):
    for prefix, kind in KINDS.items():
        if base.startswith(prefix):
            return kind
    sys.exit(f"{base}: names start with {', '.join(KINDS)}")


def where(obj):
    return f"{Path(inspect.getsourcefile(obj)).relative_to(ROOT)}:{inspect.getsourcelines(obj)[1]}"


def signature(fn):
    args = str(inspect.signature(fn)).replace("(self, ", "(").replace("(self)", "()")
    doc = " ".join((inspect.getdoc(fn) or "").split())
    return f"  {fn.__name__}{args}" + (f"  # {doc[:90]}" if doc else "")


def functions(module):
    return [f for _, f in inspect.getmembers(module, inspect.isfunction) if f.__module__ == module.__name__]


def print_source(fn, limit=None):
    lines = inspect.getsource(fn).rstrip().split("\n")
    print(f"--- {where(fn)}")
    print("\n".join(lines[:limit]))
    if limit and len(lines) > limit:
        print(f"    ... {len(lines) - limit} more lines")


def cast_name(base):
    return catalog.STORY_CAST.get(base)


def exists(base):
    return base in catalog.STATIC or base in catalog.SKELETAL or f"{base}_HQ" in dict(catalog.all_variants())


def users_of(feature):
    return [n for n, hero in story_characters.CAST.items() if any(f[0] == feature for f in hero.features)]


def one_character(feature):
    """True for a feature that is one character's whole look, not a piece to reuse."""
    own = [n for n in users_of(feature) if len(story_characters.CAST[n].features) == 1]
    return bool(own) or (len(users_of(feature)) < 2 and len(inspect.getsourcelines(story_characters.FEATURES[feature])[0]) > 30)


def cast_line(name):
    """Where the character is registered: this repo has three modules with cast entries."""
    for module in ("story_characters", "character_styles", "pirate_captains"):
        for i, line in enumerate((ROOT / f"tools/blender/{module}.py").read_text().split("\n"), 1):
            if re.match(rf'\s*(CAST\[)?"{name}"\]?\s*[:=]\s*(Hero|[a-z.]*replace)', line):
                return f"tools/blender/{module}.py:{i}"
    return "(entry built in code: grep its name)"


def print_asset(base, limit=None):
    """The asset's own code: its builder, and for a character its Hero entry and own feature functions."""
    if base in catalog.STATIC:
        fn = catalog.STATIC[base][1]
        if fn.__name__ == "<lambda>":
            print(f"--- {base} is built by a shared builder: see {where(fn)}")
        else:
            print_source(fn, limit)
    elif cast_name(base):
        name = cast_name(base)
        hero = story_characters.CAST[name]
        default = story_characters.Hero()
        fields = [f"{k}={v!r}" for k, v in vars(hero).items() if v != getattr(default, k)]
        print(f'--- {cast_line(name)}\n"{name}": Hero({", ".join(fields)})')
        for feature, *_ in hero.features:
            others = [n for n in users_of(feature) if n != name]
            fn = story_characters.FEATURES[feature]
            if len(others) > 2 and not one_character(feature):
                print(f"--- {feature}: a shared piece, {where(fn)}")
            else:
                if others:
                    print(f"--- note: changing {feature} also changes {', '.join(others)}")
                print_source(fn, limit)
        if name in story_characters.EXTRA_CLIPS:
            print(f"--- own clips: {', '.join(story_characters.EXTRA_CLIPS[name])} (don't rename; the game plays them)")
    else:
        print(f"--- {base} has its own module: grep its name in tools/blender/catalog.py")
    if exists(base):
        print(f"sockets (HQ, glTF space, from the pivot): {catalog.sockets_for(f'{base}_HQ')}")


def print_common():
    print("\n## Mesh calls (kit.py)")
    print("\n".join(signature(f) for name, f in vars(kit.MeshBuilder).items()
                    if inspect.isfunction(f) and not name.startswith("_") and name not in ("recentre_to_bottom", "to_object")))
    print("  A radius of exactly 0 (a tube's r1, a lathe's end) leaves zero-area triangles that the gate strips and "
          "the validator then reports: use 0.001 to 0.004 for points.")
    print(f"\n## Swatches\n  {' '.join(n for n, _, _ in palette.SWATCHES)}\n  factions: {' '.join(palette.FACTIONS)}")


def print_helpers(kind, modules):
    for module in modules:
        print(f"\n## Helpers in {Path(module.__file__).name}")
        own = []
        for fn in functions(module):
            arg = next(iter(inspect.signature(fn).parameters), "")
            builders = {b for _, b in catalog.STATIC.values()}
            if kind == "character":
                if arg != "ctx" or fn.__name__ == "_face":
                    continue
                if fn.__name__ in story_characters.FEATURES and one_character(fn.__name__):
                    own.append(fn.__name__)
                    continue
            elif fn in builders:
                continue
            print(signature(fn))
        if own:
            print(f"  One character's own look (good --like sources, not for reuse): {' '.join(own)}")


def print_body():
    print("\n## Hero fields and the base body (scale 1, width 1)")
    print(inspect.getsource(story_characters.Hero).rstrip())
    print("Body outlines, as rows of (half-width x, half-depth y, height z), unscaled:")
    print(f"  _BASE_CHEST = {story_characters._BASE_CHEST}  # the bare chest\n  _COAT_FRONT = {story_characters._COAT_FRONT}  # long_coat's outer surface")
    joints = characters._joints(1.0, 1.0)
    print("ctx.joints, head -> tail: " + "; ".join(
        f"{b} {' -> '.join(str(tuple(round(c, 2) for c in p)) for p in ends)}" for b, ends in joints.items() if not b.endswith(".R")))
    print("  (.R mirrors .L across x = 0)")
    print_source(characters._torso)
    print_source(characters._tiers)


def last_line(path, pattern, after=None):
    """The last line matching pattern, searched from `after` to the end of that block."""
    lines = (ROOT / path).read_text().split("\n")
    start = next(i for i, line in enumerate(lines) if after is None or line.startswith(after))
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith(("}", ")", "]"))), len(lines)) if after else len(lines)
    found = [i for i in range(start, end) if re.search(pattern, lines[i])]
    i = found[-1] if found else start
    text = lines[i].strip()
    return f"{path}:{i + 1}  after  {text if len(text) < 110 else text[:107] + '...'}"


def print_registration(base, kind):
    print(f"\n## Register {base}")
    tools = "tools/blender"
    if kind == "character":
        print(f"  feature function  {tools}/story_characters.py  just above  FEATURES = {{")
        print(f"  FEATURES          {last_line(f'{tools}/story_characters.py', r'^    [a-z_, ]+,$', 'FEATURES = ')}")
        print(f"  CAST              {tools}/story_characters.py  \"{base[3:]}\": Hero(...), before the closing brace above  def _face(")
        print(f"  faction           {last_line(f'{tools}/catalog.py', r'SK_', 'DEFAULT_FACTIONS = ')}")
        return
    module, prefix = {"prop": ("story_props", "SM_Prop_"), "environment": ("story_env", "SM_Env_"), "ship": ("fleet_ships", "SM_Ship_")}[kind]
    print(f"  builder           {tools}/{module}.py  def {re.sub(r'(?<!^)(?=[A-Z])', '_', base[len(prefix):]).lower()}(mb, hq), at the end of the builders")
    if kind == "ship":
        print("  FLEET_SHIPS and FLEET_FACTIONS  at the end of tools/blender/fleet_ships.py (its icon follows from FLEET_SHIPS)")
        return
    print(f"  STATIC            {last_line(f'{tools}/catalog.py', prefix + r'.*' + module, 'STATIC = ')}")
    print(f"  faction           {last_line(f'{tools}/catalog.py', prefix, 'DEFAULT_FACTIONS = ')}")
    if kind == "prop":
        print(f"  if it's held      add to HELD_MELEE or HELD_GUNS in {tools}/catalog.py, with grip and trail_tip (or muzzle) sockets")
        print(f"  weapon icon       {last_line(f'{tools}/fx_catalog.py', r'Weapon_', 'MODEL_ICONS = ')}")


def main():
    args = script_args()
    like = None
    if "--like" in args:
        i = args.index("--like")
        like = args[i + 1]
        del args[i:i + 2]
    names = "--names" in args
    bases = [re.sub(r"_[HL]Q$", "", a) for a in args if not a.startswith("--")]
    if not bases:
        sys.exit(__doc__)
    if like not in (None, "none") and not exists(like):
        sys.exit(f"--like {like}: no such asset")
    seen = set()
    for base in dict.fromkeys(bases):
        kind, example, modules = kind_of(base)
        old = exists(base)
        print(f"\n# {base}: {'existing' if old else 'NEW'} {kind}")
        if old:
            print_asset(base)
        else:
            print_registration(base, kind)
        if kind in seen:
            continue
        if not seen:
            print_common()
        seen.add(kind)
        print_helpers(kind, modules)
        if kind == "character":
            print_body()
        pick = like if like not in (None, "none") and kind_of(like)[0] == kind else example
        # An existing asset is its own best example, so it only gets another one if asked for.
        if like != "none" and pick not in bases and (not old or like == pick):
            print(f"\n## Example: {pick}")
            print_asset(pick, LONG)
        if names:
            print(f"\n## Every {kind}\n  {' '.join(b for b in [*catalog.STATIC, *catalog.SKELETAL] if kind_of_or_none(b) == kind)}")


def kind_of_or_none(base):
    return next((kind for prefix, (kind, _, _) in KINDS.items() if base.startswith(prefix)), None)


main()
