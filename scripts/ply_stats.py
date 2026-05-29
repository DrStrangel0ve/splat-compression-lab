#!/usr/bin/env python3
"""Print basic storage stats for PLY files."""

from __future__ import annotations

import argparse
import csv
import glob
import hashlib
import json
from pathlib import Path
from typing import Any


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+", help="PLY paths or glob patterns.")
    parser.add_argument("--markdown", action="store_true", help="Emit a Markdown table instead of JSON.")
    parser.add_argument("--csv", type=Path, default=None, help="Optional CSV output path.")
    parser.add_argument("--hash", action="store_true", help="Include SHA256 hashes.")
    return parser.parse_args()


def expand_paths(patterns: list[str]) -> list[Path]:
    paths: list[Path] = []
    for pattern in patterns:
        matches = glob.glob(pattern, recursive=True)
        if matches:
            paths.extend(Path(match) for match in matches)
        else:
            paths.append(Path(pattern))
    return sorted(set(paths))


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_header(path: Path) -> tuple[list[str], int]:
    header: list[str] = []
    offset = 0
    with path.open("rb") as handle:
        for raw in handle:
            offset += len(raw)
            line = raw.decode("utf-8", errors="replace").rstrip("\r\n")
            header.append(line)
            if line == "end_header":
                return header, offset
    raise ValueError(f"{path} does not contain a complete PLY header")


def stats_for(path: Path, include_hash: bool) -> dict[str, Any]:
    header, header_bytes = read_header(path)
    file_bytes = path.stat().st_size
    vertex_count = 0
    face_count = 0
    fmt = "unknown"
    for line in header:
        parts = line.split()
        if len(parts) >= 3 and parts[0] == "format":
            fmt = parts[1]
        if len(parts) == 3 and parts[:2] == ["element", "vertex"]:
            vertex_count = int(parts[2])
        if len(parts) == 3 and parts[:2] == ["element", "face"]:
            face_count = int(parts[2])

    payload_bytes = max(0, file_bytes - header_bytes)
    result: dict[str, Any] = {
        "path": str(path),
        "format": fmt,
        "file_bytes": file_bytes,
        "header_bytes": header_bytes,
        "payload_bytes": payload_bytes,
        "vertex_count": vertex_count,
        "face_count": face_count,
        "bytes_per_vertex": (payload_bytes / vertex_count) if vertex_count else None,
    }
    if include_hash:
        result["sha256"] = sha256(path)
    return result


def print_markdown(rows: list[dict[str, Any]]) -> None:
    print("| Path | Format | Vertices | Faces | File bytes | Bytes/vertex |")
    print("| --- | --- | ---: | ---: | ---: | ---: |")
    for row in rows:
        bpv = row["bytes_per_vertex"]
        bpv_text = "" if bpv is None else f"{bpv:.2f}"
        print(f"| `{row['path']}` | {row['format']} | {row['vertex_count']} | {row['face_count']} | {row['file_bytes']} | {bpv_text} |")


def write_csv(rows: list[dict[str, Any]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = ["path", "format", "file_bytes", "header_bytes", "payload_bytes", "vertex_count", "face_count", "bytes_per_vertex"]
    if rows and "sha256" in rows[0]:
        fieldnames.append("sha256")
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow({field: row.get(field) for field in fieldnames})


def main() -> None:
    args = parse_args()
    rows = [stats_for(path, args.hash) for path in expand_paths(args.paths) if path.exists()]
    if args.csv:
        write_csv(rows, args.csv)
    if args.markdown:
        print_markdown(rows)
    else:
        print(json.dumps(rows, indent=2))


if __name__ == "__main__":
    main()
