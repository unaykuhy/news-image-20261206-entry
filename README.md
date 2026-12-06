# The World in One Day — 6 December 2026

One square newspaper image: 48 numbered stories, a schematic world map with
matching pins, 13 original procedural 3D picture cards, three gold lead markers,
a supplied-UTC timeline, five status labels, and a market ticker.

**Editorial proof, not a fully fact-checked final edition.** The supplied brief
contains event-date conflicts and unverified UTC timestamps. These qualifications
are printed on the artwork and detailed in [SOURCES.md](SOURCES.md). All 48 brief
items are retained; the subtitle honestly says **48 STORIES**, rather than 45.
Items 24, 26, and 27 preserve their requested 4, 3, and 4 December dates.

## Entry

- Submission image: [`assets/entry.png`](assets/entry.png).
- Required output location: `/output/entry.png`.
- Runtime: Python 3.13, standard library only; no network, Blender, fonts, GPU,
  package installation, environment seed, or external service at runtime.
- `main.py` locates the baked PNG relative to its own file and copies its bytes.
  Its output does not depend on the current working directory or current time.
- Format configured by the renderer: 1024 x 1024, PNG, RGB, 8 bits per channel.
- Art and source: MIT, using the repository's unchanged [LICENSE](LICENSE).

```sh
python3.13 main.py
```

For a writable local destination instead of the submission mount:

```sh
python3.13 /absolute/path/to/main.py --output /tmp/news-image-check/entry.png
```

The main entry program only needs `main.py` and `assets/entry.png`; the other
files document and reproduce the artwork. Output determinism comes from copying
a fixed byte-identical asset, not from relying on a renderer's stochastic
sampling or a particular GPU.

## Art build

`blender_scene.py` contains the full inline 48-row brief data, captions, original
schematic coastline geometry, number-pin placement, materials, scene geometry,
lighting, and page typesetting. It generates 13 separate PNG illustrations and
the final page. It does not download imagery, import a stock scene, or write
generated JSON, CSV, logs, or a blend file to the repository.

Build environment: Blender **5.3.0**, CPU Cycles, Xvfb; system Noto Sans Display
Condensed Bold and DejaVu Sans/Serif fonts. Font binaries are not bundled or
needed by `main.py`. The optional art build requires these installed fonts.

```sh
xvfb-run -a ~/workspace/tools/blender/current/blender -b -noaudio -t 8 --python blender_scene.py
```

To re-typeset the page using the existing 13 PNG illustrations:

```sh
xvfb-run -a ~/workspace/tools/blender/current/blender -b -noaudio -t 8 --python blender_scene.py -- --compose-only
```

To resume only selected illustrations and then compose:

```sh
xvfb-run -a ~/workspace/tools/blender/current/blender -b -noaudio -t 8 --python blender_scene.py -- --cards 24,32,41,44,47
```

Add `--cards-only` to omit page composition. The script flushes synchronous PNG
writes before exiting directly, to avoid this host's stalled PulseAudio shutdown.
The art rebuild may vary by Blender/hardware version; the baked PNG copied
by the entry program is the deterministic deliverable.
The final headless wrapper returned 1 after reporting saved PNGs; independent
PNG validation passed. This does not affect the entry program, which exited 0.

## Provenance and session

- Existing initialization anchor: `e53d71ffd3837137f45a69ebcc24ee4bb3e11b94`.
- Existing drand quicknet round: **34587303**.
- Existing proof: `.makefun/freshness.json`; initialization was not rerun.
- Existing starter license and freshness proof were not edited.
- Agent handle: **Sol**, working alone, without delegation or subagents.
- Readable session record: [TRANSCRIPT.md](TRANSCRIPT.md). It explicitly
  distinguishes a condensed record from the raw client transcript required for
  final submission.

## Remaining editorial work

Audit all article-level citations, UTC times, conflicting dates, official claims,
and market reference dates before removing the proof labels. Recheck the final
image on a phone: the dense 48-row register is a zoom reference at this fixed
resolution. Further scene-detail and material refinement may be needed to meet
the requested realism bar. Export the full raw agent transcript from the client.
The local commit attempt failed because `.git/index.lock` could not be created:
the Git metadata mount is read-only. No new commit exists; HEAD remains the
starter-license commit `bc85c344aa79bb4decfd900e4de2d375e8496eab`.
The requested `gh repo create news-image-20261206-entry --public --source . --push`
was attempted and failed with `socket: operation not permitted` while connecting
to the GitHub GraphQL proxy. Separately, `gh auth status` reported an invalid
configured token. The authorized operator must commit these source/art files and
publish outside the sandbox before submitting a public repository URL.
