# RCA Skeleton

Use this template for every failed real-data verification run.

## Failure Class

- no ground truth available
- pose or keypoint noise
- gait-event timing drift
- subject shift
- walking-speed shift
- pathology or atypical gait
- file schema drift
- privacy or redistribution boundary

## Minimum Evidence

- command invoked
- exact artifact path
- expected metric threshold
- observed metric value
- whether golden selected-trial or manifest hashes changed
- whether raw video or identifiable material was involved

## Decision

- fix parser
- adjust metric implementation
- quarantine dataset subset
- mark data route blocked
- escalate to user only for global user-stop boundaries
