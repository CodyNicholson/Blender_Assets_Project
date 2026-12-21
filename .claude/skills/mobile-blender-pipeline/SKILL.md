---
name: mobile-blender-pipeline
description: Mobile game asset budgets and the deterministic bpy enforcer script (triangle, material, UV, pivot, and bone gates plus GLB export). Use when optimizing or validating a Blender mesh for assets/models/production/.
---

# Mobile Blender Pipeline

Never export directly into `assets/models/production/`. Every new or changed mesh goes through this gate (Claude
delegates to the `mobile-asset-optimizer` subagent in `.claude/agents/mobile-asset-optimizer.md`; Gemini follows this
skill directly as a checklist).

## 1. Strict Mobile Performance Budgets

Every asset belongs to one of three tiers (default: `prop`). Airships are `hero` tier. Naming follows
`SM_<Category>_<Name>` (static) and `SK_<Name>` (skinned), with `_HQ` or `_LQ` suffix (`_LQ` uses `*_low` tiers).

| Tier | Max Triangles | Max Material Slots | Atlas Resolution | Max UV Maps | Max Bones | Max Bone Weights/Vert | Pivot / Scale |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`hero`** (Playable characters, bosses, airships) | `4,500` | `2` | `1024x1024` | `1` (`UVMap`) | `60` | `4` | `(0,0,0)` bottom-center, `Scale (1,1,1)` |
| **`environment`** (Buildings, large terrain) | `1,500` | `1` | `1024x1024` | `1` (`UVMap`) | `0` | `0` | `(0,0,0)` bottom-center, `Scale (1,1,1)` |
| **`prop`** (Pickups, crates, weapons, clutter) | `800` | `1` | `512x512` | `1` (`UVMap`) | `0` | `0` | `(0,0,0)` bottom-center, `Scale (1,1,1)` |
| **`hero_low`** (`_LQ` ships, characters) | `1,500` | `1` | `256x256` | `1` (`UVMap`) | `24` | `4` | `(0,0,0)` bottom-center, `Scale (1,1,1)` |
| **`environment_low`** (`_LQ` environment) | `600` | `1` | `256x256` | `1` (`UVMap`) | `0` | `0` | `(0,0,0)` bottom-center, `Scale (1,1,1)` |
| **`prop_low`** (`_LQ` props) | `250` | `1` | `128x128` | `1` (`UVMap`) | `0` | `0` | `(0,0,0)` bottom-center, `Scale (1,1,1)` |

Tiers and limits are enforced in code via `BUDGET_TIERS` inside `scripts/enforce_mobile_budget.py`.

## 2. Deterministic Enforcer Script

`scripts/enforce_mobile_budget.py` runs inside Blender and exposes:

- `optimize_and_validate_asset(asset_name, tier, export_dir, preview_path)`: joins visible meshes, cleans, decimates,
  snaps the pivot, enforces a single `UVMap`, audits materials and bones, and exports a `.glb` only if every gate
  passes. Returns a report dict.
- `bake_materials_to_atlas(asset_name, tier)`: merges all materials into one baked albedo atlas. Run it after a
  material violation, then re-run the optimizer. The existing UVs are kept on that re-run because the material now
  uses an image texture.

The optimizer edits the open scene destructively: every visible mesh is joined into one object and decimation is
applied. Keep only the asset being processed visible.

## 3. Mandatory Execution Workflow

### Catalog assets (everything built by `tools/blender/`): one command
Batch every asset registered in `tools/blender/catalog.py` into a single headless call. It runs HQ and LQ variants
in one Blender pass and renders one review sheet per asset:

```bash
python3 tools/gate.py <SK_or_SM_Name> [<more names>...]
```

### Interactive assets (built by hand in a live Blender session): Blender MCP
Only when the asset exists in the open Blender scene and not in the catalog:
1. Inspect with `get_scene_info` (`fields: ["details", "materials", "modifiers", "hidden"]`). Stop if unrelated
   meshes are visible.
2. Load `.claude/skills/mobile-blender-pipeline/scripts/enforce_mobile_budget.py` by absolute path via
   `importlib.util.spec_from_file_location` inside `execute_blender_code`, then call
   `optimize_and_validate_asset(asset_name=..., tier=..., export_dir="assets/models/production")`.
3. On a **material violation only**, run `bake_materials_to_atlas(name, tier=...)` and re-run the enforcer. On any
   other violation, report FAIL—do not loop.
4. Render one sheet with `look` (`mode: "angles"`, `shading: "material"`).

## 4. Visual Verification (one image per asset)
Open each asset's single sheet (HQ row over LQ row: front, three-quarter, back, plus mid-walk pose for rigged assets).
Check for inverted normals or missing faces, collapsed silhouettes or pinched limbs, unintended floating geometry, and
on the pose, pieces that don't follow the body. Do not open individual view renders. Any defect fails the gate even
when the enforcer passed: delete that `.glb` and report FAIL with the defect.

## 5. Report Format (terse)
Return one block per variant (plus a line only for a defect or violation):

```text
[MOBILE ASSET GATE: PASS | FAIL]
- Asset: <asset_name>.glb (Tier: <tier>)
- Triangles: <initial> -> <final> / <max>
- Visual Check: <one sentence>
- Output Path: <export_path or "BLOCKED - reason">
```
