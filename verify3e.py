"""Verify the two requested edits against 3d, preserved assets and two exports.

Standard library only; existing PNG/crop helpers are also standard library.
No network or card/map rendering.
"""

import ast
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile

from news3_data import ANCHOR, CARDS, DRAND_ROUND, STORIES
from verify3d import crop, font_has_glyph, read_png


ROOT = Path(__file__).resolve().parent
BASE = "1378b5d"


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def close(actual, expected):
    assert math.isclose(actual, expected, abs_tol=.002), (actual, expected)


def expected_body(old):
    body, zone = old["body"], old["zone"]
    if zone in ("card numbers", "register numbers", "map numbers"):
        return str(int(body))
    if zone == "header leads":
        return body.replace("01 GAZA", "1 GAZA").replace("02 GAMBIA", "2 GAMBIA").replace("03 RIYADH", "3 RIYADH")
    if zone == "register heading":
        return body.replace("04–40", "4–40")
    if zone == "date check":
        return body.replace("Stories 04–06", "Stories 4–6")
    return body


def main():
    audit = json.loads((ROOT/"typography3e.json").read_text())
    baseline = json.loads(subprocess.check_output(["git", "show", BASE+":typography3d.json"], cwd=ROOT))
    assert audit["session"] == "3e"
    assert audit["anchor"] == ANCHOR and audit["drand_round"] == DRAND_ROUND
    assert audit["blender_version"] == "5.3.0"
    for field in ("all_text_flat", "all_panels_flat", "all_materials_unlit"):
        assert audit[field], field
    assert audit["lights"] == 0 and audit["camera"] == "ORTHO"
    assert not audit["fit_errors"], audit["fit_errors"]
    for field in ("story_manifest", "card_numbers", "map_labels", "date_check_top", "fonts", "text_count",
                  "render_samples", "adaptive_sampling", "pixel_filter", "preserved_sha256"):
        assert audit[field] == baseline[field], field
    assert audit["card_numbers"] == [c[0] for c in CARDS]
    assert sorted(t["number"] for t in audit["map_labels"]) == list(range(1, 41))
    assert audit["story_manifest"] == [
        {"number":s[0], "headline":s[1], "time":s[2], "status":s[3], "sources":s[4], "flag":s[6]}
        for s in STORIES
    ]

    objects, old_objects = audit["text_objects"], baseline["text_objects"]
    assert len(objects) == len(old_objects) == 325
    changed_text = []
    for new, old in zip(objects, old_objects):
        assert new["zone"] == old["zone"]
        assert new["body"] == expected_body(old), (new, old)
        assert new["cap_height_px"] >= 8.6
        for field in ("font", "cap_height_px", "em_px", "top", "max_width"):
            assert new[field] == old[field], (field, new, old)
        if new["zone"] != "register metadata":
            close(new["x"], old["x"])
        if new["body"] == old["body"]:
            close(new["width"], old["width"])
            close(new["height"], old["height"])
        else:
            changed_text.append({"zone":new["zone"], "before":old["body"], "after":new["body"]})

    centered = []
    metadata = [t for t in objects if t["zone"] == "register metadata"]
    assert len(metadata) == len(audit["register_rows"]) == 37
    for row, old, text in zip(audit["register_rows"], baseline["register_rows"], metadata):
        for field in old:
            close(row[field], old[field])
        assert row["metadata_align"] == text["align"] == "CENTER"
        assert row["title_align"] == "LEFT"
        center = 475 if row["number"] <= 22 else 834
        close(row["entry_center_x"], center)
        close(row["metadata_ink_center_x"], center)
        close(text["x"]+text["width"]/2, center)
        centered.append({"number":row["number"], "center_x":center,
                         "ink_center_x":row["metadata_ink_center_x"], "body":text["body"]})

    number_evidence = {}
    for zone, expected in (("card numbers", [c[0] for c in CARDS]),
                           ("register numbers", list(range(4, 41))),
                           ("map numbers", [t["number"] for t in audit["map_labels"]])):
        bodies = [t["body"] for t in objects if t["zone"] == zone]
        assert bodies == list(map(str, expected)), (zone, bodies)
        assert all(not body.startswith("0") for body in bodies)
        number_evidence[zone] = bodies

    glyph_checks = {}
    for name in {t["font"] for t in objects}:
        path = next(Path(p) for p in audit["fonts"].values() if Path(p).name == name)
        chars = set("".join(t["body"] for t in objects if t["font"] == name))
        missing = [c for c in sorted(chars) if not c.isspace() and not font_has_glyph(path, ord(c))]
        assert not missing, (name, missing)
        glyph_checks[name] = len(chars)

    preservation = {}
    for name, saved in audit["preserved_sha256"].items():
        current = sha256(ROOT/name)
        historical = hashlib.sha256(subprocess.check_output(["git", "show", BASE+":"+name], cwd=ROOT)).hexdigest()
        assert current == saved == historical, name
        preservation[name] = current
    imports = []
    for node in ast.walk(ast.parse((ROOT/"main.py").read_text())):
        if isinstance(node, ast.Import):
            imports.extend(item.name.split(".")[0] for item in node.names)
        elif isinstance(node, ast.ImportFrom):
            imports.append(node.module.split(".")[0])
    assert all(name in sys.stdlib_module_names for name in imports), imports

    entry = ROOT/"assets/entry.png"
    w, h, channels, _, chunks = read_png(entry)
    assert (w, h, channels) == (1024, 1024, 3)
    assert entry.stat().st_size <= 1024*1024
    digest = sha256(entry)
    assert digest == audit["entry_sha256"]
    runs = []
    with tempfile.TemporaryDirectory(prefix="news-image-3e-") as temporary:
        for index, cwd in enumerate((ROOT, Path("/tmp")), 1):
            target = Path(temporary)/("export-%d.png" % index)
            result = subprocess.run([sys.executable, str(ROOT/"main.py"), "--output", str(target)],
                                    cwd=cwd, capture_output=True, text=True)
            assert result.returncode == 0, result.stderr
            exported = sha256(target)
            assert exported == digest
            runs.append({"cwd":str(cwd), "exit":result.returncode, "sha256":exported})

    date_top = math.floor(audit["date_check_top"])
    zones = {"header":(0,0,1024,144), "card":(10,144,245,106), "register":(297,469,727,date_top-469),
             "date_check":(10,date_top,1004,958-date_top), "footer":(0,958,1024,66), "map":(0,469,296,date_top-469)}
    out = ROOT/"assets/session3e"
    out.mkdir(exist_ok=True)
    for name, box in zones.items():
        crop(entry, box, out/("crop_"+name+".png"))

    report = {"session":"3e", "base_commit":BASE, "anchor":ANCHOR, "drand_round":DRAND_ROUND,
              "width":w, "height":h, "channels":channels, "bytes":entry.stat().st_size,
              "png_chunks":chunks, "sha256":digest, "runs":runs,
              "text_objects":len(objects), "only_requested_text_and_position_changes":True,
              "changed_text":changed_text, "number_evidence":number_evidence,
              "register_centered_count":len(centered), "register_center_evidence":centered,
              "preserved_sha256":preservation, "main_stdlib_imports":imports,
              "font_glyph_checks":glyph_checks,
              "crops":{k:str((out/("crop_"+k+".png")).relative_to(ROOT)) for k in zones}}
    (ROOT/"verification3e.json").write_text(json.dumps(report, indent=2, ensure_ascii=False)+"\n")
    print(json.dumps({k:report[k] for k in ("session", "width", "height", "bytes", "sha256", "runs",
                                          "only_requested_text_and_position_changes", "register_centered_count")}, indent=2))


if __name__ == "__main__":
    main()
