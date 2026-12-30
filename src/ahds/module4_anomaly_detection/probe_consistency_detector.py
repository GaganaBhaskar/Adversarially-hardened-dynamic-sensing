"""Physics-normalized verification of an exposure micro-perturbation.

The detector tests whether two unsaturated measurements are consistent with
Poisson shot noise, read noise and ADC quantization under a known exposure
ratio. An inconsistent response is measurement evidence, not an attack or
malicious-intent classification.
"""

from dataclasses import dataclass
import math

import torch

from ahds.module2_sensor.sensor_simulator import SensorConfig


@dataclass(frozen=True)
class ProbeConsistencyConfig:
    z_threshold: float = 4.0
    max_violation_fraction: float = 0.02
    min_valid_fraction: float = 0.05
    min_valid_pixels: int = 32
    min_signal_electrons: float = 9.0
    epsilon: float = 1e-8

    def validate(self):
        values = (
            self.z_threshold,
            self.max_violation_fraction,
            self.min_valid_fraction,
            self.min_signal_electrons,
            self.epsilon,
        )
        if not all(math.isfinite(value) for value in values):
            raise ValueError("Probe-consistency parameters must be finite.")
        if self.z_threshold <= 0:
            raise ValueError("z_threshold must be positive.")
        if not 0 <= self.max_violation_fraction <= 1:
            raise ValueError("max_violation_fraction must be in [0, 1].")
        if not 0 <= self.min_valid_fraction <= 1:
            raise ValueError("min_valid_fraction must be in [0, 1].")
        if not isinstance(self.min_valid_pixels, int) or isinstance(self.min_valid_pixels, bool) or self.min_valid_pixels < 1:
            raise ValueError("min_valid_pixels must be a positive integer.")
        if self.min_signal_electrons < 0 or self.epsilon <= 0:
            raise ValueError("Signal floor must be nonnegative and epsilon positive.")


class ProbeConsistencyDetector:
    """Compare a baseline frame with a frame acquired at a changed exposure."""

    def __init__(self, config=None):
        self.config = config or ProbeConsistencyConfig()
        self.config.validate()

    @staticmethod
    def _validate_sensor_pair(reference_config, probe_config):
        if not isinstance(reference_config, SensorConfig) or not isinstance(probe_config, SensorConfig):
            raise TypeError("Both sensor configurations must be SensorConfig instances.")
        reference_config.validate()
        probe_config.validate()
        invariant_fields = (
            "gain",
            "electrons_per_unit_ms",
            "full_well_electrons",
            "read_noise_electrons",
        )
        for field in invariant_fields:
            left = getattr(reference_config, field)
            right = getattr(probe_config, field)
            if not math.isclose(left, right, rel_tol=1e-9, abs_tol=1e-12):
                raise ValueError(f"Probe changed a non-exposure sensor parameter: {field}.")
        if reference_config.adc_bits != probe_config.adc_bits:
            raise ValueError("ADC bit depth must remain fixed during an exposure probe.")
        ratio = probe_config.exposure_ms / reference_config.exposure_ms
        if not math.isfinite(ratio) or ratio <= 0 or math.isclose(ratio, 1.0, rel_tol=1e-9, abs_tol=1e-12):
            raise ValueError("Probe exposure must be positive and differ from reference exposure.")
        return float(ratio)

    @staticmethod
    def _measurement(result, name):
        if not isinstance(result, dict) or "normalized_output" not in result:
            raise ValueError(f"{name} must contain normalized_output.")
        frame = result["normalized_output"]
        if not torch.is_tensor(frame) or frame.ndim != 3 or frame.shape[0] != 3:
            raise ValueError(f"{name} normalized_output must have shape (3,H,W).")
        if not torch.is_floating_point(frame) or not torch.isfinite(frame).all():
            raise ValueError(f"{name} normalized_output must be finite floating-point data.")
        if (frame < 0).any() or (frame > 1).any():
            raise ValueError(f"{name} normalized_output must lie in [0,1].")
        return frame

    @staticmethod
    def _invalid_pixel_mask(result, frame, name):
        invalid = torch.zeros(frame.shape[-2:], dtype=torch.bool, device=frame.device)
        for key in ("saturated", "adc_clipped"):
            if key not in result:
                continue
            mask = result[key]
            if not torch.is_tensor(mask):
                raise ValueError(f"{name} {key} must be a tensor.")
            if mask.shape == frame.shape:
                mask = mask.bool().any(dim=0)
            elif mask.shape == frame.shape[-2:]:
                mask = mask.bool()
            else:
                raise ValueError(f"{name} {key} has an incompatible shape.")
            invalid |= mask
        # Treat full-scale ADC codes as invalid even when rounding reached
        # the top code just below the simulator's explicit clipping threshold.
        invalid |= (frame >= 1.0).any(dim=0)
        return invalid

    def detect(
        self,
        reference_result,
        probe_result,
        reference_config,
        probe_config,
        roi_mask=None,
    ):
        ratio = self._validate_sensor_pair(reference_config, probe_config)
        reference = self._measurement(reference_result, "reference_result")
        probe = self._measurement(probe_result, "probe_result")
        if reference.shape != probe.shape:
            raise ValueError("Reference and probe frames must have identical shapes.")
        if reference.device != probe.device:
            raise ValueError("Reference and probe frames must be on the same device.")

        height, width = reference.shape[-2:]
        if roi_mask is None:
            candidate_mask = torch.ones((height, width), dtype=torch.bool, device=reference.device)
        else:
            if not torch.is_tensor(roi_mask) or roi_mask.shape != (height, width):
                raise ValueError("roi_mask must have shape (H,W).")
            candidate_mask = roi_mask.to(device=reference.device, dtype=torch.bool)

        reference_invalid = self._invalid_pixel_mask(reference_result, reference, "reference_result")
        probe_invalid = self._invalid_pixel_mask(probe_result, probe, "probe_result")

        # Invert the simulator's normalized ADC mapping. This is an estimate,
        # not access to M2's latent expected_electrons/electrons tensors.
        full_well = float(reference_config.full_well_electrons)
        gain = float(reference_config.gain)
        adc_max = float((2 ** reference_config.adc_bits) - 1)
        reference_e = reference * (full_well / gain)
        probe_e = probe * (full_well / gain)
        predicted_probe_e = ratio * reference_e
        residual = probe_e - predicted_probe_e

        # For independent captures under the same stationary photon field:
        # Var(N_probe - r*N_ref) = r*mu + r^2*mu + (1+r^2)*(read^2 + q^2/12).
        quantization_step_e = full_well / (gain * adc_max)
        read_var = float(reference_config.read_noise_electrons) ** 2
        quant_var = (quantization_step_e ** 2) / 12.0
        shot_variance = (ratio + ratio ** 2) * reference_e
        electronic_variance = (1.0 + ratio ** 2) * (read_var + quant_var)
        variance = (shot_variance + electronic_variance).clamp_min(self.config.epsilon)
        z = residual / torch.sqrt(variance)

        signal_floor = max(
            float(self.config.min_signal_electrons),
            3.0 * float(reference_config.read_noise_electrons),
        )
        channel_valid = (
            (reference_e >= signal_floor)
            & (predicted_probe_e >= signal_floor)
            & torch.isfinite(z)
        )
        valid_pixel = (
            channel_valid.all(dim=0)
            & ~reference_invalid
            & ~probe_invalid
            & candidate_mask
        )
        abs_z_pixel = z.abs().amax(dim=0)
        violation_mask = valid_pixel & (abs_z_pixel >= self.config.z_threshold)

        candidate_count = int(candidate_mask.sum().item())
        valid_count = int(valid_pixel.sum().item())
        violation_count = int(violation_mask.sum().item())
        valid_fraction = valid_count / max(candidate_count, 1)
        violation_fraction = violation_count / max(valid_count, 1)

        if valid_count:
            valid_abs_z = abs_z_pixel[valid_pixel]
            median_abs_z = float(valid_abs_z.median().item())
            p95_abs_z = float(torch.quantile(valid_abs_z, 0.95).item())
            mean_signed_z = float(z[:, valid_pixel].mean().item())
            status = (
                "INCONSISTENT"
                if violation_fraction > self.config.max_violation_fraction
                else "CONSISTENT"
            )
        else:
            median_abs_z = float("nan")
            p95_abs_z = float("nan")
            mean_signed_z = float("nan")
            status = "INDETERMINATE"

        if valid_count < self.config.min_valid_pixels or valid_fraction < self.config.min_valid_fraction:
            status = "INDETERMINATE"

        z_score_map = torch.where(
            valid_pixel,
            abs_z_pixel,
            torch.full_like(abs_z_pixel, float("nan")),
        )
        residual_map = torch.where(
            valid_pixel,
            residual.abs().amax(dim=0),
            torch.full_like(abs_z_pixel, float("nan")),
        )

        return {
            "physical_consistency": status,
            "exposure_ratio": ratio,
            "valid_pixel_count": valid_count,
            "candidate_pixel_count": candidate_count,
            "valid_fraction": valid_fraction,
            "violation_pixel_count": violation_count,
            "violation_fraction": violation_fraction,
            "median_abs_z": median_abs_z,
            "p95_abs_z": p95_abs_z,
            "mean_signed_z": mean_signed_z,
            "valid_mask": valid_pixel,
            "violation_mask": violation_mask,
            "z_score_map": z_score_map,
            "residual_map": residual_map,
            "interpretation": (
                "Measurement response is inconsistent with the stated stationary-scene sensor model."
                if status == "INCONSISTENT"
                else "Insufficient unsaturated, above-noise measurements to assess physical consistency."
                if status == "INDETERMINATE"
                else "Measurement response is consistent with the stated stationary-scene sensor model."
            ),
        }
