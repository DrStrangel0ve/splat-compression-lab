#!/usr/bin/env python3
"""Create gzip-compressed copies of PLY assets and report size ratios."""

from __future__ import annotations

import argparse
import csv
import gzip
import json
from pathlib import Path
from typing import Any


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-root", type=Path, default=Path("exports"))
    parser.add_argument("--output-root", type=Path, default=Path("compressed/gzip"))
    parser.add_argument("--summary-prefix", type=Path, default=Path("results/gzip_summary"))
    return parser.parse_args()


def gzip_file(source: Path, destination: Path) -> dict[str, Any]:
    destination.parent.mkdir(parents=True, exist_ok=True)
    with source.open("rb") as src, gzip.open(destination, "wb", compresslevel=9) as dst:
        for chunk in iter(lambda: src.read(1024 * 1024), b""):
            dst.write(chunk)
    raw_bytes = source.stat().st_size
    compressed_bytes = destination.stat().st_size
    return {
        "source": str(source),
        "compressed": str(destination),
        "raw_bytes": raw_bytes,
        "gzip_bytes": compressed_bytes,
        "ratio": compressed_bytes / raw_bytes if raw_bytes else None,
        "saved_bytes": raw_bytes - compressed_bytes,
    }


def write_csv(rows: list[dict[str, Any]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["source", "compressed", "raw_bytes", "gzip_bytes", "ratio", "saved_bytes"])
        writer.writeheader()
        writer.writerows(rows)


def write_markdown(rows: list[dict[str, Any]], path: Path) -> None:
    lines = [
        "# Gzip Compression Summary",
        "",
        "| Source | Raw bytes | Gzip bytes | Ratio | Saved bytes |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for row in rows:
        ratio = "" if row["ratio"] is None else f"{row['ratio']:.3f}"
        lines.append(f"| `{row['source']}` | {row['raw_bytes']} | {row['gzip_bytes']} | {ratio} | {row['saved_bytes']} |")
    lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    args = parse_args()
    rows: list[dict[str, Any]] = []
    for source in sorted(args.input_root.glob("**/*.ply")):
        relative = source.relative_to(args.input_root)
        destination = args.output_root / relative.with_suffix(relative.suffix + ".gz")
        rows.append(gzip_file(source, destination))
    write_csv(rows, args.summary_prefix.with_suffix(".csv"))
    write_markdown(rows, args.summary_prefix.with_suffix(".md"))
    print(json.dumps({"assets": len(rows), "summary_prefix": str(args.summary_prefix)}, indent=2))


if __name__ == "__main__":
    main()
