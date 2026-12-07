"""Session 3c: exact content/style preservation, flatness, two-cwd PNG export.

Standard library only. Reads historical page parameters after the new scene was
authored; never executes the old renderer or regenerates any card illustration.
"""

import ast
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace

from news3_data import ANCHOR, CARDS, DRAND_ROUND, STORIES, TICKER
from verify3 import png_info

ROOT = Path(__file__).resolve().parent
BASE_COMMIT = "40ac05d3763571b6d0fcbff9f289918707648782"


def historical_bytes(relative):
    return subprocess.run(["git", "show", f"{BASE_COMMIT}:{relative}"],
                          cwd=ROOT, capture_output=True, check=True).stdout


def reference_page_text():
    """Capture the original layout calls with inert stubs; no Blender/render."""
    tree = ast.parse((ROOT / "blender_scene3.py").read_text())
    compose = next(node for node in tree.body
                   if isinstance(node, ast.FunctionDef) and node.name == "compose")
    captured = []

    def record(body, x, y, size=10, color="ink", font="regular", width=None, z=.7):
        captured.append({"body": body, "x": x, "top": y, "pixel_size": size,
                         "font": "NotoSansDisplay-Condensed"
                         + {"regular": "", "bold": "Bold", "black": "Black"}[font] + ".ttf"})

    def inert(*args, **kwargs):
        return None

    scene = SimpleNamespace(cycles=SimpleNamespace(filter_width=0), view_settings=SimpleNamespace())
    fake_bpy = SimpleNamespace(
        context=SimpleNamespace(scene=scene, object=SimpleNamespace(data=SimpleNamespace())),
        ops=SimpleNamespace(object=SimpleNamespace(light_add=inert)))
    environment = {"bpy": fake_bpy, "CARDS": CARDS, "STORIES": STORIES,
                   "TICKER": TICKER, "ROOT": ROOT, "OUT": ROOT / "assets/session3",
                   "text": record, "box": inert, "image_panel": inert,
                   "flag": inert, "world_map": inert, "camera": inert,
                   "render": inert, "reset": inert}
    exec(compile(ast.Module(body=[compose], type_ignores=[]), "reference_page_parameters", "exec"), environment)
    environment["compose"]()
    return captured


def main():
    unchanged = {}
    paths = ["SOURCES.md", "news3_data.py", "blender_scene3.py"]
    paths += [str(p.relative_to(ROOT)) for p in sorted((ROOT / "assets/session3").glob("*.png"))]
    assert len(paths) == 16
    for relative in paths:
        actual = (ROOT / relative).read_bytes()
        assert actual == historical_bytes(relative), f"Changed locked input: {relative}"
        unchanged[relative] = hashlib.sha256(actual).hexdigest()

    imports = ast.parse((ROOT / "main.py").read_text())
    for node in ast.walk(imports):
        modules = ([alias.name for alias in node.names] if isinstance(node, ast.Import)
                   else [node.module] if isinstance(node, ast.ImportFrom) else [])
        assert all(module.split(".")[0] in sys.stdlib_module_names for module in modules)

    audit = json.loads((ROOT / "flatness3c.json").read_text())
    assert audit["all_text_extrude"] == audit["all_text_bevel_depth"] == audit["all_text_offset"] == 0
    assert audit["all_panel_vertex_local_z"] == audit["text_panel_modifiers"] == audit["lights"] == 0
    assert audit["text_panel_cast_shadow"] is False and audit["camera"] == "ORTHO"
    expected = reference_page_text()
    actual = [row for row in audit["text_objects"] if row["map_story_number"] is None]
    assert len(expected) == len(actual) == 240
    for index, (before, after) in enumerate(zip(expected, actual)):
        for field in ("body", "font"):
            assert before[field] == after[field], (index, field, before[field], after[field])
        for field in ("x", "top", "pixel_size"):
            assert abs(before[field] - after[field]) < .0001, (index, field, before[field], after[field])
        assert abs(after["size"] - before["pixel_size"] * 1.465) < .0001
    pins = [row for row in audit["text_objects"] if row["map_story_number"] is not None]
    assert sorted(row["map_story_number"] for row in pins) == list(range(1, 41))
    assert audit["flat_map_number_count"] == 40
    assert all(row["extrude"] == row["bevel_depth"] == row["offset"] == 0
               and row["visible_shadow"] is False for row in audit["text_objects"])

    entry = png_info(ROOT / "assets/entry.png")
    assert entry["sha256"] == audit["entry_sha256"]
    assert (entry["width"], entry["height"]) == (1024, 1024)
    assert entry["bytes"] <= 1024 * 1024
    assert len(STORIES) == 40 and len(CARDS) == 12
    source_rows = [line for line in (ROOT / "SOURCES.md").read_text().splitlines()
                   if line.startswith("| ") and line[2:4].isdigit()]
    assert len(source_rows) == 40
    runs = []
    with tempfile.TemporaryDirectory(prefix="news-image-3c-check-", dir="/tmp") as temporary:
        for index, cwd in enumerate((ROOT, Path("/tmp")), 1):
            target = Path(temporary) / f"run-{index}.png"
            run = subprocess.run([sys.executable, str(ROOT / "main.py"), "--output", str(target)],
                                 cwd=cwd, capture_output=True, text=True, check=True)
            info = png_info(target)
            assert info == entry
            assert target.read_bytes() == (ROOT / "assets/entry.png").read_bytes()
            runs.append({"run": index, "cwd": str(cwd), "exit_code": run.returncode, **info})
    report = {"session": "3c", "anchor": ANCHOR, "drand_round": DRAND_ROUND,
              "base_commit": BASE_COMMIT, "entry": entry, "runs": runs,
              "identical": True, "stdlib_only_main": True, "network_used": False,
              "source_rows": len(source_rows), "story_count": 40, "card_count": 12,
              "unchanged_card_png_count": 13, "unchanged_inputs": unchanged,
              "page_text_content_font_size_position_matches_3b": len(expected),
              "flat_map_numbers": len(pins), "flat_text_total": audit["text_count"],
              "flat_panel_count": audit["panel_count"], "flatness_audit": "flatness3c.json"}
    (ROOT / "verification3c.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
