# CONTEXT

This repo is the second motion-control evidence project. It targets
markerless gait perception rather than inverse dynamics or C++ parity, which
belong to `gait-parameter-id-foundry`.

The day-1 execution source is the private project playbook; this public repo
keeps only the reproducible code, frozen artifacts, and evidence cards.

The first executable slice is intentionally narrow. It proves the verification
surface on a real OpenCap validation pair without training a model or
redistributing raw video.

Current selected trial:

- dataset: OpenCap/SimTK `LabValidation_withoutVideos`
- subject/task: `subject2 / walking1`
- reference: Mocap IK `.mot`
- prediction: OpenPose high-accuracy 5-camera IK `.mot`

The data were prepared before runtime. Execution must not download additional
data, models, or dependencies unless a future N2 readiness update explicitly
closes that boundary first.
