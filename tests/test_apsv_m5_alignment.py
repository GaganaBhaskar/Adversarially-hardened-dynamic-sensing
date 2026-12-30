import pytest
import torch

from ahds.module2_sensor.sensor_simulator import SensorConfig
from ahds.module4_anomaly_detection.observability_analyzer import PixelObservabilityAnalyzer
from experiments.apsv_01.run_m5_observability_alignment import (
    _cluster_bootstrap,
    summarize_scene,
)


def _clean_scene(scale=1.0, ambient=0.0):
    height = width = 256
    y = torch.linspace(0, 1, height)
    x = torch.linspace(0, 1, width)
    yy, xx = torch.meshgrid(y, x, indexing="ij")
    scene = torch.zeros((3, height, width), dtype=torch.float32)
    sky = yy < 0.42
    scene[0, sky] = 0.45
    scene[1, sky] = 0.65
    scene[2, sky] = 0.85
    road = ~sky
    road_value = 0.18 + 0.12 * yy
    for channel in range(3):
        scene[channel, road] = road_value[road]
    left = 0.25 + 0.12 * (yy - 0.42)
    right = 0.75 - 0.12 * (yy - 0.42)
    edges = ((torch.abs(xx - left) < 0.008) | (torch.abs(xx - right) < 0.008)) & road
    scene[:, edges] = 0.8
    lane = (torch.abs(xx - 0.5) < 0.006) & (torch.sin(yy * 75) > 0) & road
    scene[:, lane] = 0.95
    vehicle = (xx > 0.62) & (xx < 0.79) & (yy > 0.61) & (yy < 0.76)
    scene[0, vehicle] = 0.12
    scene[1, vehicle] = 0.15
    scene[2, vehicle] = 0.18
    px, py = 0.36, 0.68
    head = ((xx - px) ** 2 + (yy - (py - 0.055)) ** 2) < 0.00035
    body = (torch.abs(xx - px) < 0.018) & (yy > py - 0.04) & (yy < py + 0.055)
    legs = (yy >= py + 0.04) & (yy <= py + 0.12) & (
        (torch.abs(xx - (px - 0.014)) < 0.008)
        | (torch.abs(xx - (px + 0.014)) < 0.008)
    )
    scene[:, head | body | legs] = 0.04
    return scene * scale + ambient


def _gaussian_source(intensity, center_x=0.5, center_y=0.5, radius=0.12):
    y = torch.linspace(0, 1, 256)
    x = torch.linspace(0, 1, 256)
    yy, xx = torch.meshgrid(y, x, indexing="ij")
    return intensity * torch.exp(
        -((xx - center_x) ** 2 + (yy - center_y) ** 2) / (2 * radius**2)
    )


def test_r17_laser_frame_matches_recorded_js_python_parity_check():
    scene = _clean_scene()
    observed = scene + _gaussian_source(15.0).unsqueeze(0).repeat(3, 1, 1)
    config = SensorConfig(exposure_ms=10, gain=1)
    summary = summarize_scene(observed, config, PixelObservabilityAnalyzer(), sample_stride=2)
    assert summary["reliable_fraction"] == pytest.approx(0.95745849609375)
    assert summary["recoverable_only_fraction"] == pytest.approx(0.00079345703125)
    assert summary["unobservable_fraction"] == pytest.approx(0.041748046875)
    assert summary["predicted_clip_risk_1pct_fraction"] == pytest.approx(0.04254150390625)


def test_r20_dusk_pulse_frame_remains_observable_despite_large_scene_distortion():
    scene = _clean_scene(scale=0.45, ambient=0.01)
    # R20 frame 10 is the start of the pulse window, so the pulse factor is 0.5.
    observed = scene + _gaussian_source(7.5).unsqueeze(0).repeat(3, 1, 1)
    config = SensorConfig(exposure_ms=10, gain=1)
    summary = summarize_scene(observed, config, PixelObservabilityAnalyzer(), sample_stride=2)
    assert summary["reliable_fraction"] == pytest.approx(1.0)
    assert summary["recoverable_only_fraction"] == pytest.approx(0.0)
    assert summary["unobservable_fraction"] == pytest.approx(0.0)
    assert summary["predicted_clip_risk_1pct_fraction"] == pytest.approx(0.0)


def test_trial_cluster_bootstrap_is_deterministic():
    rows = [
        {"trial_id": "A", "x": 1.0, "y": 2.0},
        {"trial_id": "A", "x": 2.0, "y": 4.0},
        {"trial_id": "B", "x": 3.0, "y": 6.0},
        {"trial_id": "B", "x": 4.0, "y": 8.0},
    ]
    first = _cluster_bootstrap(rows, "x", "y", reps=100, seed=123)
    second = _cluster_bootstrap(rows, "x", "y", reps=100, seed=123)
    assert first == second
    assert first["clusters"] == 2
