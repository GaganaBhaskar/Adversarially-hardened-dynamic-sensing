"""Static regression checks for the APSV/M5 controller information boundary."""
from __future__ import annotations

import ast
import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = (
    "docs/module5/five_strategy_fairness_contract.json",
    "docs/research/apsv-01/APSV-01D-01_STARTUP_REFERENCE_CONTRACT.json",
    "docs/research/apsv-01/APSV-01D-01_E05_STARTUP_REFERENCE_PROTOCOL.md",
    "experiments/module5/five_strategy_closed_loop.py",
    "experiments/module5/robustness_harness.py",
    "experiments/apsv_01/apsv_robustness_harness.py",
    "src/ahds/module4_anomaly_detection/disturbance_assessor.py",
    "src/ahds/module4_anomaly_detection/saturation_detector.py",
    "src/ahds/module4_anomaly_detection/online_observability_estimator.py",
    "src/ahds/module5_defense/disturbance_aware_defense.py",
    "src/ahds/module5_defense/exposure_aware_observation.py",
)
pytestmark = pytest.mark.skipif(
    not all((ROOT / p).is_file() for p in REQUIRED),
    reason="Complete AHDS repository checkout required for static boundary checks.",
)


def read(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def function(source: str, name: str, cls: str | None = None) -> ast.FunctionDef:
    tree = ast.parse(source)
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and (cls is None or node.name == cls):
            for child in node.body:
                if isinstance(child, ast.FunctionDef) and child.name == name:
                    return child
    raise AssertionError(f"Missing {cls or '<module>'}.{name}")


def mapping_keys(fn: ast.FunctionDef, names=("sensor_result",)) -> set[str]:
    return {
        n.slice.value for n in ast.walk(fn)
        if isinstance(n, ast.Subscript)
        and isinstance(n.value, ast.Name) and n.value.id in names
        and isinstance(n.slice, ast.Constant) and isinstance(n.slice.value, str)
    }


def test_contract_and_controller_view_enforce_the_sensor_field_allowlist():
    contract = json.loads(read("docs/module5/five_strategy_fairness_contract.json"))
    boundary = contract["controller_information_boundary"]
    assert set(boundary["permitted_sensor_fields"]) == {"normalized_output", "saturated", "adc_clipped"}
    assert boundary["ground_truth_feedback_allowed"] is False
    assert {"clean_optical_scene", "actual_optical_scene", "attack_map", "attack_active", "phase_label", "reference_result_R", "counterfactual_result_C", "expected_electrons", "electrons"} <= set(boundary["evaluation_only_information"])
    source = read("experiments/module5/five_strategy_closed_loop.py")
    body = ast.get_source_segment(source, function(source, "controller_view", "FiveStrategyHarness"))
    assert "for name in sorted(self.permitted_fields)" in body
    assert "result[name]" in body and "assert set(view) == self.permitted_fields" in body


def test_s4_and_a0_paths_use_only_the_frozen_s4_delegation():
    source = read("experiments/module5/five_strategy_closed_loop.py")
    fn = function(source, "command", "FiveStrategyHarness")
    calls = [n for n in ast.walk(fn) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "update" and n.args and isinstance(n.args[0], ast.Name) and n.args[0].id == "view"]
    assert len(calls) == 1
    assert [ast.unparse(a) for a in calls[0].args] == ["view", "replace(config)", "assessment", "tracker_state"]
    a0_source = read("experiments/apsv_01/apsv_robustness_harness.py")
    tree = ast.parse(a0_source)
    cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "APSVRobustnessHarness")
    values = {n.targets[0].id: ast.literal_eval(n.value) for n in cls.body if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name)}
    assert values["ARM_TO_M5_STRATEGY"] == {"A0": "S4"}
    assert values["PENDING_ARMS"] == ("A1", "A2", "A3")
    run_arm = next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == "run_arm")
    assert any(isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Call) and isinstance(n.func.value.func, ast.Name) and n.func.value.func.id == "super" and n.func.attr == "run_robust_strategy" for n in ast.walk(run_arm))


def test_m4_m5_and_apsv_estimators_consume_only_sensor_derived_inputs():
    m5_source = read("src/ahds/module5_defense/disturbance_aware_defense.py")
    update = function(m5_source, "update", "DisturbanceAwareDefenseController")
    names = {n.id for n in ast.walk(update) if isinstance(n, ast.Name)}
    assert names.isdisjoint({"clean_scene", "actual_scene", "attack_map", "attack_active", "event_active", "phase_label", "expected_electrons", "electrons", "counterfactual", "reference_result", "reference_mae"})
    assert "sensor_result" in names and "sensor_config" in names and "assessment" in names and "tracker_state" in names
    assert "online_observability_estimator" not in m5_source and "OnlineObservabilityEstimator" not in m5_source
    obs_source = read("src/ahds/module5_defense/exposure_aware_observation.py")
    assert mapping_keys(function(obs_source, "estimate", "ExposureAwareObservationEstimator")) == {"normalized_output", "saturated", "adc_clipped"}
    online = read("src/ahds/module4_anomaly_detection/online_observability_estimator.py")
    measurement = function(online, "_measurement", "OnlineObservabilityEstimator")
    invalid = function(online, "_invalid_mask", "OnlineObservabilityEstimator")
    estimate = function(online, "estimate", "OnlineObservabilityEstimator")
    assert mapping_keys(measurement, ("result",)) == {"normalized_output"}
    assert 'for key in ("saturated", "adc_clipped")' in ast.get_source_segment(online, invalid)
    assert "self._measurement(sensor_result)" in ast.get_source_segment(online, estimate)
    assert "self._invalid_mask(sensor_result, frame)" in ast.get_source_segment(online, estimate)
    assessor = read("src/ahds/module4_anomaly_detection/disturbance_assessor.py")
    detect = ast.get_source_segment(assessor, function(assessor, "detect", "PhysicalDisturbanceAssessor"))
    assert "self.spatial.detect(sensor_result)" in detect and 'sensor_result["normalized_output"]' in detect
    saturation = read("src/ahds/module4_anomaly_detection/saturation_detector.py")
    assert mapping_keys(function(saturation, "detect", "SaturationAnomalyDetector")) == {"saturated"}


def test_evaluation_oracles_are_captured_after_the_controller_command():
    source = read("experiments/module5/robustness_harness.py")
    command = source.index("command = self.command(")
    reference = source.index("reference = self.capture_role(", command)
    counterfactual = source.index("counterfactual = self.capture_role(", command)
    assert command < reference < counterfactual
    assert "data.event_active" in source and "data.disturbance_active" in source


def test_trusted_startup_and_noise_scope_are_explicitly_separated():
    base = json.loads(read("docs/module5/five_strategy_fairness_contract.json"))
    init = base["controller_information_boundary"]["S4_initialization"]
    assert init["trusted_clean_startup"] is True
    assert init["sensor_noise_enabled"] is False
    scoped = json.loads(read("docs/research/apsv-01/APSV-01D-01_STARTUP_REFERENCE_CONTRACT.json"))
    assert scoped["startup_capture"]["noise_policy"] == "scenario_spec.noise_enabled"
    assert scoped["startup_capture"]["all_archived_trials_noise_enabled"] is True
    assert scoped["startup_capture"]["archived_trial_count"] == 9
    trust = scoped["trusted_startup_precondition"]
    assert trust["required"] is True
    assert trust["controller_self_verifies_scene_benignity"] is False
    assert trust["temporal_stability_check_implemented"] is False
    harness = read("experiments/module5/robustness_harness.py")
    assert re.search(
        r'self\\.noise_enabled\\s*=\\s*bool\\s*\\(\\s*spec\\["noise_enabled"\\]\\s*\\)',
        harness,
    )
    assert "add_noise=self.noise_enabled" in harness
    trial_ids = [f"{scenario}_seed_{seed}" for scenario in ("R17", "R18", "R20") for seed in (42, 123, 2026)]
    for trial_id in trial_ids:
        trial = json.loads(read(f"results/module5/multi_scenario_robustness/trials/{trial_id}.json"))
        assert trial["scenario_spec"]["noise_enabled"] is True
