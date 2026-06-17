# Eval Card

## Metric Contract

- `event_f1`: gait-event match within the configured tolerance.
- `phase_mae_s`: mean absolute phase timing error in seconds.
- `joint_angle_rmse_deg`: average RMSE across available joint-angle series.
  Reference and markerless time vectors must first pass the element-wise
  alignment guard (`max_abs_time_diff_s <= 1e-12`).

## Day-1 Real-Data Baseline

Current values come from OpenCap/SimTK `LabValidation_withoutVideos`,
`subject2 / walking1`:

- `joint_angle_rmse_deg_mean = 7.300845433302371`
- `event_f1 = 0.9166666666666666`
- `phase_mae_s = 0.026666666666666682`
- `marker_error_rms_mean_m = 0.011546504620253164`
- `marker_error_max_m = 0.02790194`

`event_f1` and `phase_mae_s` are derived from local extrema of right/left knee
flexion in markerless IK compared with Mocap IK. This is an event-proxy smoke
metric, not an externally annotated heel-strike/toe-off benchmark.

## Thresholds

- `joint_angle_rmse_deg_mean <= 8.0`
- `event_f1 >= 0.75`
- `phase_mae_s <= 0.05`
- `marker_error_rms_mean_m <= 0.02`
- `marker_error_max_m <= 0.05`

## Verify

```powershell
.\scripts\verify.ps1 -ExpectBadInputFail
```

The verifier recomputes metrics in memory, compares against
`artifacts/baseline_metrics.json`, hashes the selected raw files, and does not
rewrite artifacts. With `-ExpectBadInputFail`, it also feeds temporary malformed
OpenSim tables to the parser and asserts `ValueError`.

The frozen parse-smoke and selected-trial JSON files gate stable metrics and raw
package SHA. Runtime `selected_trial` metadata may expose additional diagnostic
fields, including time-vector alignment, without forcing an artifact re-freeze.
