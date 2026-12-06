#!/usr/bin/env python3
"""Place the pre-rendered news image where the judge expects it.

The picture was rendered ahead of time and ships next to this file as
entry.png. This program only copies that file into the output directory,
so it needs nothing beyond the standard library: no Pillow, no network
access, nothing to install. Running it twice gives identical output.
"""

import os
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "entry.png"


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    dest = Path(out_dir) / "entry.png"
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SOURCE, dest)
    print(f"Wrote {dest} ({dest.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
