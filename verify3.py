"""Required two-working-directory export and PNG integrity check, stdlib only."""

import binascii
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import zlib

from news3_data import CARDS, STORIES

ROOT = Path(__file__).resolve().parent


def png_info(path):
    data = path.read_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "PNG signature"
    pos = 8
    chunks = []
    packed = bytearray()
    dimensions = None
    while pos < len(data):
        length = struct.unpack_from(">I", data, pos)[0]
        kind = data[pos + 4:pos + 8]
        payload = data[pos + 8:pos + 8 + length]
        crc = struct.unpack_from(">I", data, pos + 8 + length)[0]
        assert (binascii.crc32(kind + payload) & 0xffffffff) == crc, kind
        if kind == b"IHDR":
            dimensions = struct.unpack(">IIBBBBB", payload)
        if kind == b"IDAT":
            packed.extend(payload)
        chunks.append(kind.decode("ascii"))
        pos += length + 12
        if kind == b"IEND":
            break
    assert pos == len(data), "Trailing or truncated PNG data"
    assert dimensions is not None
    width, height, depth, color_type, compression, filtering, interlace = dimensions
    assert depth == 8 and color_type == 2 and interlace == 0, dimensions
    raw = zlib.decompress(packed)
    assert len(raw) == height * (width * 3 + 1), "Decoded RGB raster length"
    return {"width": width, "height": height, "bit_depth": depth,
            "color_type": "RGB", "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest(), "crc_valid": True}


def main():
    assert [s[0] for s in STORIES] == list(range(1, 41))
    assert len(CARDS) == 12 and len({s[0] for s in CARDS}) == 12
    source_rows = [line for line in (ROOT / "SOURCES.md").read_text().splitlines()
                   if line.startswith("| ") and line[2:4].isdigit()]
    assert len(source_rows) == 40
    cards = []
    for item in CARDS:
        path = ROOT / "assets" / "session3" / f"card_{item[0]:02}.png"
        card = png_info(path)
        assert (card["width"], card["height"]) == (720, 300)
        cards.append({"number": item[0], **card})
    entry = png_info(ROOT / "assets" / "entry.png")
    extra_card = png_info(ROOT / "assets" / "session3" / "card_05.png")
    assert (extra_card["width"], extra_card["height"]) == (720, 300)
    assert (entry["width"], entry["height"]) == (1024, 1024)
    assert entry["bytes"] <= 1024 * 1024
    with tempfile.TemporaryDirectory(prefix="news-image-3b-check-", dir="/tmp") as tmp:
        first = Path(tmp) / "cwd-root.png"
        second = Path(tmp) / "cwd-tmp.png"
        results = []
        for cwd, target in [(ROOT, first), (Path("/tmp"), second)]:
            run = subprocess.run([sys.executable, str(ROOT / "main.py"),
                                  "--output", str(target)], cwd=cwd,
                                 capture_output=True, text=True, check=True)
            info = png_info(target)
            assert info == entry
            results.append({"cwd": str(cwd), "exit_code": run.returncode, **info})
        assert first.read_bytes() == second.read_bytes()
    report = {"anchor": "e53d71ffd3837137f45a69ebcc24ee4bb3e11b94",
              "drand_round": 34587303, "story_count": len(STORIES),
              "card_count": len(CARDS), "source_rows": len(source_rows),
              "entry": entry, "runs": results, "cards": cards,
              "extra_card": {"number": 5, **extra_card},
              "identical": True, "network_used": False,
              "runtime": sys.version.split()[0]}
    report_path = ROOT / "verification3.json"
    report_path.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
