# Sunday 6 December 2026 — 40 dated stories

Session **3c** changes only the flatness of the existing edition. All page text,
panels, number boxes, status pills, strips, flags, register, DATE CHECK and ticker
are flat and unlit. The twelve card illustrations and the world/Middle East map
retain their existing 3D artwork. Story content, fonts, sizes and layout remain
the session 3b edition.

Sol worked alone: no delegation, subagents, web access, news verification,
downloads, initialization or card rendering in this session.

## Deliverable

- Final: [assets/entry.png](assets/entry.png), 1024 × 1024 RGB PNG, ≤1 MiB.
- New page scene: [blender_scene4.py](blender_scene4.py).
- Inspectable Blender scene: [assets/session3c/page_flat.blend](assets/session3c/page_flat.blend).
- Unchanged 13 original PNGs: [assets/session3/](assets/session3/).
- Reused map pixels and original flat flag sprites: [assets/session3c/](assets/session3c/).
- Locked content: [SOURCES.md](SOURCES.md), unchanged.
- Actual Blender object audit: [flatness3c.json](flatness3c.json).
- Two-directory export and preservation proof: [verification3c.json](verification3c.json).
- Completion and commit status: [SESSION3.md](SESSION3.md).

```sh
python3 main.py --output /tmp/news-image-export/entry.png
```

Default output is `/output/entry.png`. The asset is resolved beside the script,
independently of the working directory. Export uses Python's standard library
only, without Pillow, Blender, fonts, network access or a clock. Image bytes are
copied unchanged.

## Rebuild the flat page

Blender **5.3.0**, CPU Cycles, eight threads, Xvfb and the same system Noto Sans
Display Condensed Regular/Bold/Black fonts. Rebuild always reuses the supplied
card images and preserved maps; it never invokes the card renderer.

```sh
python3 main.py --rebuild --output /tmp/news-image-export/entry.png
```

Or render directly:

```sh
xvfb-run -a ~/workspace/tools/blender/current/blender -b -noaudio -t 8 --python blender_scene4.py
```

The new scene was first reconstructed from the reference image and locked table
before reading `blender_scene3.py`. Its font, size, position and content values
were then compared with the historical page parameters to retain them exactly.
The original 3b scene is not imported, executed or changed.

All FONT curves have dimensions 2D, extrude 0, bevel depth 0 and offset 0.
All panels are single planar meshes with every local vertex Z equal to zero,
no thickness and no modifiers. Text and panels use only emission, have
`visible_shadow=False`, and cannot receive scene lighting or shadows.
There are no lights; the camera is orthographic. All forty map-number labels
are flat text over flat discs. Dithering is disabled for uniform printed color.

The existing 3D map pixels were cropped losslessly from the original local
3b entry. The original shaded map label faces are covered by the flat labels.
The preserved map files and flag atlas make subsequent rebuilds independent of
the historical entry. The thirteen original card PNGs remain byte-identical.

Synchronous writes finish before the Blender process exits directly to avoid
the host's PulseAudio shutdown stall. This sandbox's Xvfb wrapper returns 1 even
when Blender completes successfully. `main.py` accepts that status only with
the full session 3c anchor/round completion marker.

## Verification

```sh
python3 verify3c.py
```

The standard-library check verifies PNG chunks/CRCs, RGB raster length,
1024 × 1024 resolution, ≤1 MiB, and byte-identical exports from the repository
and `/tmp`. It also verifies all 40 source rows, all 13 unchanged card PNGs,
unchanged locked inputs, all 240 page text objects against the original content,
font, size and position, and forty flattened map labels. The Blender audit
records the actual curve, panel, material and shadow settings.

## Provenance

- Anchor: `e53d71ffd3837137f45a69ebcc24ee4bb3e11b94`.
- Existing drand quicknet round: **34587303**; initialization was not rerun.
- Session 3c base: `40ac05d3763571b6d0fcbff9f289918707648782`.
- `SOURCES.md`, `news3_data.py`, old scenes and `assets/session3/*.png` are unchanged.
- Earlier session 3b verification files remain historical records.
- No GitHub push is performed. Local commit status is recorded in SESSION3.md.
