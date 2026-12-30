import sys
from pathlib import Path

import numpy as np
import pytest
import torch

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiments.apsv_01.run_real_raw_proxy_study import (
    bayer_mosaic_to_intensity_proxy,
    evaluate_triplet,
    make_real_proxy_triplet,
)


def test_bayer_mosaic_proxy_is_128_square_monochrome_and_mean_preserving():
    mosaic = np.linspace(0.0, 1.0, 512 * 512, dtype=np.float32).reshape(512, 512)
    proxy = bayer_mosaic_to_intensity_proxy(mosaic)
    assert proxy.shape == (3, 128, 128)
    assert torch.allclose(proxy[0], proxy[1])
    assert torch.allclose(proxy[1], proxy[2])
    assert float(proxy.mean()) == pytest.approx(float(mosaic.mean()), abs=1e-6)


def test_linear_global_drift_triplet_is_interpolated_to_the_probe_scene():
    base = torch.full((3, 128, 128), 0.35)
    a_before, probe, a_after = make_real_proxy_triplet(base, "linear_global_drift")
    assert torch.allclose((a_before + a_after) / 2.0, probe)


def test_stationary_and_steady_source_proxy_scenes_are_consistent():
    base = torch.full((3, 128, 128), 0.35)
    for scenario in ("stationary_real_raw_proxy", "steady_localized_source"):
        result = evaluate_triplet(make_real_proxy_triplet(base, scenario), seed=7001)
        assert result["aba_status"] == "CONSISTENT"


def test_probe_time_flicker_and_transient_pulse_remain_inconsistent():
    base = torch.full((3, 128, 128), 0.35)
    for scenario in ("global_flicker_peak_at_probe", "transient_localized_pulse"):
        result = evaluate_triplet(make_real_proxy_triplet(base, scenario), seed=7002)
        assert result["aba_status"] == "INCONSISTENT"


def test_highlight_clipping_excludes_pixels_but_preserves_observable_remainder():
    values = torch.linspace(0.2, 0.8, 128 * 128).reshape(1, 128, 128).repeat(3, 1, 1)
    result = evaluate_triplet(make_real_proxy_triplet(values, "bright_clipping_stress"), seed=7003)
    assert result["aba_status"] == "CONSISTENT"
    assert result["a_saturation_ratio"] > 0.0
    assert result["aba_valid_fraction"] < 1.0
    assert result["aba_valid_fraction"] > 0.05


def test_unknown_proxy_scenario_is_rejected():
    base = torch.full((3, 128, 128), 0.35)
    with pytest.raises(KeyError, match="Unknown scenario"):
        make_real_proxy_triplet(base, "invented_scenario")
