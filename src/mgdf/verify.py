from __future__ import annotations

import argparse
import json
import sys
import tempfile
from pathlib import Path
from typing import Any

from mgdf.io_opensim import read_opensim_table
from mgdf.opencap import compute_real_metrics, sha256_file


REQUIRED_FILES = [
    "README.md",
    "CONTEXT.md",
    "EVIDENCE_MATRIX.md",
    "dataset-card.md",
    "eval-card.md",
    "rca-skeleton.md",
    "docs/adr/ADR-0001-day1-data-route.md",
    "artifacts/baseline_metrics.json",
    "artifacts/manifest.json",
    "artifacts/parse_smoke.json",
    "tests/golden/selected_trial.json",
]


def read_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8-sig") as handle:
        return json.load(handle)


def check_required_files(root: Path) -> None:
    missing = [relative for relative in REQUIRED_FILES if not (root / relative).is_file()]
    if missing:
        raise AssertionError(f"missing required files: {missing}")


def check_manifest(root: Path) -> None:
    manifest = read_json(root / "artifacts" / "manifest.json")
    for item in manifest["files"]:
        relative = item["repo_relative_source"]
        expected = item["sha256"]
        actual = sha256_file(root / relative)
        if actual != expected:
            raise AssertionError(f"sha256 drift for {relative}: expected {expected}, got {actual}")


def check_baseline(root: Path, computed: dict[str, Any]) -> None:
    baseline = read_json(root / "artifacts" / "baseline_metrics.json")
    metrics = computed["metrics"]
    expected_metrics = baseline["metrics"]
    thresholds = baseline["thresholds"]

    for name, expected in expected_metrics.items():
        actual = metrics[name]
        if abs(actual - float(expected)) > 1e-10:
            raise AssertionError(f"baseline metric drift for {name}: expected {expected}, got {actual}")

    if metrics["joint_angle_rmse_deg_mean"] > thresholds["joint_angle_rmse_deg_mean_max"]:
        raise AssertionError("joint_angle_rmse_deg_mean exceeds threshold")
    if metrics["event_f1"] < thresholds["event_f1_min"]:
        raise AssertionError("event_f1 below threshold")
    if metrics["phase_mae_s"] > thresholds["phase_mae_s_max"]:
        raise AssertionError("phase_mae_s exceeds threshold")
    if metrics["marker_error_rms_mean_m"] > thresholds["marker_error_rms_mean_m_max"]:
        raise AssertionError("marker_error_rms_mean_m exceeds threshold")
    if metrics["marker_error_max_m"] > thresholds["marker_error_max_m_max"]:
        raise AssertionError("marker_error_max_m exceeds threshold")


def check_parse_smoke(root: Path, computed: dict[str, Any]) -> None:
    smoke = read_json(root / "artifacts" / "parse_smoke.json")
    selected = smoke["selected_trial"]
    computed_selected = computed["selected_trial"]
    for key in ("reference_rows", "predicted_rows", "time_start_s", "time_end_s", "package_zip_sha256"):
        if selected[key] != computed_selected[key]:
            raise AssertionError(f"parse_smoke selected_trial drift for {key}")


def check_golden_fixture(root: Path, computed: dict[str, Any]) -> None:
    frozen = read_json(root / "tests" / "golden" / "selected_trial.json")
    if frozen["metrics"] != computed["metrics"]:
        raise AssertionError("golden selected_trial metrics drift")
    if frozen["selected_trial"]["package_zip_sha256"] != computed["selected_trial"]["package_zip_sha256"]:
        raise AssertionError("golden selected_trial package sha drift")


def expect_parser_value_error(path: Path, contents: str) -> None:
    path.write_text(contents, encoding="utf-8")
    try:
        read_opensim_table(path)
    except ValueError:
        return
    except Exception as exc:  # pragma: no cover - defensive type check for the sentinel.
        raise AssertionError(f"bad-input sentinel raised {type(exc).__name__}, expected ValueError") from exc
    raise AssertionError(f"bad-input sentinel did not fail for {path.name}")


def check_bad_input_sentinel(root: Path) -> None:
    _ = root
    with tempfile.TemporaryDirectory(prefix="mgdf_bad_input_") as temp_dir:
        temp_root = Path(temp_dir)
        expect_parser_value_error(
            temp_root / "missing_endheader.mot",
            "name malformed_missing_endheader\ninDegrees=yes\nnRows=1\nnColumns=2\ntime knee_angle_r\n0.0 1.0\n",
        )
        expect_parser_value_error(
            temp_root / "short_row.mot",
            "name malformed_short_row\ninDegrees=yes\nnRows=1\nnColumns=3\nendheader\ntime knee_angle_r knee_angle_l\n0.0 1.0\n",
        )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True)
    parser.add_argument("--expect-bad-input-fail", action="store_true")
    args = parser.parse_args(argv)

    root = Path(args.root).resolve()
    check_required_files(root)
    computed = compute_real_metrics(root)
    check_parse_smoke(root, computed)
    check_baseline(root, computed)
    check_golden_fixture(root, computed)
    check_manifest(root)
    if args.expect_bad_input_fail:
        check_bad_input_sentinel(root)

    result = {
        "VERIFY_PASS": True,
        "selected_trial": computed["selected_trial"],
        "metrics": computed["metrics"],
        "bad_input_sentinel_checked": bool(args.expect_bad_input_fail),
        "note": "real OpenCap/SimTK LabValidation_withoutVideos subject2/walking1; no runtime download",
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
