"""Verify session 3f alignment, preserved content and deterministic exports."""

import ast
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile

from verify3d import crop, read_png


ROOT = Path(__file__).resolve().parent
BASE = "609019c"


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def close(actual, expected):
    assert math.isclose(actual, expected, abs_tol=.002), (actual, expected)


def main():
    audit = json.loads((ROOT/"typography3f.json").read_text())
    baseline = json.loads(subprocess.check_output(["git", "show", BASE+":typography3e.json"], cwd=ROOT))
    assert audit["session"] == "3f"
    assert audit["anchor"] == "e53d71ffd3837137f45a69ebcc24ee4bb3e11b94"
    assert audit["drand_round"] == 34587303
    assert audit["base_commit"] == BASE
    assert audit["blender_version"] == "5.3.0"
    for field in ("story_manifest", "card_numbers", "map_labels", "date_check_top", "fonts", "text_count",
                  "render_samples", "adaptive_sampling", "pixel_filter", "preserved_sha256"):
        assert audit[field] == baseline[field], field
    for field in ("all_text_flat", "all_panels_flat", "all_materials_unlit"):
        assert audit[field], field
    assert audit["lights"] == 0 and audit["camera"] == "ORTHO"
    assert not audit["fit_errors"], audit["fit_errors"]

    old_text, new_text = baseline["text_objects"], audit["text_objects"]
    assert len(old_text) == len(new_text) == 325
    for new, old in zip(new_text, old_text):
        assert new["zone"] == old["zone"] and new["body"] == old["body"]
        for field in ("font", "cap_height_px", "em_px", "top"):
            assert new[field] == old[field], (field, new, old)
        close(new["width"], old["width"])
        close(new["height"], old["height"])
        if new["zone"] != "register metadata":
            close(new["x"], old["x"])

    titles = [item for item in new_text if item["zone"] == "register headlines"]
    metadata = [item for item in new_text if item["zone"] == "register metadata"]
    rows, old_rows = audit["register_rows"], baseline["register_rows"]
    assert len(titles) == len(metadata) == len(rows) == len(old_rows) == 37
    evidence = []
    for row, old, title, meta in zip(rows, old_rows, titles, metadata):
        for field in ("number", "top", "height", "title_height", "metadata_height"):
            close(row[field], old[field])
        expected_x = 337 if row["number"] <= 22 else 696
        close(row["entry_left_x"], expected_x)
        close(title["x"], expected_x)
        close(meta["x"], expected_x)
        assert row["metadata_align"] == row["title_align"] == "LEFT"
        assert meta["max_width"] == 316
        assert meta["width"] <= 316 + .25
        if row["number"] in (4, 23, 40):
            evidence.append({"number":row["number"], "column_x":expected_x,
                            "title_origin_x":title["x"], "date_origin_x":meta["x"],
                            "date_line":meta["body"]})

    for name, saved in audit["preserved_sha256"].items():
        assert sha256(ROOT/name) == saved, name
        historical = hashlib.sha256(subprocess.check_output(["git", "show", BASE+":"+name], cwd=ROOT)).hexdigest()
        assert saved == historical, name

    imports = []
    for node in ast.walk(ast.parse((ROOT/"main.py").read_text())):
        if isinstance(node, ast.Import):
            imports.extend(item.name.split(".")[0] for item in node.names)
        elif isinstance(node, ast.ImportFrom):
            imports.append(node.module.split(".")[0])
    assert all(name in sys.stdlib_module_names for name in imports), imports

    entry = ROOT/"assets/entry.png"
    width, height, channels, _, chunks = read_png(entry)
    assert (width, height, channels) == (1024, 1024, 3)
    assert entry.stat().st_size <= 1024*1024
    digest = sha256(entry)
    assert digest == audit["entry_sha256"]

    runs = []
    with tempfile.TemporaryDirectory(prefix="news-image-3f-") as temporary:
        for cwd in (ROOT, Path("/tmp")):
            target = Path(temporary)/("export-%d.png" % (len(runs)+1))
            result = subprocess.run([sys.executable, str(ROOT/"main.py"), "--output", str(target)],
                                    cwd=cwd, capture_output=True, text=True)
            assert result.returncode == 0, result.stderr
            exported_hash = sha256(target)
            assert exported_hash == digest
            runs.append({"cwd":str(cwd), "exit":result.returncode, "sha256":exported_hash})
    assert runs[0]["sha256"] == runs[1]["sha256"]

    date_top = math.floor(audit["date_check_top"])
    register_crop = ROOT/"assets/session3f/crop_register.png"
    crop(entry, (297, 469, 727, date_top-469), register_crop)
    report = {"session":"3f", "base_commit":BASE, "anchor":audit["anchor"], "drand_round":audit["drand_round"],
              "width":width, "height":height, "channels":channels, "bytes":entry.stat().st_size,
              "png_chunks":chunks, "sha256":digest, "runs":runs,
              "text_objects":len(new_text), "story_content_unchanged":True,
              "register_left_aligned_count":len(metadata), "register_alignment_evidence":evidence,
              "preserved_sha256":audit["preserved_sha256"], "main_stdlib_imports":imports,
              "register_crop":str(register_crop.relative_to(ROOT))}
    (ROOT/"verification3f.json").write_text(json.dumps(report, indent=2, ensure_ascii=False)+"\n")
    print(json.dumps({key:report[key] for key in ("session", "width", "height", "bytes", "sha256", "runs",
                                                   "story_content_unchanged", "register_left_aligned_count",
                                                   "register_alignment_evidence")}, indent=2))


if __name__ == "__main__":
    main()
