from __future__ import annotations

import math


def rmse(predicted: list[float], reference: list[float]) -> float:
    if len(predicted) != len(reference):
        raise ValueError("predicted and reference must have the same length")
    if not predicted:
        raise ValueError("metric inputs must not be empty")
    return math.sqrt(sum((float(p) - float(r)) ** 2 for p, r in zip(predicted, reference)) / len(predicted))


def mae(predicted: list[float], reference: list[float]) -> float:
    if len(predicted) != len(reference):
        raise ValueError("predicted and reference must have the same length")
    if not predicted:
        raise ValueError("metric inputs must not be empty")
    return sum(abs(float(p) - float(r)) for p, r in zip(predicted, reference)) / len(predicted)


def event_f1(predicted: list[float], reference: list[float], tolerance_s: float) -> float:
    matched_reference: set[int] = set()
    true_positive = 0

    for pred_time in predicted:
        best_idx = None
        best_delta = None
        for idx, ref_time in enumerate(reference):
            if idx in matched_reference:
                continue
            delta = abs(float(pred_time) - float(ref_time))
            if delta <= tolerance_s and (best_delta is None or delta < best_delta):
                best_idx = idx
                best_delta = delta
        if best_idx is not None:
            matched_reference.add(best_idx)
            true_positive += 1

    false_positive = len(predicted) - true_positive
    false_negative = len(reference) - true_positive
    denominator = 2 * true_positive + false_positive + false_negative
    return 0.0 if denominator == 0 else (2 * true_positive) / denominator


def average_event_f1(predicted: dict[str, list[float]], reference: dict[str, list[float]], tolerance_s: float) -> float:
    event_names = sorted(set(predicted) | set(reference))
    if not event_names:
        raise ValueError("no event names available")
    values = [
        event_f1(predicted.get(name, []), reference.get(name, []), tolerance_s=tolerance_s)
        for name in event_names
    ]
    return sum(values) / len(values)


def joint_angle_rmse(predicted: dict[str, list[float]], reference: dict[str, list[float]]) -> float:
    joint_names = sorted(set(predicted) & set(reference))
    if not joint_names:
        raise ValueError("no overlapping joint-angle series available")
    values = [rmse(predicted[name], reference[name]) for name in joint_names]
    return sum(values) / len(values)
