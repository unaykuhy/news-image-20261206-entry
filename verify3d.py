"""Standard-library PNG, preservation, typography and two-cwd export checks."""

import hashlib
import json
import math
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import zlib

from news3_data import STORIES, TICKER

ROOT = Path(__file__).resolve().parent


def font_has_glyph(path, codepoint):
    """Read the TrueType cmap directly, catching tofu such as U+2212."""
    data = path.read_bytes()
    table_count = struct.unpack_from(">H", data, 4)[0]
    cmap = None
    for index in range(table_count):
        tag, checksum, offset, length = struct.unpack_from(">4sIII", data, 12+index*16)
        if tag == b"cmap":
            cmap = offset
            break
    assert cmap is not None
    count = struct.unpack_from(">H", data, cmap+2)[0]
    for index in range(count):
        platform, encoding, relative = struct.unpack_from(">HHI", data, cmap+4+index*8)
        if platform not in (0, 3):
            continue
        offset = cmap+relative
        fmt = struct.unpack_from(">H", data, offset)[0]
        if fmt == 12:
            groups = struct.unpack_from(">I", data, offset+12)[0]
            for group in range(groups):
                start, end, glyph = struct.unpack_from(">III", data, offset+16+group*12)
                if start <= codepoint <= end and glyph+codepoint-start:
                    return True
        if fmt == 4 and codepoint <= 0xffff:
            segments = struct.unpack_from(">H", data, offset+6)[0]//2
            end_base = offset+14
            start_base = end_base+2*segments+2
            delta_base = start_base+2*segments
            range_base = delta_base+2*segments
            for segment in range(segments):
                end = struct.unpack_from(">H", data, end_base+2*segment)[0]
                start = struct.unpack_from(">H", data, start_base+2*segment)[0]
                if start <= codepoint <= end:
                    delta = struct.unpack_from(">h", data, delta_base+2*segment)[0]
                    distance = struct.unpack_from(">H", data, range_base+2*segment)[0]
                    if distance == 0:
                        glyph = (codepoint+delta) & 0xffff
                    else:
                        location = range_base+2*segment+distance+2*(codepoint-start)
                        glyph = struct.unpack_from(">H", data, location)[0]
                        if glyph:
                            glyph = (glyph+delta) & 0xffff
                    if glyph:
                        return True
    return False


def read_png(path):
    raw = path.read_bytes()
    assert raw[:8] == b"\x89PNG\r\n\x1a\n"
    pos, compressed, chunks = 8, bytearray(), []
    while pos < len(raw):
        length = struct.unpack_from(">I", raw, pos)[0]
        tag = raw[pos+4:pos+8]
        body = raw[pos+8:pos+8+length]
        crc = struct.unpack_from(">I", raw, pos+8+length)[0]
        assert zlib.crc32(tag+body) & 0xffffffff == crc
        if tag == b"IHDR":
            width, height, depth, color, comp, filt, interlace = struct.unpack(">IIBBBBB", body)
            assert depth == 8 and color in (2, 6) and interlace == 0
        if tag == b"IDAT":
            compressed.extend(body)
        chunks.append(tag.decode("ascii"))
        pos += 12+length
    bpp = 3 if color == 2 else 4
    stride = width*bpp
    decoded = zlib.decompress(compressed)
    assert len(decoded) == height*(stride+1)
    raster, previous = bytearray(), bytearray(stride)
    for y in range(height):
        kind = decoded[y*(stride+1)]
        row = bytearray(decoded[y*(stride+1)+1:(y+1)*(stride+1)])
        assert kind in range(5)
        for x in range(stride):
            a = row[x-bpp] if x >= bpp else 0
            b = previous[x]
            c = previous[x-bpp] if x >= bpp else 0
            if kind == 1:
                add = a
            elif kind == 2:
                add = b
            elif kind == 3:
                add = (a+b)//2
            elif kind == 4:
                p = a+b-c
                pa, pb, pc = abs(p-a), abs(p-b), abs(p-c)
                add = a if pa <= pb and pa <= pc else b if pb <= pc else c
            else:
                add = 0
            row[x] = (row[x]+add) & 255
        raster.extend(row)
        previous = row
    return width, height, bpp, raster, chunks


def png(path, width, height, pixels, channels=3, optimize=False):
    def chunk(tag, body):
        return struct.pack(">I", len(body))+tag+body+struct.pack(">I", zlib.crc32(tag+body) & 0xffffffff)
    scan = b"".join(b"\0"+pixels[y*width*channels:(y+1)*width*channels] for y in range(height))
    compressed = zlib.compress(scan, 9)
    if optimize:
        stride = width*channels
        sub_scan, up_scan, average_scan, paeth_scan, adaptive_scan, row_compressed_scan = (bytearray() for _ in range(6))
        previous = bytes(stride)
        for y in range(height):
            row = pixels[y*stride:(y+1)*stride]
            sub = row[:channels]+bytes((row[i]-row[i-channels]) & 255 for i in range(channels,stride))
            up = bytes((a-b) & 255 for a,b in zip(row,previous))
            average, paeth = bytearray(), bytearray()
            for i, value in enumerate(row):
                a = row[i-channels] if i >= channels else 0
                b = previous[i]
                c = previous[i-channels] if i >= channels else 0
                average.append((value-(a+b)//2) & 255)
                p = a+b-c
                pa, pb, pc = abs(p-a), abs(p-b), abs(p-c)
                predictor = a if pa <= pb and pa <= pc else b if pb <= pc else c
                paeth.append((value-predictor) & 255)
            sub_scan.extend(b"\1"+sub)
            up_scan.extend(b"\2"+up)
            average_scan.extend(b"\3"+average)
            paeth_scan.extend(b"\4"+paeth)
            candidates = [(0,row),(1,sub),(2,up),(3,average),(4,paeth)]
            kind, best = min(candidates, key=lambda pair:sum(min(v,256-v) for v in pair[1]))
            adaptive_scan.append(kind)
            adaptive_scan.extend(best)
            kind, best = min(candidates, key=lambda pair:len(zlib.compress(pair[1], 1)))
            row_compressed_scan.append(kind)
            row_compressed_scan.extend(best)
            previous = row
        compressed = min([compressed]+[zlib.compress(s,9) for s in (sub_scan,up_scan,average_scan,paeth_scan,adaptive_scan,row_compressed_scan)], key=len)
    path.write_bytes(b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2 if channels == 3 else 6, 0, 0, 0))+
                     chunk(b"IDAT", compressed)+chunk(b"IEND", b""))


def crop(path, box, target, scale=3):
    w, h, bpp, pixels, _ = read_png(path)
    x, y, cw, ch = box
    assert 0 <= x < x+cw <= w and 0 <= y < y+ch <= h
    enlarged = bytearray()
    for iy in range(y, y+ch):
        row = bytearray()
        for ix in range(x, x+cw):
            row.extend(pixels[(iy*w+ix)*bpp:(iy*w+ix+1)*bpp]*scale)
        enlarged.extend(row*scale)
    png(target, cw*scale, ch*scale, enlarged, bpp)


def main():
    root = ROOT
    entry = root/"assets/entry.png"
    w, h, channels, _, chunks = read_png(entry)
    assert (w, h, channels) == (1024, 1024, 3)
    assert entry.stat().st_size <= 1024*1024
    digest = hashlib.sha256(entry.read_bytes()).hexdigest()
    audit = json.loads((root/"typography3d.json").read_text())
    assert audit["all_text_flat"] and audit["all_panels_flat"]
    assert audit["all_materials_unlit"]
    assert audit["lights"] == 0 and audit["camera"] == "ORTHO"
    assert not audit["fit_errors"], audit["fit_errors"]
    assert len(audit["story_manifest"]) == 40
    assert audit["story_manifest"] == [{"number":s[0],"headline":s[1],"time":s[2],"status":s[3],"sources":s[4],"flag":s[6]} for s in STORIES]
    assert sorted(label["number"] for label in audit["map_labels"]) == list(range(1,41))
    assert audit["card_numbers"] == [1,2,3,6,13,17,21,25,29,31,35,40]
    objects = audit["text_objects"]
    assert all(t["cap_height_px"] >= 8.6 for t in objects)
    glyph_checks = {}
    for name in set(t["font"] for t in objects):
        path = next(Path(p) for p in audit["fonts"].values() if Path(p).name == name)
        chars = set("".join(t["body"] for t in objects if t["font"] == name))
        missing = [c for c in sorted(chars) if not c.isspace() and not font_has_glyph(path, ord(c))]
        assert not missing, (name, missing)
        glyph_checks[name] = len(chars)
    headlines = {t["body"] for t in objects if t["zone"] == "register headlines"}
    metadata = [t["body"] for t in objects if t["zone"] == "register metadata"]
    for story in audit["story_manifest"][3:]:
        assert story["headline"].upper() in headlines, story
        needle = story["sources"].replace(" / ", "/").upper()
        assert any(needle in body and story["status"] in body for body in metadata), story
    for story in audit["story_manifest"][:3]:
        x = 10+(story["number"]-1)*253
        title = " ".join(t["body"] for t in objects if t["zone"] == "card headlines" and x+107 <= t["x"] < x+245 and 144 <= t["top"] < 199)
        assert title == story["headline"], (title,story)
        assert any(t["zone"] == "card sources" and t["body"] == story["sources"] for t in objects), story
    ticker = " ".join(t["body"] for t in objects if t["zone"] == "ticker")
    assert all(item.replace("−","-") in ticker for item in TICKER)
    assert max(t["top"]+t["height"] for t in objects if t["zone"] == "date check") < 958
    preservation = {}
    for name, saved in audit["preserved_sha256"].items():
        current = hashlib.sha256((root/name).read_bytes()).hexdigest()
        historical = hashlib.sha256(subprocess.check_output(["git", "show", "b500bfe:"+name], cwd=root)).hexdigest()
        assert current == saved == historical, name
        preservation[name] = current
    source = (root/"SOURCES.md").read_text()
    assert len([line for line in source.splitlines() if line.startswith("| ") and line[2:4].isdigit()]) == 40
    runs = []
    with tempfile.TemporaryDirectory(prefix="news-image-3d-") as temporary:
        for index, cwd in enumerate((root, Path("/tmp")), 1):
            target = Path(temporary)/("export-%d.png" % index)
            result = subprocess.run([sys.executable, str(root/"main.py"), "--output", str(target)], cwd=cwd, capture_output=True, text=True)
            assert result.returncode == 0, result.stderr
            exported = hashlib.sha256(target.read_bytes()).hexdigest()
            assert exported == digest
            runs.append({"cwd": str(cwd), "exit": result.returncode, "sha256": exported})
    date_top = math.floor(audit["date_check_top"])
    zones = {"header":(0,0,1024,144), "card":(10,144,245,106), "register":(297,469,727,date_top-469),
             "date_check":(10,date_top,1004,958-date_top), "footer":(0,958,1024,66), "map":(0,469,296,date_top-469)}
    out = root/"assets/session3d"
    out.mkdir(exist_ok=True)
    for name, box in zones.items():
        crop(entry, box, out/("crop_"+name+".png"))
    sizes = {}
    em_sizes = {}
    for obj in audit["text_objects"]:
        sizes.setdefault(obj["zone"], []).append(obj["cap_height_px"])
        em_sizes.setdefault(obj["zone"], []).append(obj["em_px"])
    report = {"session":"3d", "anchor":audit["anchor"], "drand_round":audit["drand_round"],
              "width":w, "height":h, "bytes":entry.stat().st_size, "png_chunks":chunks,
              "sha256":digest, "runs":runs, "preserved_sha256":preservation,
              "cap_height_px_by_zone":{k:{"min":min(v),"max":max(v)} for k,v in sizes.items()},
              "em_px_by_zone":{k:{"min":round(min(v),2),"max":round(max(v),2)} for k,v in em_sizes.items()},
              "font_glyph_checks":glyph_checks,
              "crops":{k:str((out/("crop_"+k+".png")).relative_to(root)) for k in zones}}
    (root/"verification3d.json").write_text(json.dumps(report, indent=2, ensure_ascii=False)+"\n")
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
