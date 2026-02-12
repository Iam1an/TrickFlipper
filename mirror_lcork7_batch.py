#!/usr/bin/env python3
"""
Batch Mirror LCORK7 → RCORK7

Mirrors all LCORK7 videos horizontally and outputs to ../RCORK7 with sequential
TRICK numbering starting at 057.

Run commands:
  Dry-run (verify mapping without processing):
    python mirror_lcork7_batch.py --dry-run

  Process (skip existing output files):
    python mirror_lcork7_batch.py

  Process (overwrite existing output files):
    python mirror_lcork7_batch.py --overwrite

  Custom start index and padding:
    python mirror_lcork7_batch.py --start-index 100 --pad 4
"""

import argparse
import os
import shutil
import subprocess
import sys

SUPPORTED_EXTENSIONS = (".mp4", ".mov", ".m4v")
INPUT_DIR_DEFAULT = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR_DEFAULT = os.path.join(os.path.dirname(INPUT_DIR_DEFAULT), "RCORK7")


def check_ffmpeg() -> bool:
    """Verify ffmpeg exists on PATH."""
    if shutil.which("ffmpeg") is None:
        return False
    return True


def collect_input_files(input_dir: str) -> list[str]:
    """Collect video files containing LCORK7, sorted lexicographically."""
    files = []
    for name in os.listdir(input_dir):
        if "LCORK7" not in name.upper():
            continue
        path = os.path.join(input_dir, name)
        if not os.path.isfile(path):
            continue
        ext = os.path.splitext(name)[1].lower()
        if ext not in SUPPORTED_EXTENSIONS:
            continue
        files.append(name)
    files.sort()
    return files


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Mirror LCORK7 videos horizontally and save as RCORK7."
    )
    parser.add_argument(
        "--input-dir",
        default=INPUT_DIR_DEFAULT,
        help=f"Input directory (default: {INPUT_DIR_DEFAULT})",
    )
    parser.add_argument(
        "--output-dir",
        default=OUTPUT_DIR_DEFAULT,
        help=f"Output directory (default: {OUTPUT_DIR_DEFAULT})",
    )
    parser.add_argument(
        "--start-index",
        type=int,
        default=57,
        help="Starting TRICK number (default: 57)",
    )
    parser.add_argument(
        "--pad",
        type=int,
        default=3,
        help="Zero-pad TRICK number to this many digits (default: 3)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print mapping and exit without processing",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Overwrite existing output files (default: skip existing)",
    )
    args = parser.parse_args()

    if not args.dry_run and not check_ffmpeg():
        print("Error: ffmpeg not found on PATH. Install with: brew install ffmpeg", file=sys.stderr)
        sys.exit(1)

    input_files = collect_input_files(args.input_dir)
    if not input_files:
        print("No LCORK7 video files found.", file=sys.stderr)
        sys.exit(0)

    # Build mapping: input_filename -> (output_filename, output_path)
    mapping = []
    for i, inp in enumerate(input_files):
        n = args.start_index + i
        ext = os.path.splitext(inp)[1]
        out_name = f"TRICK{n:0{args.pad}d}_RCORK7{ext}"
        out_path = os.path.join(args.output_dir, out_name)
        mapping.append((inp, out_name, out_path))

    # Print mapping
    print("Mapping:")
    for inp, out_name, out_path in mapping:
        print(f"  {inp} -> {out_name}")

    if args.dry_run:
        print(f"\nDry-run: {len(mapping)} file(s) would be processed.")
        return

    os.makedirs(args.output_dir, exist_ok=True)

    processed = 0
    skipped = 0

    for inp, out_name, out_path in mapping:
        if os.path.exists(out_path) and not args.overwrite:
            skipped += 1
            continue
        inp_path = os.path.join(args.input_dir, inp)
        cmd = [
            "ffmpeg",
            "-y",  # Overwrite output when --overwrite is used
            "-i", inp_path,
            "-vf", "hflip",
            "-c:v", "libx264",
            "-crf", "18",
            "-preset", "veryfast",
            "-c:a", "copy",
            out_path,
        ]
        subprocess.run(cmd, check=True)
        processed += 1

    # Summary
    print(f"\nSummary: total matched={len(mapping)}, processed={processed}, skipped={skipped}")


if __name__ == "__main__":
    main()
