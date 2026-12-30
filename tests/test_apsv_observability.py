import sys
from pathlib import Path

import pytest
import torch

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from ahds.module2_sensor.sensor_simulator import SensorConfig
from ahds.module4_anomaly_detection.observability_analyzer import (
    PixelObservabilityAnalyzer,
    RECOVERABLE,
    RELIABLE,
    UNOBSERVABLE,
)


def test_grid_matches_existing_m3_exposure_and_gain_bounds():
    analyzer = PixelObservabilityAnalyzer()
    configs = analyzer.build_config_grid()
    assert len(configs) == 40
    assert min(c.exposure_ms for c in configs) == 1.0
    assert max(c.exposure_ms for c in configs) == 30.0
    assert min(c.gain for c in configs) == 1.0
    assert max(c.gain for c in configs) == 3.0


def test_midtone_is_reliable_reachable_but_very_dark_scene_is_not_observable():
    analyzer = PixelObservabilityAnalyzer()
    configs = analyzer.build_config_grid()
    midtone = torch.full((3, 32, 32), 0.25)
    dark = torch.full((3, 32, 32), 1e-5)
    midtone_result = analyzer.analyze_grid(midtone, configs)
    dark_result = analyzer.analyze_grid(dark, configs)
    assert midtone_result["reachable_summary"]["reliable_reachable_fraction"] == 1.0
    assert dark_result["reachable_summary"]["unobservable_across_grid_fraction"] == 1.0


def test_bright_scene_can_be_observable_at_low_exposure_but_clips_at_high_gain_exposure():
    analyzer = PixelObservabilityAnalyzer()
    base = SensorConfig()
    low = SensorConfig(exposure_ms=1.0, gain=1.0)
    high = SensorConfig(exposure_ms=30.0, gain=3.0)
    scene = torch.full((3, 32, 32), 50.0)
    low_result = analyzer.evaluate_config(scene, low)
    high_result = analyzer.evaluate_config(scene, high)
    assert low_result["summary"]["reliable_fraction"] == 1.0
    assert high_result["summary"]["unobservable_fraction"] == 1.0
    assert high_result["summary"]["mean_clip_probability"] > low_result["summary"]["mean_clip_probability"]


def test_gain_reduces_quantization_step_but_increases_clipping_risk():
    analyzer = PixelObservabilityAnalyzer()
    scene = torch.full((3, 8, 8), 35.0)
    gain1 = analyzer.evaluate_config(scene, SensorConfig(exposure_ms=1.0, gain=1.0))
    gain3 = analyzer.evaluate_config(scene, SensorConfig(exposure_ms=1.0, gain=3.0))
    assert gain3["effective_clip_threshold_electrons"] < gain1["effective_clip_threshold_electrons"]
    assert gain3["summary"]["p95_clip_probability"] > gain1["summary"]["p95_clip_probability"]
    assert gain3["summary"]["p95_relative_quantization_sigma"] < gain1["summary"]["p95_relative_quantization_sigma"]


def test_mixed_scene_reachability_is_per_pixel_not_one_global_label():
    analyzer = PixelObservabilityAnalyzer()
    configs = analyzer.build_config_grid()
    scene = torch.full((3, 32, 32), 0.25)
    scene[:, :, :16] = 1e-5
    result = analyzer.analyze_grid(scene, configs)
    reachable = result["reachable_class_map"]
    assert torch.all(reachable[:, :16] == UNOBSERVABLE)
    assert torch.all(reachable[:, 16:] == RELIABLE)
    assert result["reachable_summary"]["unobservable_across_grid_fraction"] == 0.5
    assert result["reachable_summary"]["reliable_reachable_fraction"] == 0.5


def test_out_of_range_and_duplicate_configurations_are_rejected():
    analyzer = PixelObservabilityAnalyzer()
    scene = torch.ones((3, 8, 8), dtype=torch.float32)
    with pytest.raises(ValueError, match="permitted M3 range"):
        analyzer.evaluate_config(scene, SensorConfig(exposure_ms=0.5, gain=1.0))
    with pytest.raises(ValueError, match="permitted M3 range"):
        analyzer.evaluate_config(scene, SensorConfig(exposure_ms=10.0, gain=3.1))
    with pytest.raises(ValueError, match="Duplicate"):
        analyzer.analyze_grid(scene, [SensorConfig(exposure_ms=10, gain=1), SensorConfig(exposure_ms=10, gain=1)])


def test_invalid_scene_inputs_are_rejected():
    analyzer = PixelObservabilityAnalyzer()
    config = SensorConfig(exposure_ms=10.0, gain=1.0)
    with pytest.raises(ValueError, match="nonnegative"):
        analyzer.evaluate_config(torch.full((3, 8, 8), -1.0), config)
    bad = torch.ones((3, 8, 8))
    bad[0, 0, 0] = float("nan")
    with pytest.raises(ValueError, match="finite"):
        analyzer.evaluate_config(bad, config)


def test_private_result_archives_are_deterministic_and_round_trip(tmp_path):
    import gzip
    import numpy as np
    from ahds.module4_anomaly_detection.observability_analyzer import RELIABLE
    from experiments.apsv_01.run_observability_sweep import (
        _write_deterministic_npz,
        _write_gzip_csv,
    )

    arrays = {
        "case_a__config_classes": np.full((2, 8, 8), RELIABLE, dtype=np.uint8),
        "case_a__reachable_class": np.full((8, 8), RELIABLE, dtype=np.uint8),
    }
    first = tmp_path / "first.npz"
    second = tmp_path / "second.npz"
    _write_deterministic_npz(first, arrays)
    _write_deterministic_npz(second, arrays)
    assert first.read_bytes() == second.read_bytes()
    with np.load(first, allow_pickle=False) as archive:
        assert np.array_equal(archive["case_a__config_classes"], arrays["case_a__config_classes"])
        assert np.array_equal(archive["case_a__reachable_class"], arrays["case_a__reachable_class"])

    rows = [{"frame": 1, "fraction": 0.5}, {"frame": 2, "fraction": 0.75}]
    csv_a = tmp_path / "first.csv.gz"
    csv_b = tmp_path / "second.csv.gz"
    _write_gzip_csv(csv_a, rows)
    _write_gzip_csv(csv_b, rows)
    assert csv_a.read_bytes() == csv_b.read_bytes()
    with gzip.open(csv_a, "rt", encoding="utf-8") as handle:
        assert handle.read().splitlines() == ["frame,fraction", "1,0.5", "2,0.75"]


def test_monte_carlo_validation_records_fixed_seeds():
    from experiments.apsv_01.run_observability_sweep import run_monte_carlo_validation

    rows = run_monte_carlo_validation(samples=20000)
    seeds = [row["seed"] for row in rows]
    assert len(rows) == 15
    assert len(set(seeds)) == 15
