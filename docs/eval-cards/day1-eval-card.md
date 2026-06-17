# Day-1 Eval Card

The current evaluation is a real-data single-trial smoke benchmark using
OpenCap/SimTK `LabValidation_withoutVideos`, `subject2 / walking1`.

It verifies:

- selected package size and SHA256 are recorded
- selected raw `.mot` and `.sto` files are hashed in `artifacts/manifest.json`
- markerless IK and Mocap IK time vectors are aligned before joint RMSE
- metrics are frozen in `artifacts/baseline_metrics.json`
- `scripts/verify.ps1 -ExpectBadInputFail` recomputes metrics without rewriting
  artifacts and exercises parser bad-input handling

It does not claim a full OpenCapBench result or externally annotated
heel-strike/toe-off event validation.
