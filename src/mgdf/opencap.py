from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from mgdf.io_opensim import OpenSimTable, read_opensim_table
from mgdf.metrics import average_event_f1, joint_angle_rmse, mae, rmse


PACKAGE_SHA256 = "3290D485124FD12C85DD3BC9EE851F3A0530AD0FF58BC396973E665DD6D28187".lower()
DATA_ROOT = Path("data/raw/opencap/LabValidation_withoutVideos")
PACKAGE_ZIP = Path("data/raw/opencap/LabValidation_withoutVideos.zip")
REFERENCE_REL = DATA_ROOT / "subject2/OpenSimData/Mocap/IK/walking1.mot"
PREDICTED_REL = DATA_ROOT / "subject2/OpenSimData/Video/OpenPose_highAccuracy/5-cameras/IK/walking1.mot"
MARKER_ERROR_REL = DATA_ROOT / "subject2/OpenSimData/Video/OpenPose_highAccuracy/5-cameras/IK/walking1_ik_marker_errors.sto"

PRIMARY_JOINTS = [
    "hip_flexion_r",
    "hip_flexion_l",
    "knee_angle_r",
    "knee_angle_l",
    "ankle_angle_r",
    "ankle_angle_l",
]

EVENT_COLUMNS = ["knee_angle_r", "knee_angle_l"]
EVENT_TOLERANCE_S = 0.10
EVENT_MIN_SEPARATION_S = 0.25
TIME_ALIGNMENT_TOLERANCE_S = 1e-12


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_trial(root: Path) -> tuple[OpenSimTable, OpenSimTable, OpenSimTable]:
    reference = read_opensim_table(root / REFERENCE_REL)
    predicted = read_opensim_table(root / PREDICTED_REL)
    marker_error = read_opensim_table(root / MARKER_ERROR_REL)
    return reference, predicted, marker_error


def detect_local_extrema(times: list[float], values: list[float], kind: str) -> list[float]:
    candidates: list[float] = []
    for idx in range(1, len(values) - 1):
        previous_value = values[idx - 1]
        value = values[idx]
        next_value = values[idx + 1]
        if kind == "max" and value >= previous_value and value > next_value:
            candidates.append(times[idx])
        elif kind == "min" and value <= previous_value and value < next_value:
            candidates.append(times[idx])

    kept: list[float] = []
    for event_time in candidates:
        if not kept or event_time - kept[-1] >= EVENT_MIN_SEPARATION_S:
            kept.append(float(event_time))
    return kept


def knee_extrema_events(table: OpenSimTable) -> dict[str, list[float]]:
    times = table.data["time"]
    events: dict[str, list[float]] = {}
    for column in EVENT_COLUMNS:
        values = table.data[column]
        side = "right" if column.endswith("_r") else "left"
        events[f"{side}_knee_flexion_max"] = detect_local_extrema(times, values, "max")
        events[f"{side}_knee_flexion_min"] = detect_local_extrema(times, values, "min")
    return events


def assert_time_vectors_aligned(
    reference: OpenSimTable, predicted: OpenSimTable, tolerance_s: float = TIME_ALIGNMENT_TOLERANCE_S
) -> float:
    reference_time = reference.data["time"]
    predicted_time = predicted.data["time"]
    if len(reference_time) != len(predicted_time):
        raise ValueError(
            f"reference/predicted time length mismatch: {len(reference_time)} != {len(predicted_time)}"
        )
    if not reference_time:
        raise ValueError("reference/predicted time vectors are empty")

    max_abs_time_diff_s = max(abs(float(a) - float(b)) for a, b in zip(reference_time, predicted_time))
    if max_abs_time_diff_s > tolerance_s:
        raise ValueError(
            f"reference/predicted time vectors are not aligned: max_abs_time_diff_s={max_abs_time_diff_s}"
        )
    return max_abs_time_diff_s


def matched_event_time_differences(
    predicted: dict[str, list[float]], reference: dict[str, list[float]], tolerance_s: float
) -> list[float]:
    differences: list[float] = []
    for event_name in sorted(set(predicted) | set(reference)):
        used: set[int] = set()
        for predicted_time in predicted.get(event_name, []):
            best_idx = None
            best_delta = None
            for idx, reference_time in enumerate(reference.get(event_name, [])):
                if idx in used:
                    continue
                delta = abs(float(predicted_time) - float(reference_time))
                if delta <= tolerance_s and (best_delta is None or delta < best_delta):
                    best_idx = idx
                    best_delta = delta
            if best_idx is not None and best_delta is not None:
                used.add(best_idx)
                differences.append(best_delta)
    return differences


def compute_real_metrics(root: Path) -> dict[str, Any]:
    reference, predicted, marker_error = load_trial(root)
    for column in PRIMARY_JOINTS:
        if column not in reference.data or column not in predicted.data:
            raise ValueError(f"selected trial missing required joint column {column}")
    max_abs_time_diff_s = assert_time_vectors_aligned(reference, predicted)

    predicted_joint = {column: predicted.data[column] for column in PRIMARY_JOINTS}
    reference_joint = {column: reference.data[column] for column in PRIMARY_JOINTS}
    joint_rmse_by_column = {
        column: rmse(predicted.data[column], reference.data[column]) for column in PRIMARY_JOINTS
    }
    predicted_events = knee_extrema_events(predicted)
    reference_events = knee_extrema_events(reference)
    event_differences = matched_event_time_differences(
        predicted_events, reference_events, tolerance_s=EVENT_TOLERANCE_S
    )

    metrics = {
        "joint_angle_rmse_deg_mean": joint_angle_rmse(predicted_joint, reference_joint),
        "event_f1": average_event_f1(predicted_events, reference_events, tolerance_s=EVENT_TOLERANCE_S),
        "phase_mae_s": mae(event_differences, [0.0] * len(event_differences)),
        "marker_error_rms_mean_m": sum(marker_error.data["marker_error_RMS"]) / len(marker_error.data["marker_error_RMS"]),
        "marker_error_max_m": max(marker_error.data["marker_error_max"]),
    }

    return {
        "selected_trial": selected_trial_metadata(
            root, reference, predicted, marker_error, max_abs_time_diff_s=max_abs_time_diff_s
        ),
        "metrics": metrics,
        "joint_rmse_by_column": joint_rmse_by_column,
        "event_proxy": {
            "definition": "local extrema of right/left knee flexion from markerless IK compared with Mocap IK",
            "tolerance_s": EVENT_TOLERANCE_S,
            "min_separation_s": EVENT_MIN_SEPARATION_S,
            "predicted_events": predicted_events,
            "reference_events": reference_events,
            "matched_abs_time_differences_s": event_differences,
        },
    }


def selected_trial_metadata(
    root: Path,
    reference: OpenSimTable,
    predicted: OpenSimTable,
    marker_error: OpenSimTable,
    max_abs_time_diff_s: float,
) -> dict[str, Any]:
    return {
        "dataset": "OpenCap/SimTK LabValidation_withoutVideos",
        "subject": "subject2",
        "task": "walking1",
        "reference": str(REFERENCE_REL).replace("\\", "/"),
        "predicted": str(PREDICTED_REL).replace("\\", "/"),
        "marker_error": str(MARKER_ERROR_REL).replace("\\", "/"),
        "reference_rows": len(reference.data["time"]),
        "predicted_rows": len(predicted.data["time"]),
        "time_start_s": reference.data["time"][0],
        "time_end_s": reference.data["time"][-1],
        "time_vectors_identical": max_abs_time_diff_s == 0.0,
        "max_abs_time_diff_s": max_abs_time_diff_s,
        "time_alignment_tolerance_s": TIME_ALIGNMENT_TOLERANCE_S,
        "joint_columns": PRIMARY_JOINTS,
        "package_zip_sha256": sha256_file(root / PACKAGE_ZIP),
    }


def build_manifest(root: Path) -> dict[str, Any]:
    files = []
    for relative in [PACKAGE_ZIP, REFERENCE_REL, PREDICTED_REL, MARKER_ERROR_REL]:
        path = root / relative
        relative_text = str(relative).replace("\\", "/")
        files.append(
            {
                "path": relative_text,
                "repo_relative_source": relative_text,
                "sha256": sha256_file(path),
                "size_bytes": path.stat().st_size,
            }
        )
    return {
        "project": "markerless-gait-dl-foundry",
        "raw_root": str(DATA_ROOT).replace("\\", "/"),
        "files": files,
    }


def summarize_data_root(root: Path) -> dict[str, Any]:
    data_root = root / DATA_ROOT
    suffix_counts: dict[str, int] = {}
    file_count = 0
    dir_count = 0
    total_bytes = 0
    subjects = []
    for child in sorted(data_root.iterdir()):
        if child.is_dir():
            subjects.append(child.name)
    for path in data_root.rglob("*"):
        if path.is_dir():
            dir_count += 1
            continue
        file_count += 1
        total_bytes += path.stat().st_size
        suffix_counts[path.suffix.lower()] = suffix_counts.get(path.suffix.lower(), 0) + 1
    return {
        "data_root": str(DATA_ROOT).replace("\\", "/"),
        "file_count": file_count,
        "dir_count": dir_count,
        "size_bytes": total_bytes,
        "subjects": subjects,
        "suffix_counts": dict(sorted(suffix_counts.items(), key=lambda item: (-item[1], item[0]))),
    }


def write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
