# SweetHome3D models as glTF (in-house POC asset library)

1510 furniture/prop models and 392 tileable surface textures, converted from the
free Sweet Home 3D catalogs (originally YoannDev90/SweetHome3D-Packs, v1.9.3).
They're **placeholders for game/digital-twin POCs**. Replace them with our own assets later.

## Layout

```
models/<category>/<name>.glb     one self-contained GLB per model (textures embedded)
textures/<category>/<name>.jpg   standalone tileable textures (floor, wall, sky, ...)
catalog.json                     full metadata for every model + texture (source of truth)
MODELS.md                        compact one-line-per-item list, grouped by category (grep this)
LICENSE.md                       original licenses / attribution terms
```

## How to pick a model (for agents)

1. `grep -i "sofa" MODELS.md`: each line is `name | file | W x D x H cm | triangles | license | tags`.
2. For more fields (door/window, light source, shelf elevations), look the `file` up in `catalog.json`.
3. Prefer low `triangles` for scenes with many instances.

## Model conventions (all GLBs are normalized)

- Units: **meters**. Up: **+Y**. Front of the object faces **+Z**.
- Origin: bounding box center on X/Z, **bottom at Y=0**, so you can drop it straight on the floor.
- Already scaled to real-world size (`sizeCm`: width=X, height=Y, depth=Z). No extra scaling is needed.
- Separate parts (e.g. door sash, lamp shade) stay as separate meshes/nodes.

## Useful `catalog.json` fields (Sweet Home 3D semantics, values in cm)

| field | meaning |
|---|---|
| `id`, `name`, `category`, `tags` | identification / search |
| `sizeCm` | real-world dimensions |
| `elevation` | default height above floor (e.g. wall cabinets, ceiling lamps) |
| `movable` | false for fixed things (trees, fixtures) |
| `doorOrWindow`, `doorOrWindowWallThickness`, `doorOrWindowWallDistance`, `doorOrWindowSash*`, `doorOrWindowCutOutShape` | wall opening info |
| `lightSourceX/Y/Z`, `lightSourceColor`, `lightSourceDiameter` | light emitter position(s) in cm, measured from the box's left (X), back (Y in plan, so glTF Z) and bottom (Z in plan, so glTF Y). Colors are `#RRGGBB`. Several lights are space-separated strings. |
| `dropOnTopElevation`, `shelfElevations` | where items can be placed on top / inside |
| `triangles`, `fileKB` | weight of the asset |
| `creator`, `license`, `pack` | attribution |

Textures: `tileSizeCm` is the real-world size one image tile covers.

## Rebuilding

`tools/build.sh <dir-with-.sh3f/.sh3t> [workdir]` re-runs the whole pipeline (needs Blender 4.2+ and python3).
`tools/parse.py` reads the catalogs, `tools/convert.py` converts OBJ to normalized GLB in Blender,
and `tools/finalize.py` writes `models/`, `textures/`, `catalog.json` and `MODELS.md`.
`tools/render.py` renders preview PNGs.

## Known gaps

- About 40 texture references in the source models pointed to files missing from the original packs
  (absolute Windows paths, unused bump/normal maps). Those surfaces render with their base color only, as they did in Sweet Home 3D.

## License

Models keep their original licenses (CC-0, CC-BY, Free Art). See `license`/`creator` per model
in `catalog.json`, and `LICENSE.md`. In-house use only. Credit CC-BY creators if anything ships.
