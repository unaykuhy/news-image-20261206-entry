# Sunday 6 December 2026 — unpadded numbers, aligned register dates

Session **3f** updates the committed session 3e page (`609019c`): all 37
register date/status/source lines now start at the same left edge as their
headline in each column. Their complete contents and two-line entries are
unchanged. Unpadded story numbers, the 3d layout and large type sizes remain.
Headlines use **Liberation Serif Regular**;
body text uses **Noto Sans Display Condensed Medium**, with dark ink on light
paper or white ink on dark strips. Text has no extrusion, bevel, outline,
lighting or shadow. Panels remain planar and unlit.

The twelve-card, four-column grid, two-column register, six number boxes, UTC
strip, two geographic locators, DATE CHECK, status key and market ticker remain.
Each card puts its reused illustration beside its headline to make room for
larger type. Summaries, every story, status and source are unchanged from 3d.
The locked 40-story table, dates and supplied times are unchanged. The register
uses uppercase headlines and metadata; the heading explicitly defines UTC and
`time n/s` as no supplied time. Leads 1–3 retain their dates, statuses and full
outlet attributions on their cards. All three Gambia count snapshots remain.

## Deliverable and export

- Final: [assets/entry.png](assets/entry.png), 1024 × 1024 RGB PNG, ≤1 MiB.
- Targeted compositor edits: [blender_scene5.py](blender_scene5.py).
- Inspectable scene: [assets/session3f/page_large_type.blend](assets/session3f/page_large_type.blend).
- Per-object typography/flatness/alignment audit: [typography3f.json](typography3f.json).
- Two-directory export and preservation proof: [verification3f.json](verification3f.json).
- Crop inspection and completion record: [SESSION3.md](SESSION3.md).

```sh
python3 main.py --output /tmp/news-image-export/entry.png
```

Default output is `/output/entry.png`. `main.py` resolves the baked asset beside
the script, independently of the working directory. It uses Python's standard
library only, without Pillow, fonts, Blender, a clock or network access. It
copies the final PNG bytes unchanged.

## Typography and crop evidence

Sizes below are **measured capital ink heights in the final 1024 px image**,
not nominal em sizes. For the body font, 8.6 px of capital ink corresponds to
approximately 17.48 px em. No page text is below 8.6 px capital height.
`typography3f.json` records both units, positions and measured bounds for every
text object. Register rows use measured glyph heights to prevent overlap.

| Zone | Capital ink height, px |
|---|---:|
| Masthead / edition badge / kicker | 36 / 17 / 10.5 |
| Three lead sub-headlines / UTC strip | 10 / 9.5 |
| Six number values / labels | 20 / 8.6 |
| Card headline / number / region | 12.4 / 13 / 8.6 |
| Card summary / WHY IT MATTERS | 9 / 8.6 |
| Card status / date-time / source | 8.6 / 8.6 / 8.6 |
| Register heading / number / headline / metadata | 10–11 / 10 / 10 / 8.6 |
| Map numbers / captions | 8.6 / 9–10 |
| Gambia snapshots / additional particulars | 9.5 / 9.1 |
| DATE CHECK heading / exclusions | 10.5 / 9.2 |
| Status definitions / ticker | 9.7 / 8.6–9.2 |

`verify3f.py` generates a lossless nearest-neighbor **3× register crop** at
`assets/session3f/crop_register.png` and checks all 37 metadata text origins
against their headlines. The session 3e crop set remains available under
`assets/session3e/`.

## Rebuild and verify

Blender **5.3.0**, CPU Cycles, up to 64 adaptive samples, fixed seed, eight
threads, Xvfb, orthographic camera and a 1 px Blackman–Harris pixel filter.
The rendered RGB pixels are losslessly repacked with standard-library
zlib; there is no palette reduction, quantization or resampling.

```sh
python3 main.py --rebuild --output /tmp/news-image-export/entry.png
python3 verify3f.py
```

Direct composition:

```sh
xvfb-run -a ~/workspace/tools/blender/current/blender -b -noaudio -t 8 --python blender_scene5.py
```

The session 3e reference `assets/entry.png` was displayed before editing the
existing `blender_scene5.py`. Only register metadata alignment changes in this
session. Each complete metadata string is retained byte for byte; dates and
times keep their existing UTC conventions. `flatness3c.json` still supplies
the same map-label coordinates.

All thirteen `assets/session3/*.png` files, both `assets/session3c/map_*.png`
files and the flag atlas remain byte-identical to base commit `1378b5d`.
The twelve selected cards and both maps reuse these images; they are never
rendered again. Flags reuse the original drawn atlas, except the atlas's empty
Indonesia and Madagascar tiles are repaired with flat rectangles on the page.
Only the retained card/map image pixels contain 3D shading.

The verifier compares all 325 text objects against the committed 3e audit,
allowing only the 37 metadata origins and their alignment to change. In each
column, all date/status/source lines share the title start at x=337 or x=696;
all 37 titles and metadata lines use LEFT alignment. It also checks PNG
signature, every CRC, decoded raster length, dimensions, RGB, size limit, two
identical exports from different working directories, all 40 story records,
all 40 map labels, all 12 selected cards, font sizes, fit and preserved files.
The scene's audit checks actual text geometry, panel geometry, emission-only
materials, shadow visibility, zero lights and the orthographic camera.

Blender completes synchronous writes and prints the full session 3f marker
before exiting. The host Xvfb wrapper can return 1 after a successful Blender
exit; `main.py` accepts that code only with the exact anchor/round marker.

## Provenance

- Anchor: `e53d71ffd3837137f45a69ebcc24ee4bb3e11b94`.
- Existing drand quicknet round: **34587303**. Initialization was not rerun.
- Base: `609019c`, the committed session 3e edition.
- Sol worked alone, without delegation, subagents, web access or news verification.
- `SOURCES.md`, `news3_data.py`, prior 3c/3d audits and reused images are unchanged.
- Commit status and final export hash are recorded in `SESSION3.md`.
- No push is performed; Muse handles Git operations outside the sandbox if needed.
