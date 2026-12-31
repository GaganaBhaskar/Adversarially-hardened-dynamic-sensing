import os
import json
from pathlib import Path

import pytest

from experiments.apsv_01.apsv_robustness_harness import APSVRobustnessHarness
from robustness_harness import RobustnessHarness


def _harness_stub():
    harness = object.__new__(APSVRobustnessHarness)
    harness.spec = {"scenario_id": "R18"}
    harness.trial_seed = 42
    return harness


def _record(strategy="S4", frame=0, mae=0.001):
    return {
        "scenario_id": "R18",
        "seed": 42,
        "strategy": strategy,
        "frame": frame,
        "phase": "clean",
        "applied_exposure_ms": 10.0,
        "next_exposure_ms": 10.0,
        "gain": 1.0,
        "action": "HOLD",
        "tracker_state": "NORMAL",
        "disturbance_detected": False,
        "saturation_ratio": 0.0,
        "adc_clipping_ratio": 0.0,
        "censored_ratio": 0.0,
        "mae": mae,
    }


def _archive(frames, regional):
    return {
        "trial_id": "R18_seed_42",
        "seed": 42,
        "scenario_spec": {"scenario_id": "R18"},
        "result": {
            "frames": frames,
            "regional_metrics": regional,
        },
    }


def test_a0_delegates_directly_to_frozen_m5_s4(monkeypatch):
    sentinel = {"frames": [], "regional_metrics": [], "observations": []}
    calls = []

    def fake_run(self, strategy, frame_count=None):
        calls.append((strategy, frame_count))
        return sentinel

    monkeypatch.setattr(RobustnessHarness, "run_robust_strategy", fake_run)
    result = _harness_stub().run_arm("A0", frame_count=7)
    assert result is sentinel
    assert calls == [("S4", 7)]


def test_a1_a2_a3_are_locked_until_a0_gate_is_accepted():
    harness = _harness_stub()
    for arm in ("A1", "A2", "A3"):
        with pytest.raises(NotImplementedError, match="A0 parity"):
            harness.run_arm(arm)


def test_a0_parity_checker_accepts_matching_s4_frame_and_region_records():
    harness = _harness_stub()
    frame = _record(frame=0)
    regional = {**_record(frame=0), "region": "full", "region_sample_count": 12}
    actual = {"frames": [frame], "regional_metrics": [regional], "observations": []}
    archived = _archive(
        [{**frame, "strategy": "S0"}, frame],
        [{**regional, "strategy": "S0"}, regional],
    )
    report = harness.verify_a0_parity(actual, archived)
    assert report["passed"] is True
    assert report["frame_records_actual"] == 1
    assert report["regional_records_actual"] == 1
    assert report["checked_numeric_values"] > 0
    assert report["max_absolute_error"] == 0.0


def test_a0_parity_checker_rejects_exposure_or_metric_drift():
    harness = _harness_stub()
    actual_frame = _record(frame=0)
    actual_region = {**_record(frame=0), "region": "full", "region_sample_count": 12}
    expected_frame = {**actual_frame, "next_exposure_ms": 9.5}
    expected_region = {**actual_region, "mae": 0.002}
    archived = _archive([expected_frame], [expected_region])
    report = harness.compare_a0_to_archived_m5_s4(
        {"frames": [actual_frame], "regional_metrics": [actual_region]},
        archived,
    )
    assert report["passed"] is False
    assert report["mismatch_count"] == 2


def test_a0_parity_rejects_scenario_and_seed_mismatch():
    harness = _harness_stub()
    frame = _record(frame=0)
    regional = {**frame, "region": "full", "region_sample_count": 12}
    actual = {"frames": [frame], "regional_metrics": [regional]}
    archived = _archive([frame], [regional])
    archived["scenario_spec"]["scenario_id"] = "R17"
    with pytest.raises(ValueError, match="scenario_id"):
        harness.compare_a0_to_archived_m5_s4(actual, archived)
    archived["scenario_spec"]["scenario_id"] = "R18"
    archived["seed"] = 123
    with pytest.raises(ValueError, match="seed"):
        harness.compare_a0_to_archived_m5_s4(actual, archived)


@pytest.mark.skipif(
    os.environ.get("AHDS_RUN_APSV_A0_PARITY") != "1",
    reason="Full deterministic M5 S4 replay is an explicit integration gate.",
)
@pytest.mark.parametrize("trial_id", ["R17_seed_42","R17_seed_123","R17_seed_2026","R18_seed_42","R18_seed_123","R18_seed_2026","R20_seed_42","R20_seed_123","R20_seed_2026"])
def test_a0_matches_archived_m5_s4_trajectory(trial_id):
    root = Path(__file__).resolve().parents[1]
    trial_path = root / "results" / "module5" / "multi_scenario_robustness" / "trials" / f"{trial_id}.json"
    archived = json.loads(trial_path.read_text(encoding="utf-8"))
    harness = APSVRobustnessHarness(
        archived["scenario_spec"],
        trial_seed=archived["seed"],
    )
    actual = harness.run_a0()
    report = harness.compare_a0_to_archived_m5_s4(actual, archived)
    output_dir = root / "results" / "apsv_01d" / "a0_parity"
    output_dir.mkdir(parents=True, exist_ok=True)
    report_path = output_dir / f"{trial_id}.json"
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    assert report["passed"] is True
