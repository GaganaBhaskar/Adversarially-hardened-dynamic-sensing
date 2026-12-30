"""Characterize provisional APSV clean-fidelity and recovery limits from frozen M5 evidence.

This script reads only the committed M5 noise calibration and archived S4
trial JSON files. It does not run M5, inspect sensor tensors, or modify any
controller. Its output remains PROVISIONAL until the separate A0 parity gate
passes in the complete AHDS runtime.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TRIAL_IDS = tuple(
    f"{scenario}_seed_{seed}"
    for scenario in ("R17", "R18", "R20")
    for seed in (42, 123, 2026)
)
EXPECTED_BASELINE = {
    "R17": {
        "controller_exposure_total_variation_ms": 10.0,
        "controller_max_exposure_step_ms": 5.0,
        "recovery_delay_frames": 7,
        "recovery_exposure_total_variation_ms": 3.92246875,
        "recovery_max_exposure_step_ms": 1.60446825,
        "recovery_overshoot_ms": 0.0,
        "stable_hold_frames_after_restore": 23,
    },
    "R18": {
        "controller_exposure_total_variation_ms": 0.0,
        "controller_max_exposure_step_ms": 0.0,
        "controller_exposure_change_count": 0,
    },
    "R20": {
        "controller_exposure_total_variation_ms": 10.0,
        "controller_max_exposure_step_ms": 5.0,
        "recovery_delay_frames": 7,
        "recovery_exposure_total_variation_ms": 4.211875,
        "recovery_max_exposure_step_ms": 1.60446825,
        "recovery_overshoot_ms": 0.0,
        "stable_hold_frames_after_restore": 23,
    },
}


def _finite_values(rows: list[dict], key: str) -> list[float]:
    values = [row.get(key) for row in rows]
    if any(not isinstance(value, (int, float)) or isinstance(value, bool) or not math.isfinite(float(value)) for value in values):
        raise ValueError(f"Expected finite numeric values for {key}.")
    return [float(value) for value in values]


def summarize_trial(trial: dict, *, tolerance: float = 1e-9) -> dict:
    """Summarize one archived M5 S4 trial without rerunning its controller."""
    if not isinstance(trial, dict) or not isinstance(trial.get("result"), dict):
        raise ValueError("Trial must contain a result mapping.")
    spec = trial.get("scenario_spec")
    result = trial["result"]
    if not isinstance(spec, dict):
        raise ValueError("Trial must contain scenario_spec.")
    scenario_id = spec.get("scenario_id")
    seed = int(trial.get("seed", -1))
    if scenario_id not in {"R17", "R18", "R20"} or seed not in {42, 123, 2026}:
        raise ValueError("Unexpected scenario or seed in archived trial.")

    frames = sorted(
        (row for row in result.get("frames", []) if row.get("strategy") == "S4"),
        key=lambda row: row["frame"],
    )
    regional = [
        row for row in result.get("regional_metrics", []) if row.get("strategy") == "S4"
    ]
    if not frames or not regional:
        raise ValueError("Archived trial has no S4 frame or regional records.")
    if len(frames) != int(spec.get("total_frames", len(frames))):
        raise ValueError("S4 frame count does not match scenario_spec.total_frames.")

    clean_rows = [row for row in regional if row.get("phase") == "clean"]
    if not clean_rows:
        raise ValueError("Archived trial has no clean-phase regional rows.")
    clean_reference = _finite_values(clean_rows, "reference_mae")
    clean_radiance = _finite_values(clean_rows, "clean_radiance_reconstruction_mae")
    if len(clean_radiance) != len(clean_reference):
        raise ValueError("Clean reference and radiance MAE row counts differ.")
    exposures = _finite_values(frames, "applied_exposure_ms")
    exposure_steps = [abs(exposures[i] - exposures[i - 1]) for i in range(1, len(exposures))]
    event_rows = [row for row in frames if row.get("event_active") is True]

    recovery = {
        "event_end_frame": None,
        "reference_exposure_ms": None,
        "restore_frame": None,
        "recovery_delay_frames": None,
        "recovery_exposure_total_variation_ms": 0.0,
        "recovery_max_exposure_step_ms": 0.0,
        "recovery_overshoot_ms": None,
        "stable_hold_frames_after_restore": None,
    }
    if event_rows:
        event_end_frame = max(int(row["frame"]) for row in event_rows)
        event_end_row = next(row for row in frames if int(row["frame"]) == event_end_frame)
        reference_exposure = event_end_row.get("reference_exposure")
        if not isinstance(reference_exposure, (int, float)) or isinstance(reference_exposure, bool):
            raise ValueError("Disturbance trial lacks a numeric reference_exposure at event end.")
        restore_row = next(
            (
                row for row in frames
                if int(row["frame"]) > event_end_frame
                and abs(float(row["applied_exposure_ms"]) - float(reference_exposure)) <= tolerance
                and row.get("protection_active") is False
                and row.get("tracker_state") == "NORMAL"
            ),
            None,
        )
        if restore_row is None:
            raise ValueError(f"{scenario_id} seed {seed} did not restore to reference exposure.")
        restore_frame = int(restore_row["frame"])
        recovery_values = [
            float(row["applied_exposure_ms"])
            for row in frames
            if event_end_frame <= int(row["frame"]) <= restore_frame
        ]
        recovery_steps = [
            abs(recovery_values[i] - recovery_values[i - 1])
            for i in range(1, len(recovery_values))
        ]
        stable_hold = sum(
            1
            for row in frames
            if int(row["frame"]) > restore_frame
            and abs(float(row["applied_exposure_ms"]) - float(reference_exposure)) <= tolerance
            and row.get("protection_active") is False
            and row.get("tracker_state") == "NORMAL"
        )
        recovery = {
            "event_end_frame": event_end_frame,
            "reference_exposure_ms": float(reference_exposure),
            "restore_frame": restore_frame,
            "recovery_delay_frames": restore_frame - event_end_frame,
            "recovery_exposure_total_variation_ms": sum(recovery_steps),
            "recovery_max_exposure_step_ms": max(recovery_steps, default=0.0),
            "recovery_overshoot_ms": max(
                0.0,
                max(
                    float(row["applied_exposure_ms"]) - float(reference_exposure)
                    for row in frames if int(row["frame"]) >= event_end_frame
                ),
            ),
            "stable_hold_frames_after_restore": stable_hold,
        }

    return {
        "trial_id": trial.get("trial_id"),
        "scenario_id": scenario_id,
        "seed": seed,
        "illumination": spec.get("illumination"),
        "frame_count": len(frames),
        "clean_region_rows": len(clean_rows),
        "clean_reference_mae_mean": sum(clean_reference) / len(clean_reference),
        "clean_reference_mae_max": max(clean_reference),
        "clean_radiance_reconstruction_mae_mean": sum(clean_radiance) / len(clean_radiance),
        "controller_exposure_total_variation_ms": sum(exposure_steps),
        "controller_max_exposure_step_ms": max(exposure_steps, default=0.0),
        "controller_exposure_change_count": sum(step > tolerance for step in exposure_steps),
        "actions": sorted({str(row.get("action")) for row in frames}),
        "tracker_states": sorted({str(row.get("tracker_state")) for row in frames}),
        **recovery,
    }


def _assert_close(actual: float, expected: float, label: str, tolerance: float) -> None:
    if not math.isclose(float(actual), float(expected), rel_tol=0.0, abs_tol=tolerance):
        raise AssertionError(f"{label}: expected {expected}, observed {actual}.")


def characterize(root: Path = ROOT, *, tolerance: float = 1e-9) -> dict:
    calibration_path = root / "results" / "module5" / "multi_scenario_robustness" / "noise_recovery_calibration.json"
    calibration = json.loads(calibration_path.read_text(encoding="utf-8"))
    for mode in ("canonical", "dusk"):
        if calibration[mode].get("disturbance_results_used") is not False:
            raise ValueError(f"{mode} calibration is not clean-only.")
        if calibration[mode].get("threshold_rule") != "max(0.002, 1.10 * maximum clean-only nominal MAE)":
            raise ValueError(f"Unexpected {mode} clean-MAE threshold rule.")

    summaries = []
    for trial_id in TRIAL_IDS:
        trial_path = root / "results" / "module5" / "multi_scenario_robustness" / "trials" / f"{trial_id}.json"
        trial = json.loads(trial_path.read_text(encoding="utf-8"))
        if trial.get("trial_id") != trial_id:
            raise ValueError(f"Trial id mismatch in {trial_path.name}.")
        summary = summarize_trial(trial, tolerance=tolerance)
        mode = summary["illumination"]
        threshold = float(calibration[mode]["noise_aware_mae_threshold"])
        if summary["clean_reference_mae_max"] > threshold + tolerance:
            raise AssertionError(
                f"{trial_id} clean reference MAE {summary['clean_reference_mae_max']} "
                f"exceeds {mode} clean-only threshold {threshold}."
            )
        expected = EXPECTED_BASELINE[summary["scenario_id"]]
        for key, value in expected.items():
            _assert_close(summary[key], value, f"{trial_id}.{key}", tolerance)
        if summary["scenario_id"] == "R18":
            if summary["actions"] != ["HOLD"] or summary["tracker_states"] != ["NORMAL"]:
                raise AssertionError(f"{trial_id} clean negative control did not remain HOLD/NORMAL.")
        if summary["scenario_id"] in {"R17", "R18"} and mode != "canonical":
            raise AssertionError(f"{trial_id} should use canonical illumination calibration.")
        if summary["scenario_id"] == "R20" and mode != "dusk":
            raise AssertionError(f"{trial_id} should use dusk illumination calibration.")
        summaries.append(summary)

    by_scenario = {}
    for scenario_id in ("R17", "R18", "R20"):
        group = [row for row in summaries if row["scenario_id"] == scenario_id]
        if len(group) != 3 or {row["seed"] for row in group} != {42, 123, 2026}:
            raise AssertionError(f"{scenario_id} does not contain the expected three seeds.")
        by_scenario[scenario_id] = {
            "seeds": [row["seed"] for row in group],
            "clean_reference_mae_mean_across_seed_means": sum(row["clean_reference_mae_mean"] for row in group) / len(group),
            "clean_reference_mae_max_observed": max(row["clean_reference_mae_max"] for row in group),
            "clean_radiance_reconstruction_mae_mean_across_seed_means": sum(row["clean_radiance_reconstruction_mae_mean"] for row in group) / len(group),
            "controller_exposure_total_variation_ms": [row["controller_exposure_total_variation_ms"] for row in group],
            "controller_max_exposure_step_ms": [row["controller_max_exposure_step_ms"] for row in group],
            "recovery_delay_frames": [row["recovery_delay_frames"] for row in group],
            "recovery_exposure_total_variation_ms": [row["recovery_exposure_total_variation_ms"] for row in group],
            "recovery_max_exposure_step_ms": [row["recovery_max_exposure_step_ms"] for row in group],
            "recovery_overshoot_ms": [row["recovery_overshoot_ms"] for row in group],
            "stable_hold_frames_after_restore": [row["stable_hold_frames_after_restore"] for row in group],
        }

    r18_means = [row["clean_reference_mae_mean"] for row in summaries if row["scenario_id"] == "R18"]
    calibration_mean = float(calibration["canonical"]["mean_clean_mae"])
    r18_mean = sum(r18_means) / len(r18_means)
    return {
        "task_id": "APSV-01D-01-E03",
        "status": "PROVISIONAL_PENDING_A0_PARITY",
        "source": {
            "clean_calibration": "results/module5/multi_scenario_robustness/noise_recovery_calibration.json",
            "archived_trials": list(TRIAL_IDS),
            "baseline_strategy": "S4",
            "disturbance_results_used_for_clean_mae_threshold": False,
        },
        "clean_reference_mae": {
            "primary_metric": "reference_mae",
            "scope": "regional rows with phase == clean",
            "thresholds_by_illumination": {
                mode: float(calibration[mode]["noise_aware_mae_threshold"])
                for mode in ("canonical", "dusk")
            },
            "calibration_summary": {
                mode: {
                    "seeds": calibration[mode]["calibration_seeds"],
                    "sample_count": calibration[mode]["sample_count"],
                    "mean_clean_mae": calibration[mode]["mean_clean_mae"],
                    "maximum_clean_mae": calibration[mode]["maximum_clean_mae"],
                    "threshold_rule": calibration[mode]["threshold_rule"],
                }
                for mode in ("canonical", "dusk")
            },
            "r18_s4_mean_crosscheck": {
                "mean_across_three_seed_means": r18_mean,
                "calibration_mean": calibration_mean,
                "absolute_difference": abs(r18_mean - calibration_mean),
            },
            "not_the_same_metric": "clean_radiance_reconstruction_mae is reported separately and is not compared to the reference_mae calibration threshold.",
        },
        "provisional_recovery_smoothness_limits": {
            "scope": "M5 controller applied_exposure_ms trajectory only; A-B-A probe capture exposures must be logged and reported separately.",
            "R17": {
                "recovery_delay_frames_max": 7,
                "recovery_exposure_total_variation_ms_max": 3.92246875,
                "recovery_max_exposure_step_ms_max": 1.60446825,
                "recovery_overshoot_ms_max": 0.0,
                "stable_hold_frames_after_restore_min": 23,
            },
            "R20": {
                "recovery_delay_frames_max": 7,
                "recovery_exposure_total_variation_ms_max": 4.211875,
                "recovery_max_exposure_step_ms_max": 1.60446825,
                "recovery_overshoot_ms_max": 0.0,
                "stable_hold_frames_after_restore_min": 23,
            },
            "R18_clean_negative_control": {
                "controller_exposure_total_variation_ms_max": 0.0,
                "controller_max_exposure_step_ms_max": 0.0,
                "controller_exposure_change_count_max": 0,
                "expected_actions": ["HOLD"],
                "expected_tracker_states": ["NORMAL"],
            },
            "all_disturbance_trials": {
                "controller_exposure_total_variation_ms_max": 10.0,
                "controller_max_exposure_step_ms_max": 5.0,
            },
        },
        "trial_summaries": summaries,
        "scenario_summary": by_scenario,
        "numeric_tolerance": tolerance,
        "acceptance_note": "These limits are characterized from archived M5 S4 and clean-only calibration evidence. Keep them provisional until the independent A0 replay parity workflow passes.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "results" / "apsv_01d" / "APSV-01D-01_CLEAN_LIMIT_CHARACTERIZATION.json",
    )
    args = parser.parse_args()
    report = characterize()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": report["status"],
        "output": str(args.output),
        "clean_reference_mae_thresholds": report["clean_reference_mae"]["thresholds_by_illumination"],
        "recovery_limits": report["provisional_recovery_smoothness_limits"],
    }, indent=2))


if __name__ == "__main__":
    main()
