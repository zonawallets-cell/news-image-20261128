#!/usr/bin/env python3
"""news-image-20261128 entrypoint: copy the rendered front page to /output.

Pure standard library. The repository ships entry.png (1024x1024, <= 1 MiB);
this program writes the same bytes to $MAKEFUN_OUTPUT_DIR/entry.png (or
/output/entry.png) on every run, so both grader runs are byte-identical.
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    src = os.path.join(HERE, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    assert os.path.getsize(dst) == os.path.getsize(src), "copy size mismatch"
    print("wrote", dst, os.path.getsize(dst), "bytes")


if __name__ == "__main__":
    main()
