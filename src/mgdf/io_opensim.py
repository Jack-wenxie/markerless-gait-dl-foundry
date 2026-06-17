from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class OpenSimTable:
    path: Path
    metadata: dict[str, str]
    columns: list[str]
    data: dict[str, list[float]]


def read_opensim_table(path: Path) -> OpenSimTable:
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    try:
        header_end = lines.index("endheader")
    except ValueError as exc:
        raise ValueError(f"{path} has no endheader marker") from exc

    metadata: dict[str, str] = {}
    for line in lines[:header_end]:
        if "=" in line:
            key, value = line.split("=", 1)
            metadata[key.strip()] = value.strip()

    if header_end + 1 >= len(lines):
        raise ValueError(f"{path} has no column header")

    columns = lines[header_end + 1].split()
    rows: list[list[float]] = []
    for line in lines[header_end + 2 :]:
        if not line.strip():
            continue
        row = [float(value) for value in line.split()]
        if len(row) != len(columns):
            raise ValueError(f"{path} row has {len(row)} values, expected {len(columns)}")
        rows.append(row)

    if not rows:
        raise ValueError(f"{path} has no data rows")

    data = {column: [row[idx] for row in rows] for idx, column in enumerate(columns)}
    return OpenSimTable(path=path, metadata=metadata, columns=columns, data=data)
