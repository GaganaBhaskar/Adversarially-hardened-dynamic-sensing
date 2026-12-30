"""Offline per-pixel observability envelopes for the AHDS M2 sensor model.

This module evaluates a supplied M1 intensity proxy over an explicitly bounded
M3 exposure/gain grid. It is an oracle-style simulation analysis: the scene
proxy is known to the experiment, and is not claimed to be available to a live
camera controller. The outputs are measurement-observability classes, not
semantic trust or attack labels.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
import math
from typing import Iterable

import torch

from ahds.module2_sensor.sensor_simulator import SensorConfig


UNOBSERVABLE = 0
RECOVERABLE = 1
RELIABLE = 2
CLASS_NAMES = {
    UNOBSERVABLE: "UNOBSERVABLE",
    RECOVERABLE: "RECOVERABLE",
    RELIABLE: "RELIABLE",
}


@dataclass(frozen=True)
class ObservabilityThresholds:
    """Uncalibrated engineering cutoffs used only for exploratory analysis."""

    reliable_min_snr: float = 10.0
    recoverable_min_snr: float = 3.0
    reliable_max_clip_probability: float = 0.01
    recoverable_max_clip_probability: float = 0.05
    reliable_max_relative_quantization_sigma: float = 0.10
    recoverable_max_relative_quantization_sigma: float = 0.25
    epsilon: float = 1e-12

    def validate(self) -> None:
        values = (
            self.reliable_min_snr,
            self.recoverable_min_snr,
            self.reliable_max_clip_probability,
            self.recoverable_max_clip_probability,
            self.reliable_max_relative_quantization_sigma,
            self.recoverable_max_relative_quantization_sigma,
            self.epsilon,
        )
        if not all(math.isfinite(v) for v in values):
            raise ValueError("Observability thresholds must be finite.")
        if not 0 < self.recoverable_min_snr < self.reliable_min_snr:
            raise ValueError("SNR thresholds must satisfy 0 < recoverable < reliable.")
        if not 0 <= self.reliable_max_clip_probability < self.recoverable_max_clip_probability <= 1:
            raise ValueError("Clipping thresholds must satisfy 0 <= reliable < recoverable <= 1.")
        if not 0 < self.reliable_max_relative_quantization_sigma < self.recoverable_max_relative_quantization_sigma:
            raise ValueError("Quantization thresholds must satisfy 0 < reliable < recoverable.")
        if self.epsilon <= 0:
            raise ValueError("epsilon must be positive.")


class PixelObservabilityAnalyzer:
    """Compute per-pixel observability over permitted M3 exposure/gain settings.

    The M3 bounds are taken from JointControllerConfig: exposure 1--30 ms and
'the analog-gain control range 1--3. M2's conversion factor, full-well,
    read-noise and ADC settings are supplied through SensorConfig and remain
    assumptions unless independently calibrated.
    """

    def __init__(
        self,
        thresholds: ObservabilityThresholds | None = None,
        exposure_bounds_ms: tuple[float, float] = (1.0, 30.0),
        gain_bounds: tuple[float, float] = (1.0, 3.0),
    ) -> None:
        self.thresholds = thresholds or ObservabilityThresholds()
        self.thresholds.validate()
        if len(exposure_bounds_ms) != 2 or len(gain_bounds) != 2:
            raise ValueError("Exposure and gain bounds must each contain two values.")
        self.min_exposure_ms, self.max_exposure_ms = map(float, exposure_bounds_ms)
        self.min_gain, self.max_gain = map(float, gain_bounds)
        bounds = (self.min_exposure_ms, self.max_exposure_ms, self.min_gain, self.max_gain)
        if not all(math.isfinite(v) for v in bounds):
            raise ValueError("Exposure/gain bounds must be finite.")
        if not 0 < self.min_exposure_ms <= self.max_exposure_ms:
            raise ValueError("Invalid exposure bounds.")
        if not 0 < self.min_gain <= self.max_gain:
            raise ValueError("Invalid gain bounds.")

    @staticmethod
    def _validate_scene(scene_intensity_proxy: torch.Tensor) -> torch.Tensor:
        if not torch.is_tensor(scene_intensity_proxy):
            raise TypeError("scene_intensity_proxy must be a torch tensor.")
        if scene_intensity_proxy.ndim != 3 or scene_intensity_proxy.shape[0] != 3:
            raise ValueError("scene_intensity_proxy must have shape (3,H,W).")
        if not torch.is_floating_point(scene_intensity_proxy):
            raise ValueError("scene_intensity_proxy must be floating point.")
        if not torch.isfinite(scene_intensity_proxy).all():
            raise ValueError("scene_intensity_proxy must be finite.")
        if (scene_intensity_proxy < 0).any():
            raise ValueError("scene_intensity_proxy must be nonnegative.")
        return scene_intensity_proxy.to(dtype=torch.float64)

    def validate_config(self, config: SensorConfig) -> None:
        if not isinstance(config, SensorConfig):
            raise TypeError("config must be a SensorConfig.")
        config.validate()
        if not self.min_exposure_ms <= config.exposure_ms <= self.max_exposure_ms:
            raise ValueError("Exposure is outside the permitted M3 range.")
        if not self.min_gain <= config.gain <= self.max_gain:
            raise ValueError("Gain is outside the permitted M3 range.")

    def build_config_grid(
        self,
        base_config: SensorConfig | None = None,
        exposures_ms: Iterable[float] = (1, 2, 4, 8, 10, 15, 20, 30),
        gains: Iterable[float] = (1, 1.5, 2, 2.5, 3),
    ) -> list[SensorConfig]:
        base = base_config or SensorConfig()
        base.validate()
        exposures = tuple(float(v) for v in exposures_ms)
        gain_values = tuple(float(v) for v in gains)
        if not exposures or not gain_values:
            raise ValueError("The configuration grid cannot be empty.")
        if len(set(exposures)) != len(exposures) or len(set(gain_values)) != len(gain_values):
            raise ValueError("Exposure and gain grid values must be unique.")
        configs = []
        for exposure in exposures:
            for gain in gain_values:
                config = replace(base, exposure_ms=exposure, gain=gain)
                self.validate_config(config)
                configs.append(config)
        return configs

    def evaluate_config(
        self,
        scene_intensity_proxy: torch.Tensor,
        config: SensorConfig,
    ) -> dict:
        """Evaluate one global sensor configuration and return pixel class map."""
        result = self.analyze_grid(
            scene_intensity_proxy, [config], include_quantiles=True, include_maps=True
        )
        return {
            "class_map": result["reachable_class_map"],
            "snr_map": result["snr_maps"][0],
            "clip_probability_map": result["clip_probability_maps"][0],
            "relative_quantization_sigma_map": result["relative_quantization_sigma_maps"][0],
            "summary": result["configuration_summaries"][0],
            "effective_clip_threshold_electrons": result["effective_clip_threshold_electrons"][0],
        }

    def analyze_grid(
        self,
        scene_intensity_proxy: torch.Tensor,
        configs: Iterable[SensorConfig],
        include_quantiles: bool = True,
        include_maps: bool = False,
    ) -> dict:
        """Vectorized per-config sweep and per-pixel reachability envelope."""
        scene = self._validate_scene(scene_intensity_proxy)
        config_list = list(configs)
        if not config_list:
            raise ValueError("At least one configuration is required.")
        keys = set()
        for config in config_list:
            self.validate_config(config)
            key = (float(config.exposure_ms), float(config.gain))
            if key in keys:
                raise ValueError("Duplicate exposure/gain configuration in grid.")
            keys.add(key)

        # A single sweep must hold the assumed sensor model fixed; only exposure
        # and gain are allowed to vary across configurations.
        reference = config_list[0]
        invariant = (
            float(reference.electrons_per_unit_ms),
            float(reference.full_well_electrons),
            float(reference.read_noise_electrons),
            int(reference.adc_bits),
        )
        for config in config_list[1:]:
            current = (
                float(config.electrons_per_unit_ms),
                float(config.full_well_electrons),
                float(config.read_noise_electrons),
                int(config.adc_bits),
            )
            if current != invariant:
                raise ValueError("Sensor model parameters must remain fixed within one grid.")

        device = scene.device
        dtype = scene.dtype
        exposures = torch.tensor(
            [float(c.exposure_ms) for c in config_list], device=device, dtype=dtype
        ).view(-1, 1, 1, 1)
        gains = torch.tensor(
            [float(c.gain) for c in config_list], device=device, dtype=dtype
        ).view(-1, 1, 1, 1)
        full_well = float(reference.full_well_electrons)
        conversion = float(reference.electrons_per_unit_ms)
        read_noise = float(reference.read_noise_electrons)
        adc_max = float((2 ** reference.adc_bits) - 1)

        # Shapes are [configuration, RGB channel, H, W].
        mu = scene.unsqueeze(0) * exposures * conversion
        quantization_step = full_well / (gains * adc_max)
        quantization_variance = quantization_step.square() / 12.0
        total_variance = (
            mu + read_noise ** 2 + quantization_variance
        ).clamp_min(self.thresholds.epsilon)
        snr = mu / torch.sqrt(total_variance)

        adc_top_code_threshold = (full_well / gains) * (1.0 - 0.5 / adc_max)
        effective_clip_threshold = torch.minimum(
            torch.full_like(adc_top_code_threshold, full_well),
            adc_top_code_threshold,
        )
        clip_sigma = torch.sqrt(
            (mu + read_noise ** 2).clamp_min(self.thresholds.epsilon)
        )
        clip_z = (effective_clip_threshold - mu) / clip_sigma
        clip_probability = 0.5 * torch.erfc(clip_z / math.sqrt(2.0))
        relative_quantization_sigma = (
            quantization_step / math.sqrt(12.0)
        ) / mu.clamp_min(self.thresholds.epsilon)

        reliable_channel = (
            (snr >= self.thresholds.reliable_min_snr)
            & (clip_probability <= self.thresholds.reliable_max_clip_probability)
            & (relative_quantization_sigma <= self.thresholds.reliable_max_relative_quantization_sigma)
        )
        recoverable_channel = (
            (snr >= self.thresholds.recoverable_min_snr)
            & (clip_probability <= self.thresholds.recoverable_max_clip_probability)
            & (relative_quantization_sigma <= self.thresholds.recoverable_max_relative_quantization_sigma)
        )
        reliable_pixel = reliable_channel.all(dim=1)
        recoverable_pixel = recoverable_channel.all(dim=1) & ~reliable_pixel
        class_maps = torch.zeros(
            (len(config_list), *scene.shape[-2:]), dtype=torch.uint8, device=device
        )
        class_maps[recoverable_pixel] = RECOVERABLE
        class_maps[reliable_pixel] = RELIABLE
        reachable = class_maps.max(dim=0).values

        pixel_count = int(scene.shape[-2] * scene.shape[-1])
        flat_snr = snr.reshape(len(config_list), -1)
        flat_clip = clip_probability.reshape(len(config_list), -1)
        flat_qrel = relative_quantization_sigma.reshape(len(config_list), -1)
        flat_mu = mu.reshape(len(config_list), -1)
        reliable_fraction = (class_maps == RELIABLE).double().mean(dim=(1, 2))
        recoverable_fraction = (class_maps == RECOVERABLE).double().mean(dim=(1, 2))
        unobservable_fraction = (class_maps == UNOBSERVABLE).double().mean(dim=(1, 2))
        mean_snr = flat_snr.mean(dim=1)
        mean_clip = flat_clip.mean(dim=1)
        max_clip = flat_clip.max(dim=1).values
        mean_qrel = flat_qrel.mean(dim=1)
        mean_mu = flat_mu.mean(dim=1)
        if include_quantiles:
            median_snr = torch.quantile(flat_snr, 0.50, dim=1)
            p95_snr = torch.quantile(flat_snr, 0.95, dim=1)
            p95_clip = torch.quantile(flat_clip, 0.95, dim=1)
            p95_qrel = torch.quantile(flat_qrel, 0.95, dim=1)
        else:
            median_snr = p95_snr = p95_clip = p95_qrel = None

        summaries = []
        for index, config in enumerate(config_list):
            row = {
                "exposure_ms": float(config.exposure_ms),
                "gain": float(config.gain),
                "pixel_count": pixel_count,
                "reliable_fraction": float(reliable_fraction[index].item()),
                "recoverable_fraction": float(recoverable_fraction[index].item()),
                "unobservable_fraction": float(unobservable_fraction[index].item()),
                "mean_snr": float(mean_snr[index].item()),
                "mean_clip_probability": float(mean_clip[index].item()),
                "max_clip_probability": float(max_clip[index].item()),
                "mean_relative_quantization_sigma": float(mean_qrel[index].item()),
                "mean_expected_electrons": float(mean_mu[index].item()),
            }
            if include_quantiles:
                row.update({
                    "median_snr": float(median_snr[index].item()),
                    "p95_snr": float(p95_snr[index].item()),
                    "p95_clip_probability": float(p95_clip[index].item()),
                    "p95_relative_quantization_sigma": float(p95_qrel[index].item()),
                })
            summaries.append(row)

        total = int(reachable.numel())
        reachable_summary = {
            "pixel_count": total,
            "reliable_reachable_fraction": float((reachable == RELIABLE).sum().item()) / max(total, 1),
            "recoverable_only_reachable_fraction": float((reachable == RECOVERABLE).sum().item()) / max(total, 1),
            "unobservable_across_grid_fraction": float((reachable == UNOBSERVABLE).sum().item()) / max(total, 1),
        }
        output = {
            "configuration_summaries": summaries,
            "reachable_class_map": reachable,
            "reachable_summary": reachable_summary,
            "effective_clip_threshold_electrons": [
                float(v) for v in effective_clip_threshold.reshape(-1).tolist()
            ],
        }
        if include_maps:
            output.update({
                "class_maps": class_maps,
                "snr_maps": snr.amin(dim=1),
                "clip_probability_maps": clip_probability.amax(dim=1),
                "relative_quantization_sigma_maps": relative_quantization_sigma.amax(dim=1),
            })
        return output
