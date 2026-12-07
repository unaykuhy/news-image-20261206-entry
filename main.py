"""Export the session 3d large-type PNG deterministically; stdlib, no network.

Optional --rebuild composes blender_scene5.py using preserved cards and maps.
The default runtime only needs this file and assets/entry.png.
"""

import argparse
from pathlib import Path
import shutil
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("/output/entry.png"))
    parser.add_argument("--rebuild", action="store_true", help="Compose the large-type page with Blender 5.3.0; reuse existing cards and maps")
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    if args.rebuild:
        render = subprocess.run([
            "xvfb-run", "-a", str(Path.home() / "workspace/tools/blender/current/blender"),
            "-b", "-noaudio", "-t", "8", "--python", str(root / "blender_scene5.py"),
        ], capture_output=True, text=True, cwd=root)
        print(render.stdout, end="")
        print(render.stderr, end="", file=sys.stderr)
        # This sandbox's Xvfb wrapper returns 1 even when Blender exits 0.
        # Accept that wrapper status only after the scene confirms all writes.
        complete = "SESSION 3D COMPLETE e53d71ffd3837137f45a69ebcc24ee4bb3e11b94 34587303"
        if render.returncode and not (render.returncode == 1 and complete in render.stdout):
            raise subprocess.CalledProcessError(render.returncode, render.args)
    source = root / "assets" / "entry.png"
    target = args.output.expanduser().resolve()
    target.parent.mkdir(parents=True, exist_ok=True)
    if source.resolve() != target:
        shutil.copyfile(source, target)


if __name__ == "__main__":
    main()
