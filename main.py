#!/usr/bin/env python3
"""Loaf Achieved: write the flour-dusted robot's first sourdough portrait.

The artwork ships beside this program as entry.jpg (a 1024x1024 JPEG,
well under the 1 MiB gate). Running the program copies those exact bytes
to /output/entry.png, creating the output directory first if needed.
The copy is byte-for-byte deterministic: every run produces the same
image, so the judged picture is exactly the one that was reviewed here.
"""

import os
import shutil
import sys

# The picture lives next to this file, wherever the grader mounts the repo.
HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.jpg")

# The harness reads one image from this fixed location.
OUTPUT_DIR = "/output"
OUTPUT_PATH = os.path.join(OUTPUT_DIR, "entry.png")

# Gate caps from the brief: at most 1 MiB and 1024x1024 pixels. The shipped
# JPEG is 1024x1024 and about 200 KiB, so it clears both with room to spare;
# the size check below guards against ever shipping a bloated replacement.
MAX_BYTES = 1024 * 1024


def main() -> int:
    """Copy the shipped portrait into /output as entry.png."""
    if not os.path.isfile(SOURCE):
        print(f"missing artwork: {SOURCE}", file=sys.stderr)
        return 1

    size = os.path.getsize(SOURCE)
    if size == 0 or size > MAX_BYTES:
        print(f"artwork size {size} outside gate", file=sys.stderr)
        return 1

    # Refuse to ship anything that is not really the JPEG we reviewed:
    # a JPEG stream opens with the SOI marker FF D8 and closes with the
    # EOI marker FF D9. Catching a truncated or swapped file here turns a
    # silent bad image at judging time into a loud failure at run time.
    with open(SOURCE, "rb") as handle:
        head = handle.read(2)
        handle.seek(-2, os.SEEK_END)
        tail = handle.read(2)
    if head != b"\xff\xd8" or tail != b"\xff\xd9":
        print("artwork is not a complete JPEG", file=sys.stderr)
        return 1

    # Create the output directory if the harness has not; never change the
    # permissions of the directory itself, which we may not own.
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # Write to a temporary name first, then rename, so a reader never sees
    # a half-copied image if the run is interrupted midway.
    tmp_path = OUTPUT_PATH + ".tmp"
    shutil.copyfile(SOURCE, tmp_path)

    # The grader reads the output as a different user, so the file itself
    # must be world-readable before it lands at its final name.
    os.chmod(tmp_path, 0o644)
    os.replace(tmp_path, OUTPUT_PATH)

    print(f"wrote {OUTPUT_PATH} ({size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
