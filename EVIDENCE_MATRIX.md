# Evidence Matrix

| Evidence item | Current artifact | Status | Notes |
|---|---|---|---|
| Dataset card | `dataset-card.md` | ready | OpenCap/SimTK `LabValidation_withoutVideos` path, size, hash, and privacy boundary documented |
| Data preflight | `artifacts/preflight_report.json` | ready | User-authenticated SimTK download already prepared; no runtime download |
| Manifest + SHA256 | `artifacts/manifest.json` | ready | Tracks package zip and selected real OpenCap `.mot/.sto` files |
| Parse smoke | `artifacts/parse_smoke.json` | ready | 11,141 extracted files; selected trial 158 rows, 6 joint columns |
| Baseline metrics | `artifacts/baseline_metrics.json` | ready | Real subject2/walking1 markerless IK vs Mocap IK metrics |
| Golden selected trial | `tests/golden/selected_trial.json` | ready | Frozen selected-trial metadata, metrics, and event proxy |
| Verify | `scripts/verify.ps1` | PASS | Does not rewrite repo artifacts; malformed temp `.mot` sentinel exercises parser `ValueError`; artifact hashes unchanged before/after verify |
| Eval card | `eval-card.md` | ready | Documents event-proxy boundary and thresholds |
| RCA skeleton | `rca-skeleton.md` | ready | Failure taxonomy ready for real data |
