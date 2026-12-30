import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ahds.module2_sensor.sensor_simulator import SensorConfig, simulate_sensor
from ahds.module4_anomaly_detection.aba_probe_analyzer import AbaProbeAnalyzer
from ahds.module4_anomaly_detection.probe_consistency_detector import ProbeConsistencyDetector
from experiments.apsv_01.run_aba_confounder_study import build_scenario_captures, run_one


A_CONFIG = SensorConfig(exposure_ms=10.0, gain=1.0, read_noise_electrons=3.0)
B_CONFIG = SensorConfig(exposure_ms=8.0, gain=1.0, read_noise_electrons=3.0)


def capture_triplet(name, seed=11, size=64):
    scenes = build_scenario_captures(name, size=size, temporal_samples=24)
    return (
        simulate_sensor(scenes["a_before"], A_CONFIG, add_noise=True, seed=seed * 3),
        simulate_sensor(scenes["probe"], B_CONFIG, add_noise=True, seed=seed * 3 + 1),
        simulate_sensor(scenes["a_after"], A_CONFIG, add_noise=True, seed=seed * 3 + 2),
    )


def test_static_scene_is_consistent_under_a_b_a_bracketing():
    captures = build_scenario_captures("static_clean", size=64)
    result = run_one(captures, seed=17)
    assert result["aba_status"] == "CONSISTENT"
    assert result["reference_drift_fraction"] < 0.02


def test_linear_global_drift_is_absorbed_by_temporal_interpolation():
    captures = build_scenario_captures("gradual_global_drift", size=64)
    result = run_one(captures, seed=19)
    assert result["a1_b_status"] == "INCONSISTENT"
    assert result["a2_b_status"] == "INCONSISTENT"
    assert result["aba_status"] == "CONSISTENT"
    assert result["reference_drift_fraction"] > 0.90


def test_linear_localized_flicker_is_absorbed_at_the_probe_time():
    captures = build_scenario_captures("gradual_localized_flicker", size=64)
    result = run_one(captures, seed=23)
    assert result["aba_status"] == "CONSISTENT"
    assert result["reference_drift_fraction"] > 0.0


def test_global_flicker_peak_at_probe_remains_a_confounder():
    captures = build_scenario_captures("global_flicker_peak_at_probe", size=64)
    result = run_one(captures, seed=29)
    assert result["aba_status"] == "INCONSISTENT"
    assert result["aba_violation_fraction"] > 0.02


def test_localized_flicker_and_transient_pulse_are_model_mismatches_not_attack_labels():
    for name in ("localized_flicker_peak_at_probe", "transient_localized_pulse"):
        result = run_one(build_scenario_captures(name, size=64), seed=31)
        assert result["aba_status"] == "INCONSISTENT"


def test_object_and_camera_motion_are_not_mistaken_for_attack_attribution():
    for name in ("object_motion", "camera_motion"):
        result = run_one(build_scenario_captures(name, size=64), seed=37)
        assert result["aba_status"] == "INCONSISTENT"


def test_static_texture_and_steady_localized_source_remain_consistent():
    for name in ("static_texture", "steady_localized_source"):
        result = run_one(build_scenario_captures(name, size=64), seed=41)
        assert result["aba_status"] == "CONSISTENT"


def test_clipped_highlight_is_excluded_but_remaining_pixels_remain_observable():
    captures = build_scenario_captures("clipped_highlight", size=64)
    result = run_one(captures, seed=43)
    assert result["max_saturation_ratio"] > 0.0
    assert result["aba_valid_fraction"] < 1.0
    assert result["aba_status"] == "CONSISTENT"


def test_low_snr_and_fully_saturated_scenes_are_indeterminate():
    for name in ("low_snr", "fully_saturated"):
        result = run_one(build_scenario_captures(name, size=64), seed=47)
        assert result["aba_status"] == "INDETERMINATE"


def test_analyzer_uses_observed_adc_measurements_not_latent_simulator_tensors():
    a_before, probe, a_after = capture_triplet("static_clean")
    stripped = []
    for result in (a_before, probe, a_after):
        stripped.append({k: v for k, v in result.items() if k not in {"expected_electrons", "electrons"}})
    analysis = AbaProbeAnalyzer().analyze(*stripped, A_CONFIG, B_CONFIG)
    assert analysis["physical_consistency"] == "CONSISTENT"


def test_interpolation_fraction_must_be_strictly_inside_bracket():
    a_before, probe, a_after = capture_triplet("static_clean")
    with pytest.raises(ValueError, match="interpolation_fraction"):
        AbaProbeAnalyzer().analyze(
            a_before, probe, a_after, A_CONFIG, B_CONFIG, interpolation_fraction=1.0
        )


def test_gain_change_is_rejected():
    a_before, probe, a_after = capture_triplet("static_clean")
    changed = SensorConfig(exposure_ms=8.0, gain=1.2, read_noise_electrons=3.0)
    with pytest.raises(ValueError, match="gain"):
        AbaProbeAnalyzer().analyze(a_before, probe, a_after, A_CONFIG, changed)


def test_a_b_a_frame_shape_mismatch_is_rejected():
    a_before, probe, a_after = capture_triplet("static_clean")
    a_after["normalized_output"] = a_after["normalized_output"][:, :-1, :]
    with pytest.raises(ValueError, match="identical shapes"):
        AbaProbeAnalyzer().analyze(a_before, probe, a_after, A_CONFIG, B_CONFIG)
