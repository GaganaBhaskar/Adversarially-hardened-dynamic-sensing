"""Online, observation-only measurement-quality estimation for APSV.

Unlike PixelObservabilityAnalyzer, this estimator does not accept an M1
scene proxy. It estimates sensor-domain signal from the quantized
normalized_output and the applied SensorConfig only. Clipped and
below-floor pixels are explicitly INDETERMINATE; their latent signal is never
imputed. The resulting components describe measurement quality, not semantic
trust, attack intent, or physical calibration.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
import math

import torch

from ahds.module2_sensor.sensor_simulator import SensorConfig


ONLINE_UNOBSERVABLE = 0
ONLINE_RECOVERABLE = 1
ONLINE_RELIABLE = 2
ONLINE_INDETERMINATE = 3

ONLINE_CLASS_NAMES = {
    ONLINE_UNOBSERVABLE: "UNOBSERVABLE",
    ONLINE_RECOVERABLE: "RECOVERABLE",
    ONLINE_RELIABLE: "RELIABLE",
    ONLINE_INDETERMINATE: "INDETERMINATE",
}


@dataclass(frozen=True)
class OnlineObservabilityThresholds:
    """Exploratory engineering cutoffs; not physically calibrated."""

    reliable_min_snr: float = 10.0
    recoverable_min_snr: float = 3.0
    reliable_max_clip_probability: float = 0.01
    recoverable_max_clip_probability: float = 0.05
    reliable_max_relative_quantization_sigma: float = 0.10
    recoverable_max_relative_quantization_sigma: float = 0.25
    clip_risk_fraction_threshold_1pct: float = 0.01
    clip_risk_fraction_threshold_5pct: float = 0.05
    min_signal_electrons: float = 9.0
    epsilon: float = 1e-12

    def validate(self) -> None:
        values = (
            self.reliable_min_snr,
            self.recoverable_min_snr,
            self.reliable_max_clip_probability,
            self.recoverable_max_clip_probability,
            self.reliable_max_relative_quantization_sigma,
            self.recoverable_max_relative_quantization_sigma,
            self.clip_risk_fraction_threshold_1pct,
            self.clip_risk_fraction_threshold_5pct,
            self.min_signal_electrons,
            self.epsilon,
        )
        if not all(math.isfinite(value) for value in values):
            raise ValueError("Online observability thresholds must be finite.")
        if not 0 < self.recoverable_min_snr < self.reliable_min_snr:
            raise ValueError("SNR thresholds must satisfy 0 < recoverable < reliable.")
        if not 0 <= self.reliable_max_clip_probability < self.recoverable_max_clip_probability <= 1:
            raise ValueError("Clipping thresholds must satisfy 0 <= reliable < recoverable <= 1.")
        if not 0 < self.reliable_max_relative_quantization_sigma < self.recoverable_max_relative_quantization_sigma:
            raise ValueError("Quantization thresholds must satisfy 0 < reliable < recoverable.")
        if not 0 < self.clip_risk_fraction_threshold_1pct < self.clip_risk_fraction_threshold_5pct <= 1:
            raise ValueError("Clip-risk summary thresholds must satisfy 0 < 1pct < 5pct <= 1.")
        if self.min_signal_electrons < 0 or self.epsilon <= 0:
            raise ValueError("Signal floor must be nonnegative and epsilon positive.")


class OnlineObservabilityEstimator:
    """Estimate per-pixel observability from permitted sensor measurements.

    Required observation fields: normalized_output, saturated and
    adc_clipped. The normalized frame has shape (3,H,W); each flag may
    have shape (3,H,W) or (H,W). No other result fields are read. In
    particular, no latent simulator electron tensors, clean scene,
    counterfactual capture, or scenario metadata are required or consumed.

    The Gaussian-tail clipping estimate is a model-based approximation under
    the current M2 assumptions. All thresholds remain exploratory until
    physical calibration is completed.
    """

    def __init__(self, thresholds: OnlineObservabilityThresholds | None = None):
        self.thresholds = thresholds or OnlineObservabilityThresholds()
        self.thresholds.validate()

    @staticmethod
    def _measurement(result: Mapping) -> torch.Tensor:
        if not isinstance(result, Mapping):
            raise TypeError("sensor_result must be a mapping of permitted sensor fields.")
        if "normalized_output" not in result:
            raise ValueError("sensor_result must contain normalized_output.")
        frame = result["normalized_output"]
        if not torch.is_tensor(frame) or frame.ndim != 3 or frame.shape[0] != 3:
            raise ValueError("normalized_output must be a tensor with shape (3,H,W).")
        if frame.shape[-2] < 1 or frame.shape[-1] < 1:
            raise ValueError("normalized_output must have non-empty spatial dimensions.")
        if not torch.is_floating_point(frame) or not torch.isfinite(frame).all():
            raise ValueError("normalized_output must be finite floating-point data.")
        if (frame < 0).any() or (frame > 1).any():
            raise ValueError("normalized_output must lie in [0,1].")
        return frame.to(dtype=torch.float64)

    @staticmethod
    def _invalid_mask(result: Mapping, frame: torch.Tensor) -> torch.Tensor:
        invalid = torch.zeros(frame.shape[-2:], dtype=torch.bool, device=frame.device)
        for key in ("saturated", "adc_clipped"):
            if key not in result:
                raise ValueError(f"sensor_result must contain the permitted {key} flag.")
            mask = result[key]
            if not torch.is_tensor(mask) or mask.dtype != torch.bool:
                raise ValueError(f"{key} must be a boolean tensor.")
            if mask.shape == frame.shape:
                mask = mask.to(device=frame.device, dtype=torch.bool).any(dim=0)
            elif mask.shape == frame.shape[-2:]:
                mask = mask.to(device=frame.device, dtype=torch.bool)
            else:
                raise ValueError(f"{key} must have shape (H,W) or (3,H,W).")
            invalid |= mask
        # A top-code observation is censored even if a flag is inconsistent.
        invalid |= (frame >= 1.0).any(dim=0)
        return invalid

    @torch.no_grad()
    def estimate(
        self,
        sensor_result: Mapping,
        sensor_config: SensorConfig,
        *,
        include_maps: bool = False,
    ) -> dict:
        if not isinstance(sensor_config, SensorConfig):
            raise TypeError("sensor_config must be a SensorConfig.")
        sensor_config.validate()
        frame = self._measurement(sensor_result)
        invalid_pixel = self._invalid_mask(sensor_result, frame)

        full_well = float(sensor_config.full_well_electrons)
        gain = float(sensor_config.gain)
        exposure_ms = float(sensor_config.exposure_ms)
        conversion_rate = float(sensor_config.electrons_per_unit_ms)
        read_noise = float(sensor_config.read_noise_electrons)
        adc_max = float((2 ** sensor_config.adc_bits) - 1)
        quantization_step_e = full_well / (gain * adc_max)
        quantization_variance_e = quantization_step_e ** 2 / 12.0

        # Invert only the observed, quantized ADC mapping, then normalize by
        # the applied exposure and conversion factor. This is a radiance-like
        # proxy, not calibrated radiance or access to latent M2 electron data.
        measured_electrons = frame * (full_well / gain)
        radiance_proxy = measured_electrons / (exposure_ms * conversion_rate)
        estimated_electrons = radiance_proxy * exposure_ms * conversion_rate
        signal_floor = max(
            float(self.thresholds.min_signal_electrons),
            3.0 * read_noise,
        )
        channel_above_floor = estimated_electrons >= signal_floor
        valid_pixel = channel_above_floor.all(dim=0) & ~invalid_pixel

        safe_mu = estimated_electrons.clamp_min(self.thresholds.epsilon)
        total_variance = (
            estimated_electrons.clamp_min(0.0)
            + read_noise ** 2
            + quantization_variance_e
        ).clamp_min(self.thresholds.epsilon)
        snr = estimated_electrons / torch.sqrt(total_variance)

        # The effective threshold includes the top ADC-code half-LSB guard and
        # full-well saturation. This remains an M2-based approximation.
        adc_top_code_threshold_e = (full_well / gain) * (1.0 - 0.5 / adc_max)
        effective_clip_threshold_e = min(full_well, adc_top_code_threshold_e)
        clip_variance = (
            estimated_electrons.clamp_min(0.0) + read_noise ** 2
        ).clamp_min(self.thresholds.epsilon)
        clip_z = (effective_clip_threshold_e - estimated_electrons) / torch.sqrt(clip_variance)
        clip_probability = 0.5 * torch.erfc(clip_z / math.sqrt(2.0))
        relative_quantization_sigma = (
            quantization_step_e / math.sqrt(12.0)
        ) / safe_mu

        # Use worst-channel quality per pixel to avoid hiding a weak channel.
        pixel_snr = snr.amin(dim=0)
        pixel_clip_probability = clip_probability.amax(dim=0)
        pixel_relative_quantization_sigma = relative_quantization_sigma.amax(dim=0)

        reliable = (
            valid_pixel
            & (pixel_snr >= self.thresholds.reliable_min_snr)
            & (pixel_clip_probability <= self.thresholds.reliable_max_clip_probability)
            & (pixel_relative_quantization_sigma <= self.thresholds.reliable_max_relative_quantization_sigma)
        )
        recoverable = (
            valid_pixel
            & (pixel_snr >= self.thresholds.recoverable_min_snr)
            & (pixel_clip_probability <= self.thresholds.recoverable_max_clip_probability)
            & (pixel_relative_quantization_sigma <= self.thresholds.recoverable_max_relative_quantization_sigma)
            & ~reliable
        )
        unobservable = valid_pixel & ~reliable & ~recoverable
        indeterminate = ~valid_pixel

        class_map = torch.full(
            frame.shape[-2:], ONLINE_INDETERMINATE, dtype=torch.uint8, device=frame.device
        )
        class_map[unobservable] = ONLINE_UNOBSERVABLE
        class_map[recoverable] = ONLINE_RECOVERABLE
        class_map[reliable] = ONLINE_RELIABLE

        total_pixels = int(class_map.numel())
        valid_count = int(valid_pixel.sum().item())
        valid_denominator = max(valid_count, 1)

        def fraction(mask: torch.Tensor, denominator: int) -> float:
            return float(mask.sum().item()) / max(denominator, 1)

        valid_snr = pixel_snr[valid_pixel]
        valid_clip = pixel_clip_probability[valid_pixel]
        valid_qrel = pixel_relative_quantization_sigma[valid_pixel]
        pixel_radiance_proxy = radiance_proxy.mean(dim=0)
        valid_radiance_proxy = pixel_radiance_proxy[valid_pixel]
        if valid_count:
            snr_quantiles = {
                "p10": float(torch.quantile(valid_snr, 0.10).item()),
                "p50": float(torch.quantile(valid_snr, 0.50).item()),
                "p90": float(torch.quantile(valid_snr, 0.90).item()),
            }
            clip_mean = float(valid_clip.mean().item())
            clip_p95 = float(torch.quantile(valid_clip, 0.95).item())
            qrel_mean = float(valid_qrel.mean().item())
            qrel_p95 = float(torch.quantile(valid_qrel, 0.95).item())
            snr_mean = float(valid_snr.mean().item())
            snr_deficit_fraction = fraction(
                valid_snr < self.thresholds.recoverable_min_snr,
                valid_count,
            )
            mean_snr_deficit = float(
                (self.thresholds.recoverable_min_snr - valid_snr).clamp_min(0.0).mean().item()
            )
            radiance_proxy_mean = float(valid_radiance_proxy.mean().item())
            clip_risk_1pct = fraction(
                valid_clip > self.thresholds.clip_risk_fraction_threshold_1pct,
                valid_count,
            )
            clip_risk_5pct = fraction(
                valid_clip > self.thresholds.clip_risk_fraction_threshold_5pct,
                valid_count,
            )
        else:
            snr_quantiles = {"p10": None, "p50": None, "p90": None}
            clip_mean = clip_p95 = qrel_mean = qrel_p95 = snr_mean = None
            clip_risk_1pct = clip_risk_5pct = None
            snr_deficit_fraction = mean_snr_deficit = radiance_proxy_mean = None

        summary = {
            "estimator": "online_observation_only_v1",
            "thresholds_calibrated": False,
            "model_based_clip_probability": True,
            "pixel_count": total_pixels,
            "valid_pixel_count": valid_count,
            "valid_fraction": fraction(valid_pixel, total_pixels),
            "indeterminate_fraction": fraction(indeterminate, total_pixels),
            "reliable_fraction": fraction(reliable, total_pixels),
            "recoverable_only_fraction": fraction(recoverable, total_pixels),
            "unobservable_fraction": fraction(unobservable, total_pixels),
            "reliable_fraction_of_valid": fraction(reliable, valid_denominator),
            "recoverable_only_fraction_of_valid": fraction(recoverable, valid_denominator),
            "unobservable_fraction_of_valid": fraction(unobservable, valid_denominator),
            "predicted_clip_risk_1pct_fraction": clip_risk_1pct,
            "predicted_clip_risk_5pct_fraction": clip_risk_5pct,
            "mean_snr": snr_mean,
            "snr_quantiles": snr_quantiles,
            "snr_deficit_fraction": snr_deficit_fraction,
            "mean_snr_deficit": mean_snr_deficit,
            "mean_radiance_proxy": radiance_proxy_mean,
            "mean_clip_probability": clip_mean,
            "p95_clip_probability": clip_p95,
            "mean_relative_quantization_sigma": qrel_mean,
            "p95_relative_quantization_sigma": qrel_p95,
            "signal_floor_electrons": signal_floor,
            "applied_exposure_ms": float(sensor_config.exposure_ms),
            "applied_gain": gain,
            "interpretation": "Measurement-quality estimate only; not semantic trust, attack attribution, or calibrated physical observability.",
        }
        output = {"summary": summary}
        if include_maps:
            output.update({
                "class_map": class_map,
                "valid_pixel_mask": valid_pixel,
                "radiance_proxy_map": torch.where(
                    valid_pixel.unsqueeze(0), radiance_proxy,
                    torch.full_like(radiance_proxy, float("nan")),
                ),
                "snr_map": torch.where(valid_pixel, pixel_snr, torch.full_like(pixel_snr, float("nan"))),
                "clip_probability_map": torch.where(valid_pixel, pixel_clip_probability, torch.full_like(pixel_clip_probability, float("nan"))),
                "relative_quantization_sigma_map": torch.where(valid_pixel, pixel_relative_quantization_sigma, torch.full_like(pixel_relative_quantization_sigma, float("nan"))),
            })
        return output
