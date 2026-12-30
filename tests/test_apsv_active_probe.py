import pytest
import torch

from ahds.module2_sensor.sensor_simulator import SensorConfig, simulate_sensor
from ahds.module3_dynamic_sensing.active_probe import (
    ActiveProbeConfig,
    ActiveProbeController,
)
from ahds.module4_anomaly_detection.probe_consistency_detector import (
    ProbeConsistencyConfig,
    ProbeConsistencyDetector,
)


def capture(scene, config, *, noise=False, seed=None):
    return simulate_sensor(scene, config, add_noise=noise, seed=seed)


def test_probe_reduces_exposure_and_holds_gain_and_other_sensor_parameters():
    base = SensorConfig(exposure_ms=10.0, gain=1.7, adc_bits=12)
    plan = ActiveProbeController().plan_probe(base)
    assert plan.probe_config.exposure_ms == pytest.approx(8.0)
    assert plan.probe_config.gain == base.gain
    assert plan.probe_config.adc_bits == base.adc_bits
    assert plan.exposure_ratio == pytest.approx(0.8)
    assert ActiveProbeController.restore_config(plan) == base


def test_probe_rejects_insufficient_exposure_headroom():
    base = SensorConfig(exposure_ms=0.105)
    controller = ActiveProbeController(
        ActiveProbeConfig(min_exposure_ms=0.1, min_relative_step=0.05)
    )
    with pytest.raises(ValueError, match="headroom"):
        controller.plan_probe(base)


def test_static_scene_is_consistent_without_noise():
    scene = torch.full((3, 64, 64), 0.35)
    base = SensorConfig(exposure_ms=10.0)
    plan = ActiveProbeController().plan_probe(base)
    ref = capture(scene, base)
    probe = capture(scene, plan.probe_config)
    result = ProbeConsistencyDetector().detect(
        ref, probe, base, plan.probe_config
    )
    assert result["physical_consistency"] == "CONSISTENT"
    assert result["valid_pixel_count"] == 64 * 64
    assert result["violation_fraction"] == 0.0


def test_steady_localized_illumination_is_not_misclassified_as_inconsistent():
    scene = torch.full((3, 64, 64), 0.25)
    yy, xx = torch.meshgrid(torch.arange(64), torch.arange(64), indexing="ij")
    light = torch.exp(-((xx - 32) ** 2 + (yy - 32) ** 2).float() / (2 * 7.0 ** 2))
    steady_bright_scene = scene + 1.5 * light.unsqueeze(0)
    base = SensorConfig(exposure_ms=10.0)
    plan = ActiveProbeController().plan_probe(base)
    ref = capture(steady_bright_scene, base)
    probe = capture(steady_bright_scene, plan.probe_config)
    result = ProbeConsistencyDetector().detect(
        ref, probe, base, plan.probe_config
    )
    assert result["physical_consistency"] == "CONSISTENT"


def test_time_modulated_local_illumination_is_inconsistent():
    scene = torch.full((3, 64, 64), 0.25)
    yy, xx = torch.meshgrid(torch.arange(64), torch.arange(64), indexing="ij")
    profile = torch.exp(-((xx - 32) ** 2 + (yy - 32) ** 2).float() / (2 * 6.0 ** 2))
    reference_scene = scene + 0.5 * profile.unsqueeze(0)
    probe_scene = scene + 1.5 * profile.unsqueeze(0)
    base = SensorConfig(exposure_ms=10.0)
    plan = ActiveProbeController().plan_probe(base)
    ref = capture(reference_scene, base)
    probe = capture(probe_scene, plan.probe_config)
    result = ProbeConsistencyDetector().detect(
        ref, probe, base, plan.probe_config
    )
    assert result["physical_consistency"] == "INCONSISTENT"
    assert result["violation_fraction"] > 0.02
    assert "attack_detected" not in result


def test_noise_only_static_scene_remains_consistent():
    scene = torch.full((3, 64, 64), 0.5)
    base = SensorConfig(exposure_ms=10.0, read_noise_electrons=3.0)
    plan = ActiveProbeController().plan_probe(base)
    ref = capture(scene, base, noise=True, seed=1001)
    probe = capture(scene, plan.probe_config, noise=True, seed=1002)
    result = ProbeConsistencyDetector().detect(
        ref, probe, base, plan.probe_config
    )
    assert result["physical_consistency"] == "CONSISTENT"
    assert result["violation_fraction"] <= 0.02


def test_saturated_measurements_are_indeterminate():
    scene = torch.full((3, 64, 64), 100.0)
    base = SensorConfig(exposure_ms=10.0)
    plan = ActiveProbeController().plan_probe(base)
    ref = capture(scene, base)
    probe = capture(scene, plan.probe_config)
    result = ProbeConsistencyDetector().detect(
        ref, probe, base, plan.probe_config
    )
    assert result["physical_consistency"] == "INDETERMINATE"
    assert result["valid_pixel_count"] == 0


def test_read_noise_dominated_measurements_are_indeterminate():
    scene = torch.full((3, 64, 64), 1e-4)
    base = SensorConfig(exposure_ms=10.0, read_noise_electrons=3.0)
    plan = ActiveProbeController().plan_probe(base)
    ref = capture(scene, base)
    probe = capture(scene, plan.probe_config)
    result = ProbeConsistencyDetector().detect(
        ref, probe, base, plan.probe_config
    )
    assert result["physical_consistency"] == "INDETERMINATE"
    assert result["valid_pixel_count"] == 0


def test_scene_flicker_is_reported_as_model_mismatch_not_attack():
    base_scene = torch.full((3, 64, 64), 0.25)
    changed_scene = base_scene * 1.50
    base = SensorConfig(exposure_ms=10.0)
    plan = ActiveProbeController().plan_probe(base)
    ref = capture(base_scene, base)
    probe = capture(changed_scene, plan.probe_config)
    result = ProbeConsistencyDetector().detect(
        ref, probe, base, plan.probe_config
    )
    assert result["physical_consistency"] == "INCONSISTENT"
    assert "attack_detected" not in result


def test_roi_mask_limits_consistency_analysis():
    scene = torch.full((3, 64, 64), 0.25)
    base = SensorConfig(exposure_ms=10.0)
    plan = ActiveProbeController().plan_probe(base)
    ref = capture(scene, base)
    probe = capture(scene, plan.probe_config)
    roi = torch.zeros((64, 64), dtype=torch.bool)
    roi[16:48, 16:48] = True
    result = ProbeConsistencyDetector().detect(
        ref, probe, base, plan.probe_config, roi_mask=roi
    )
    assert result["candidate_pixel_count"] == 32 * 32
    assert result["valid_pixel_count"] == 32 * 32
    assert result["physical_consistency"] == "CONSISTENT"


def test_gain_change_is_rejected_for_exposure_only_probe():
    base = SensorConfig(exposure_ms=10.0, gain=1.0)
    changed = SensorConfig(exposure_ms=8.0, gain=1.2)
    scene = torch.full((3, 32, 32), 0.5)
    with pytest.raises(ValueError, match="gain"):
        ProbeConsistencyDetector().detect(
            capture(scene, base), capture(scene, changed), base, changed
        )


def test_invalid_roi_shape_is_rejected():
    base = SensorConfig(exposure_ms=10.0)
    plan = ActiveProbeController().plan_probe(base)
    scene = torch.full((3, 32, 32), 0.5)
    with pytest.raises(ValueError, match="roi_mask"):
        ProbeConsistencyDetector().detect(
            capture(scene, base), capture(scene, plan.probe_config),
            base, plan.probe_config, roi_mask=torch.ones(32, 31)
        )
