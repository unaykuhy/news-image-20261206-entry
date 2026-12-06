"""Copy the pre-rendered entry; Python 3.13, standard library, no network."""

import argparse
from pathlib import Path
import shutil


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("/output/entry.png"))
    args = parser.parse_args()
    source = Path(__file__).resolve().parent / "assets" / "entry.png"
    target = args.output.expanduser().resolve()
    target.parent.mkdir(parents=True, exist_ok=True)
    if source.resolve() != target:
        shutil.copyfile(source, target)


if __name__ == "__main__":
    main()
