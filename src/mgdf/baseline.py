from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from mgdf.opencap import build_manifest, compute_real_metrics, summarize_data_root, write_json


def build_artifacts(root: Path) -> dict[str, object]:
    computed = compute_real_metrics(root)
    generated_at = datetime.now(timezone.utc).isoformat()
    return {
        "baseline_metrics": {
            "schema_version": "real-opencap-0.1",
            "generated_at_utc": generated_at,
            "claim_boundary": "single OpenCap subject2/walking1 day-1 benchmark; no model training",
            "metrics": computed["metrics"],
            "thresholds": {
                "joint_angle_rmse_deg_mean_max": 8.0,
                "event_f1_min": 0.75,
                "phase_mae_s_max": 0.05,
                "marker_error_rms_mean_m_max": 0.02,
                "marker_error_max_m_max": 0.05,
            },
            "joint_rmse_by_column": computed["joint_rmse_by_column"],
            "selected_trial": computed["selected_trial"],
            "event_proxy": computed["event_proxy"],
        },
        "parse_smoke": {
            "schema_version": "real-opencap-0.1",
            "generated_at_utc": generated_at,
            "selected_trial": computed["selected_trial"],
            "data_summary": summarize_data_root(root),
        },
        "golden_fixture": computed,
        "manifest": build_manifest(root),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args(argv)

    root = Path(args.root).resolve()
    artifacts = build_artifacts(root)
    if args.write:
        write_json(root / "artifacts" / "baseline_metrics.json", artifacts["baseline_metrics"])  # type: ignore[arg-type]
        write_json(root / "artifacts" / "parse_smoke.json", artifacts["parse_smoke"])  # type: ignore[arg-type]
        write_json(root / "tests" / "golden" / "selected_trial.json", artifacts["golden_fixture"])  # type: ignore[arg-type]
        write_json(root / "artifacts" / "manifest.json", artifacts["manifest"])  # type: ignore[arg-type]
    print(json.dumps(artifacts["baseline_metrics"], ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
