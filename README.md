# markerless-gait-dl-foundry

Day-1 engineering checkpoint for a markerless gait pipeline that maps processed
markerless outputs to gait events, phase summaries, and joint-angle error
metrics against validation references.

## Scope

- Stage OpenCap/SimTK as the primary data route.
- Keep raw RGB video out of repo artifacts.
- Parse real OpenCap/OpenSim `.mot` and `.sto` validation tables.
- Verify event F1, phase MAE, and joint-angle RMSE with true assertions.
- Record data-access preflight separately from benchmark claims.

## Current Data State

OpenCap/SimTK `LabValidation_withoutVideos.zip` is available under:

`data/raw/opencap/`

The package zip is 3,029,832,907 bytes with SHA256
`3290d485124fd12c85dd3bc9ee851f3a0530ad0ff58bc396973e665dd6d28187`.
The extracted directory contains 11,141 files across 10 subjects.

Day-1 uses one real validation pair:

- reference: `subject2/OpenSimData/Mocap/IK/walking1.mot`
- markerless prediction:
  `subject2/OpenSimData/Video/OpenPose_highAccuracy/5-cameras/IK/walking1.mot`

## Verify

```powershell
.\scripts\verify.ps1 -ExpectBadInputFail
```

`verify.ps1` does not rewrite repo artifacts: it hashes the selected raw files,
parses the real OpenCap tables, recomputes metrics in memory, compares them
against the frozen baseline, checks the golden selected trial, and runs a
bad-input sentinel when requested. The sentinel writes temporary malformed
OpenSim files and asserts that the parser raises `ValueError`.

Joint-angle RMSE is computed only after reference and markerless time vectors
pass an element-wise alignment guard.

Current real-data smoke metrics:

- `joint_angle_rmse_deg_mean = 7.300845433302371`
- `event_f1 = 0.9166666666666666`
- `phase_mae_s = 0.026666666666666682`

The event metric is a knee-flexion-extrema proxy, not an externally annotated
heel-strike/toe-off benchmark.
