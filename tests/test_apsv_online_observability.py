import math

import pytest
import torch

from ahds.module2_sensor.sensor_simulator import SensorConfig, simulate_sensor
from ahds.module4_anomaly_detection.online_observability_estimator import (
    ONLINE_INDETERMINATE,
    ONLINE_RELIABLE,
    ONLINE_UNOBSERVABLE,
    OnlineObservabilityEstimator,
    OnlineObservabilityThresholds,
)


def _result(value=0.2, height=16, width=16):
    frame = torch.full((3, height, width), float(value), dtype=torch.float32)
    return {
        "normalized_output": frame,
        "saturated": torch.zeros_like(frame, dtype=torch.bool),
        "adc_clipped": torch.zeros_like(frame, dtype=torch.bool),
    }


def test_bright_clean_observation_is_reliably_observable():
    estimator = OnlineObservabilityEstimator()
    result = estimator.estimate(_result(0.2), SensorConfig(), include_maps=True)
    summary = result["summary"]
    assert summary["valid_fraction"] == 1.0
    assert summary["reliable_fraction"] == 1.0
    assert summary["recoverable_only_fraction"] == 0.0
    assert summary["unobservable_fraction"] == 0.0
    assert summary["indeterminate_fraction"] == 0.0
    assert torch.all(result["class_map"] == ONLINE_RELIABLE)
    assert math.isfinite(summary["mean_snr"])
    assert summary["thresholds_calibrated"] is False


def test_clipped_or_top_code_pixels_are_indeterminate_not_imputed():
    result = _result(0.2)
    result["normalized_output"][:, 0, 0] = 1.0
    result["adc_clipped"][:, 1, 1] = True
    estimator = OnlineObservabilityEstimator()
    output = estimator.estimate(result, SensorConfig(), include_maps=True)
    classes = output["class_map"]
    assert classes[0, 0].item() == ONLINE_INDETERMINATE
    assert classes[1, 1].item() == ONLINE_INDETERMINATE
    assert output["summary"]["indeterminate_fraction"] == pytest.approx(2 / 256)
    assert output["summary"]["valid_fraction"] == pytest.approx(254 / 256)
    assert torch.isnan(output["snr_map"][0, 0])


def test_below_signal_floor_pixels_are_indeterminate():
    result = _result(0.0001)
    estimator = OnlineObservabilityEstimator()
    output = estimator.estimate(result, SensorConfig(), include_maps=True)
    assert torch.all(output["class_map"] == ONLINE_INDETERMINATE)
    assert output["summary"]["valid_fraction"] == 0.0
    assert output["summary"]["mean_snr"] is None
    assert output["summary"]["predicted_clip_risk_1pct_fraction"] is None


def test_measurable_but_low_quality_pixels_are_unobservable():
    thresholds = OnlineObservabilityThresholds(
        reliable_min_snr=1000.0,
        recoverable_min_snr=900.0,
        reliable_max_clip_probability=0.01,
        recoverable_max_clip_probability=0.05,
        reliable_max_relative_quantization_sigma=0.10,
        recoverable_max_relative_quantization_sigma=0.25,
    )
    estimator = OnlineObservabilityEstimator(thresholds)
    output = estimator.estimate(_result(0.2), SensorConfig(), include_maps=True)
    assert torch.all(output["class_map"] == ONLINE_UNOBSERVABLE)
    assert output["summary"]["valid_fraction"] == 1.0
    assert output["summary"]["unobservable_fraction_of_valid"] == 1.0


def test_estimator_reads_only_permitted_observation_fields():
    class GuardedDict(dict):
        forbidden = {"expected_electrons", "electrons", "clean_scene", "benign_scene", "counterfactual"}

        def __getitem__(self, key):
            if key in self.forbidden:
                raise AssertionError(f"forbidden field accessed: {key}")
            return super().__getitem__(key)

    result = GuardedDict(_result(0.2))
    result.update({key: object() for key in GuardedDict.forbidden})
    output = OnlineObservabilityEstimator().estimate(result, SensorConfig())
    assert output["summary"]["valid_fraction"] == 1.0


def test_real_sensor_output_runs_without_latent_tensor_access():
    config = SensorConfig(exposure_ms=10.0, gain=1.0)
    scene = torch.full((3, 16, 16), 0.2, dtype=torch.float32)
    sensor_result = simulate_sensor(scene, config, add_noise=True, seed=123)
    permitted = {
        "normalized_output": sensor_result["normalized_output"],
        "saturated": sensor_result["saturated"],
        "adc_clipped": sensor_result["adc_clipped"],
    }
    output = OnlineObservabilityEstimator().estimate(permitted, config, include_maps=True)
    assert output["summary"]["pixel_count"] == 256
    assert 0.0 <= output["summary"]["valid_fraction"] <= 1.0
    assert torch.isfinite(output["class_map"].float()).all()


def test_invalid_measurement_and_thresholds_are_rejected():
    result = _result(0.2)
    result["normalized_output"][0, 0, 0] = float("nan")
    with pytest.raises(ValueError, match="finite"):
        OnlineObservabilityEstimator().estimate(result, SensorConfig())

    with pytest.raises(ValueError, match="SNR thresholds"):
        OnlineObservabilityThresholds(reliable_min_snr=2.0, recoverable_min_snr=3.0).validate()


def test_gain_and_exposure_are_reported_from_applied_config():
    config = SensorConfig(exposure_ms=8.0, gain=1.5)
    summary = OnlineObservabilityEstimator().estimate(_result(0.2), config)["summary"]
    assert summary["applied_exposure_ms"] == 8.0
    assert summary["applied_gain"] == 1.5


def test_radiance_proxy_uses_applied_exposure_gain_and_conversion():
    estimator = OnlineObservabilityEstimator()
    observation = _result(0.2)
    ten_ms = estimator.estimate(
        observation,
        SensorConfig(exposure_ms=10.0, gain=1.0, electrons_per_unit_ms=100.0),
    )["summary"]
    twenty_ms = estimator.estimate(
        observation,
        SensorConfig(exposure_ms=20.0, gain=1.0, electrons_per_unit_ms=100.0),
    )["summary"]
    assert ten_ms["mean_radiance_proxy"] == pytest.approx(2.0)
    assert twenty_ms["mean_radiance_proxy"] == pytest.approx(1.0)
    assert ten_ms["snr_deficit_fraction"] == 0.0
    assert ten_ms["mean_snr_deficit"] == 0.0


def test_missing_clipping_flags_are_rejected():
    result = {"normalized_output": _result(0.2)["normalized_output"]}
    with pytest.raises(ValueError, match="saturated"):
        OnlineObservabilityEstimator().estimate(result, SensorConfig())


def test_full_well_saturation_is_indeterminate_even_below_adc_top_code():
    config = SensorConfig(exposure_ms=10.0, gain=0.5)
    scene = torch.full((3, 8, 8), 20.0, dtype=torch.float32)
    sensor_result = simulate_sensor(scene, config, add_noise=False)
    assert sensor_result["saturated"].all()
    assert not sensor_result["adc_clipped"].any()
    assert torch.all(sensor_result["normalized_output"] < 1.0)
    permitted = {
        "normalized_output": sensor_result["normalized_output"],
        "saturated": sensor_result["saturated"],
        "adc_clipped": sensor_result["adc_clipped"],
    }
    output = OnlineObservabilityEstimator().estimate(permitted, config, include_maps=True)
    assert torch.all(output["class_map"] == ONLINE_INDETERMINATE)
    assert output["summary"]["valid_fraction"] == 0.0



def test_radiance_proxy_is_invariant_for_same_scene_across_sensor_settings():
    estimator = OnlineObservabilityEstimator()
    scene = torch.full((3, 16, 16), 2.0, dtype=torch.float32)
    configs = [
        SensorConfig(exposure_ms=10.0, gain=1.0, electrons_per_unit_ms=100.0),
        SensorConfig(exposure_ms=20.0, gain=2.0, electrons_per_unit_ms=100.0),
        SensorConfig(exposure_ms=10.0, gain=1.0, electrons_per_unit_ms=200.0),
    ]
    estimates = []
    for config in configs:
        result = simulate_sensor(scene, config, add_noise=False)
        permitted = {
            "normalized_output": result["normalized_output"],
            "saturated": result["saturated"],
            "adc_clipped": result["adc_clipped"],
        }
        estimates.append(estimator.estimate(permitted, config)["summary"]["mean_radiance_proxy"])
    assert estimates == pytest.approx([2.0, 2.0, 2.0], abs=1e-3)
