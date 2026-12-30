"""Static regression tests for the APSV/M5 controller information boundary.

These tests inspect the complete AHDS checkout; they intentionally avoid
importing or executing the M5 controller and do not modify the frozen M5 path.
"""

from __future__ import annotations

import ast
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]

REQUIRED_SOURCE_FILES = (
    "docs/module5/five_strategy_fairness_contract.json",
    "experiments/module5/five_strategy_closed_loop.py",
    "experiments/module5/robustness_harness.py",
    "experiments/apsv_01/apsv_robustness_harness.py",
    "src/ahds/module4_anomaly_detection/disturbance_assessor.py",
    "src/ahds/module4_anomaly_detection/disturbance_state_tracker.py",
    "src/ahds/module4_anomaly_detection/saturation_detector.py",
    "src/ahds/module4_anomaly_detection/online_observability_estimator.py",
    "src/ahds/module5_defense/disturbance_aware_defense.py",
    "src/ahds/module5_defense/exposure_aware_observation.py",
)

if not all((ROOT / path).is_file() for path in REQUIRED_SOURCE_FILES):
    pytestmark = pytest.mark.skip(reason="Complete AHDS repository checkout required for static boundary audit.")


def _read(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def _function(source: str, name: str, class_name: str | None = None) -> ast.FunctionDef:
    tree = ast.parse(source)
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and (class_name is None or node.name == class_name):
            for member in node.body:
                if isinstance(member, (ast.FunctionDef, ast.AsyncFunctionDef)) and member.name == name:
                    return member
        if class_name is None and isinstance(node, ast.FunctionDef) and node.name == name:
            return node
    raise AssertionError(f"Function {class_name or '<module>'}.{name} not found.")


def _sensor_result_keys(function: ast.FunctionDef, mapping_names=("sensor_result",)) -> set[str]:
    keys = set()
    for node in ast.walk(function):
        if (
            isinstance(node, ast.Subscript)
            and isinstance(node.value, ast.Name)
            and node.value.id in mapping_names
            and isinstance(node.slice, ast.Constant)
            and isinstance(node.slice.value, str)
        ):
            keys.add(node.slice.value)
    return keys


def test_contract_separates_permitted_sensor_fields_from_evaluation_oracles():
    contract = json.loads(_read("docs/module5/five_strategy_fairness_contract.json"))
    boundary = contract["controller_information_boundary"]
    assert set(boundary["permitted_sensor_fields"]) == {
        "normalized_output", "saturated", "adc_clipped"
    }
    assert boundary["ground_truth_feedback_allowed"] is False
    assert {
        "clean_optical_scene", "actual_optical_scene", "attack_map",
        "attack_active", "phase_label", "reference_result_R",
        "counterfactual_result_C", "expected_electrons", "electrons",
    } <= set(boundary["evaluation_only_information"])


def test_controller_view_projects_exactly_the_contract_permitted_fields():
    source = _read("experiments/module5/five_strategy_closed_loop.py")
    function = _function(source, "controller_view", "FiveStrategyHarness")
    body = ast.get_source_segment(source, function)
    assert "for name in sorted(self.permitted_fields)" in body
    assert "result[name]" in body
    assert "assert set(view) == self.permitted_fields" in body


def test_s4_command_receives_only_view_config_assessment_and_tracker_state():
    source = _read("experiments/module5/five_strategy_closed_loop.py")
    function = _function(source, "command", "FiveStrategyHarness")
    calls = [
        node for node in ast.walk(function)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "update"
        and node.args
        and isinstance(node.args[0], ast.Name)
        and node.args[0].id == "view"
    ]
    assert len(calls) == 1
    assert [ast.unparse(arg) for arg in calls[0].args] == [
        "view", "replace(config)", "assessment", "tracker_state"
    ]
    assert not calls[0].keywords


def test_m5_controller_update_has_no_direct_oracle_inputs():
    source = _read("src/ahds/module5_defense/disturbance_aware_defense.py")
    function = _function(source, "update", "DisturbanceAwareDefenseController")
    names = {node.id for node in ast.walk(function) if isinstance(node, ast.Name)}
    forbidden = {
        "clean_scene", "actual_scene", "attack_map", "attack_active",
        "event_active", "phase_label", "expected_electrons", "electrons",
        "counterfactual", "reference_result", "reference_mae",
    }
    assert names.isdisjoint(forbidden)
    assert "sensor_result" in names and "sensor_config" in names
    assert "assessment" in names and "tracker_state" in names


def test_m5_observation_estimator_reads_only_permitted_sensor_result_keys():
    source = _read("src/ahds/module5_defense/exposure_aware_observation.py")
    function = _function(source, "estimate", "ExposureAwareObservationEstimator")
    assert _sensor_result_keys(function) == {
        "normalized_output", "saturated", "adc_clipped"
    }


def test_online_apsv_estimator_reads_only_permitted_sensor_result_keys():
    source = _read("src/ahds/module4_anomaly_detection/online_observability_estimator.py")
    measurement = _function(source, "_measurement", "OnlineObservabilityEstimator")
    invalid_mask = _function(source, "_invalid_mask", "OnlineObservabilityEstimator")
    estimate = _function(source, "estimate", "OnlineObservabilityEstimator")
    assert _sensor_result_keys(measurement, mapping_names=("result",)) == {"normalized_output"}
    invalid_source = ast.get_source_segment(source, invalid_mask)
    assert 'for key in ("saturated", "adc_clipped")' in invalid_source
    estimate_source = ast.get_source_segment(source, estimate)
    assert "self._measurement(sensor_result)" in estimate_source
    assert "self._invalid_mask(sensor_result, frame)" in estimate_source


def test_m4_assessor_and_tracker_consume_sensor_derived_evidence_only():
    assessor_source = _read("src/ahds/module4_anomaly_detection/disturbance_assessor.py")
    detect = _function(assessor_source, "detect", "PhysicalDisturbanceAssessor")
    detect_source = ast.get_source_segment(assessor_source, detect)
    assert 'self.spatial.detect(sensor_result)' in detect_source
    assert 'sensor_result["normalized_output"]' in detect_source

    saturation_source = _read("src/ahds/module4_anomaly_detection/saturation_detector.py")
    saturation_detect = _function(saturation_source, "detect", "SaturationAnomalyDetector")
    assert _sensor_result_keys(saturation_detect) == {"saturated"}

    tracker_source = _read("src/ahds/module4_anomaly_detection/disturbance_state_tracker.py")
    tracker_update = _function(tracker_source, "update", "DisturbanceStateTracker")
    tracker_names = {node.id for node in ast.walk(tracker_update) if isinstance(node, ast.Name)}
    assert tracker_names.isdisjoint({"attack_map", "attack_active", "event_active", "clean_scene"})


def test_m5_evaluation_counterfactual_is_captured_after_controller_command():
    source = _read("experiments/module5/robustness_harness.py")
    command = source.index("command = self.command(")
    reference = source.index('reference = self.capture_role(', command)
    counterfactual = source.index('counterfactual = self.capture_role(', command)
    assert command < reference < counterfactual
    assert "data.event_active" in source and "data.disturbance_active" in source


def test_apsv_a0_delegates_to_frozen_s4_and_a1_a3_remain_locked():
    source = _read("experiments/apsv_01/apsv_robustness_harness.py")
    tree = ast.parse(source)
    cls = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == "APSVRobustnessHarness")
    assignments = {
        node.targets[0].id: ast.literal_eval(node.value)
        for node in cls.body
        if isinstance(node, ast.Assign)
        and len(node.targets) == 1
        and isinstance(node.targets[0], ast.Name)
    }
    assert assignments["ARM_TO_M5_STRATEGY"] == {"A0": "S4"}
    assert assignments["PENDING_ARMS"] == ("A1", "A2", "A3")
    run_arm = next(node for node in cls.body if isinstance(node, ast.FunctionDef) and node.name == "run_arm")
    assert any(
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and isinstance(node.func.value, ast.Call)
        and isinstance(node.func.value.func, ast.Name)
        and node.func.value.func.id == "super"
        and node.func.attr == "run_robust_strategy"
        for node in ast.walk(run_arm)
    )


def test_m5_controller_does_not_import_the_unintegrated_apsv_estimator():
    source = _read("src/ahds/module5_defense/disturbance_aware_defense.py")
    assert "online_observability_estimator" not in source
    assert "OnlineObservabilityEstimator" not in source
