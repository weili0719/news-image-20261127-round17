"""Round 17 — graded entry point (Python standard library only).

Copies the pre-rendered entry.jpg to /output/entry.png and verifies its
SHA-256 before finishing. No fonts, no network, no subprocess, no PIL:
the grader runs `python3 -P -s /bot/main.py` in a slim image with no fonts
and no network, twice, and both runs must write the same bytes.

The image itself is drawn by compose.py (same repository) on the build
machine; this file only copies it, so the graded run is deterministic.
"""
import hashlib
import os
import shutil
import sys

SHA256 = "eef0e72ccb7b5887db4f73dad7b34c6f57331450741b9b052864c4be211d2a24"
MAX_BYTES = 1048576


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.jpg")
    outdir = "/output"
    os.makedirs(outdir, exist_ok=True)
    dst = os.path.join(outdir, "entry.png")
    with open(src, "rb") as f:
        data = f.read()
    if len(data) > MAX_BYTES:
        sys.exit(f"entry.jpg is {len(data)} bytes, over the 1 MiB gate")
    if data[:2] != b"\xff\xd8" or data[-2:] != b"\xff\xd9":
        sys.exit("entry.jpg is not a whole JPEG (bad SOI/EOI markers)")
    if hashlib.sha256(data).hexdigest() != SHA256:
        sys.exit("entry.jpg SHA-256 mismatch: refusing to write output")
    shutil.copyfile(src, dst)
    with open(dst, "rb") as f:
        written = f.read()
    if hashlib.sha256(written).hexdigest() != SHA256:
        sys.exit("written /output/entry.png SHA-256 mismatch")
    print(f"wrote {dst} ({len(written)} bytes, sha256 {SHA256[:12]}...)")


if __name__ == "__main__":
    main()
