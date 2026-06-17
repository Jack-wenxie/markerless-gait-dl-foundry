# Dataset Card

## Candidate

OpenCap/SimTK validation data.

Primary package preference:

1. `LabValidation_withoutVideos.zip`
2. `FieldStudy.zip`
3. `LabValidation_withVideos.zip` only if explicitly approved later

## Access Preflight

- As of: 2026-06-16
- Public project page: `https://simtk.org/projects/opencap`
- Package used: `LabValidation_withoutVideos.zip`
- Local path: `data/raw/opencap/LabValidation_withoutVideos.zip`
- Zip size: 3,029,832,907 bytes
- Zip SHA256:
  `3290d485124fd12c85dd3bc9ee851f3a0530ad0ff58bc396973e665dd6d28187`
- Extracted directory: `data/raw/opencap/LabValidation_withoutVideos`
- Extracted summary: 11,141 files / 820 directories / 7,657,562,907 bytes
- Downloads performed during execution: none

## License And Privacy Boundary

OpenCap processing/core code is Apache-2.0 on GitHub. The selected SimTK package
is the `withoutVideos` release, so raw RGB video is not part of the day-1
artifact path. Do not redistribute raw participant media or publish this repo
without the global privacy gate.

## Current Trial

Day-1 freezes one real validation pair:

- reference: `subject2/OpenSimData/Mocap/IK/walking1.mot`
- markerless prediction:
  `subject2/OpenSimData/Video/OpenPose_highAccuracy/5-cameras/IK/walking1.mot`
- marker error table:
  `subject2/OpenSimData/Video/OpenPose_highAccuracy/5-cameras/IK/walking1_ik_marker_errors.sto`

This is a single-trial engineering checkpoint, not a full OpenCapBench result.
