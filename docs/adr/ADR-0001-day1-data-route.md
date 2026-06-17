# ADR-0001: Day-1 Data Route

## Decision

Use OpenCap/SimTK validation data as the primary target, but only after a
package-level access, size, license, and privacy preflight passes.

## Reason

OpenCap is directly aligned with markerless gait biomechanics and exposes
processed OpenSim-style outputs. Full video or large pose corpora would turn
day-1 into a data acquisition project rather than a reproducible engineering
checkpoint.

## Consequence

The initial repo is promoted to the no-video processed validation subset:
OpenCap/SimTK `LabValidation_withoutVideos`, `subject2 / walking1`. Day-1
claims remain limited to a single-trial engineering checkpoint and must not be
described as full OpenCapBench performance.
