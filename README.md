# Sunday 6 December 2026 — 40 dated stories

Session 3b rebuild from the user's locked forty-story table. Lead order:
**01 Gaza, 02 Gambia, 03 Riyadh**. Eisenkot is **40**, deadline 22:00 UTC.
The final square combines twelve newly rendered Blender dioramas, a raised
geographic locator and Middle East inset, flat typography and panels, six large
number boxes, the UTC strip, the complete 04–40 register, date exclusions,
status definitions and Friday **4 December** market close.

The agent worked alone, with no subagents, web access, external map data or
downloaded images. No initialization was rerun. All scene geometry, flag shapes,
page code and new prose were authored in this session. The prior
`blender_scene.py` was neither read nor changed.

## Deliverable

- Final: [`assets/entry.png`](assets/entry.png), 1024 × 1024 RGB PNG, ≤1 MiB.
- Twelve new illustrations: [`assets/session3/`](assets/session3/), each 720 × 300.
- Extra reconstructed NSW shark/surfer/waves asset: `assets/session3/card_05.png`.
  Number 05 remains in the register; the requested twelve-card selection is intact.
- Locked source table and all required particulars: [`SOURCES.md`](SOURCES.md).
- Standard-library integrity and two-directory export proof: [`verification3.json`](verification3.json).
- Completion record and sandbox commit result: [`SESSION3.md`](SESSION3.md).

```sh
python3 main.py --output /tmp/news-image-export/entry.png
```

Default output is `/output/entry.png`. `main.py` resolves its asset beside the
script, independently of the current working directory. Export uses only Python
standard-library modules and the fixed final PNG; Blender and fonts are not
needed at runtime. The default export does not render, use a network, install
packages or consult the current clock. It copies the image bytes unchanged.

## Rebuild the artwork

Art environment: Blender **5.3.0**, CPU Cycles, eight threads, Xvfb. System
Noto Sans Display Condensed fonts are used but are not bundled. The new scene
does not import the previous scene or load previous card illustrations.

```sh
python3 main.py --rebuild --output /tmp/news-image-export/entry.png
```

Direct art build:

```sh
xvfb-run -a ~/workspace/tools/blender/current/blender -b -noaudio -t 8 --python blender_scene3.py
```

Compose the page with the twelve existing session 3b renders:

```sh
xvfb-run -a ~/workspace/tools/blender/current/blender -b -noaudio -t 8 --python blender_scene3.py -- --compose-only
```

Render selected cards, optionally including supplementary 05:

```sh
xvfb-run -a ~/workspace/tools/blender/current/blender -b -noaudio -t 8 --python blender_scene3.py -- --cards 5 --cards-only
```

The synchronous render writes complete before the scene exits directly to avoid
this host's PulseAudio shutdown stall. Blender/hardware changes may change a
re-render; deterministic entry export is guaranteed by the fixed baked PNG.
This sandbox's Xvfb wrapper returns 1 even for a Blender process that explicitly
exits 0. The rebuild command accepts that specific wrapper status only when the
scene prints its full anchor-and-round completion marker after all PNG writes.

## Verification

```sh
python3 verify3.py
```

The check verifies sequential story numbers 01–40, the exact twelve-card set,
forty source-table rows, all twelve card PNGs, PNG chunk CRCs and decoded RGB
raster length, final resolution and byte limit. It invokes `main.py` once from
the repository and once from `/tmp`, then compares both hashes and full bytes
against the final asset. The result is written to `verification3.json`.

## Provenance

- Anchor: `e53d71ffd3837137f45a69ebcc24ee4bb3e11b94`.
- Existing drand quicknet round: **34587303**.
- Existing `.makefun/freshness.json` and LICENSE remain unchanged.
- Starting commit: `61e0fb8af7b6cd38794f7142299bc8b6fc556f1c`.
- Author: Sol, one session, no delegation.
- Main scene: `blender_scene3.py`; locked content: `news3_data.py`.
- Earlier scene and unused old card files remain historical assets and are not
  used by the session 3b output. Earlier `TRANSCRIPT.md` describes that old work.
- No GitHub push is performed. Git metadata is mounted read-only in this sandbox;
  the local commit result is recorded in the session completion response.

The 51-component world coastline mesh is authored from geographic knowledge,
with equal X/Y degree scale and latitude limits −58 to 82. Nine Middle East
locations are numbered in the enlarged inset, leaving 31 in the world view;
the combined locator contains forty story pins. Labels use leaders to their
actual coordinates. The mesh is a generalized locator rather than a survey
dataset. Card scenes are explanatory reconstructions, not press photographs.

Gambia has no asserted IEC declaration; Northern Cyprus and Chess Game 10 have
no invented result. Approximate and missing times remain approximate or missing.
The supplied status labels are retained exactly. The full externally verified
table in the user message was used; `briefs/verifikasi-40-final.md` is absent
from this clone. Review of facts on the web was explicitly outside this session.
