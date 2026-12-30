"""A-B-A temporal-bracketing analysis for APSV research experiments.

The analyzer estimates the probe-time response by interpolating the two
normal-exposure captures in exposure-normalized electron space. It reports
measurement/model consistency only; it does not infer attack intent.
"""

from dataclasses import dataclass
import math

import torch

from ahds.module2_sensor.sensor_simulator import SensorConfig


@dataclass(frozen=True)
class AbaProbeAnalysisConfig:
    z_threshold: float = 4.0
    max_violation_fraction: float = 0.02
    min_valid_fraction: float = 0.05
    min_valid_pixels: int = 32
    min_signal_electrons: float = 9.0
    epsilon: float = 1e-8

    def validate(self):
        numeric = (
            self.z_threshold,
            self.max_violation_fraction,
            self.min_valid_fraction,
            self.min_signal_electrons,
            self.epsilon,
        )
        if not all(math.isfinite(value) for value in numeric):
            raise ValueError("A-B-A analysis parameters must be finite.")
        if self.z_threshold <= 0:
            raise ValueError("z_threshold must be positive.")
        if not 0 <= self.max_violation_fraction <= 1:
            raise ValueError("max_violation_fraction must be in [0, 1].")
        if not 0 <= self.min_valid_fraction <= 1:
            raise ValueError("min_valid_fraction must be in [0, 1].")
        if (
            not isinstance(self.min_valid_pixels, int)
            or isinstance(self.min_valid_pixels, bool)
            or self.min_valid_pixels < 1
        ):
            raise ValueError("min_valid_pixels must be a positive integer.")
        if self.min_signal_electrons < 0 or self.epsilon <= 0:
            raise ValueError("Signal floor must be nonnegative and epsilon positive.")


class AbaProbeAnalyzer:
    """Analyze A-before / B-probe / A-after captures.

    ``interpolation_fraction`` is the probe timestamp's relative position
    between the temporal centers of A-before and A-after. Equal spacing is
    0.5. The two A captures must share one SensorConfig; B may differ only in
    exposure time.
    """

    def __init__(self, config=None):
        self.config = config or AbaProbeAnalysisConfig()
        self.config.validate()

    @staticmethod
    def _validate_configs(reference_config, probe_config):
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
            if not math.isclose(
                getattr(reference_config, field),
                getattr(probe_config, field),
                rel_tol=1e-9,
                abs_tol=1e-12,
            ):
                raise ValueError(f"A-B-A probe changed a non-exposure parameter: {field}.")
        if reference_config.adc_bits != probe_config.adc_bits:
            raise ValueError("ADC bit depth must remain fixed during A-B-A probing.")
        ratio = probe_config.exposure_ms / reference_config.exposure_ms
        if not math.isfinite(ratio) or ratio <= 0 or math.isclose(
            ratio, 1.0, rel_tol=1e-9, abs_tol=1e-12
        ):
            raise ValueError("Probe exposure must be positive and differ from A exposure.")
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
        invalid |= (frame >= 1.0).any(dim=0)
        return invalid

    def analyze(
        self,
        a_before_result,
        probe_result,
        a_after_result,
        reference_config,
        probe_config,
        interpolation_fraction=0.5,
        roi_mask=None,
    ):
        ratio = self._validate_configs(reference_config, probe_config)
        if not math.isfinite(interpolation_fraction) or not 0.0 < interpolation_fraction < 1.0:
            raise ValueError("interpolation_fraction must be finite and strictly between 0 and 1.")

        a_before = self._measurement(a_before_result, "a_before_result")
        probe = self._measurement(probe_result, "probe_result")
        a_after = self._measurement(a_after_result, "a_after_result")
        if a_before.shape != probe.shape or a_before.shape != a_after.shape:
            raise ValueError("All A-B-A frames must have identical shapes.")
        if a_before.device != probe.device or a_before.device != a_after.device:
            raise ValueError("All A-B-A frames must be on the same device.")

        height, width = a_before.shape[-2:]
        if roi_mask is None:
            candidate_mask = torch.ones((height, width), dtype=torch.bool, device=a_before.device)
        else:
            if not torch.is_tensor(roi_mask) or roi_mask.shape != (height, width):
                raise ValueError("roi_mask must have shape (H,W).")
            candidate_mask = roi_mask.to(device=a_before.device, dtype=torch.bool)

        invalid = (
            self._invalid_pixel_mask(a_before_result, a_before, "a_before_result")
            | self._invalid_pixel_mask(probe_result, probe, "probe_result")
            | self._invalid_pixel_mask(a_after_result, a_after, "a_after_result")
        )

        # Invert only observed, quantized ADC measurements. Latent simulator
        # expected_electrons/electrons tensors are intentionally not accessed.
        full_well = float(reference_config.full_well_electrons)
        gain = float(reference_config.gain)
        adc_max = float((2 ** reference_config.adc_bits) - 1)
        scale = full_well / gain
        a_before_e = a_before * scale
        probe_e = probe * scale
        a_after_e = a_after * scale

        alpha = float(interpolation_fraction)
        predicted_probe_e = ratio * ((1.0 - alpha) * a_before_e + alpha * a_after_e)
        residual = probe_e - predicted_probe_e

        # Independent-capture approximation: Poisson variance ~= observed
        # electron count; each capture also contributes read and ADC variance.
        quantization_step_e = full_well / (gain * adc_max)
        electronic_variance = (
            float(reference_config.read_noise_electrons) ** 2
            + quantization_step_e ** 2 / 12.0
        )
        var_before = a_before_e.clamp_min(0.0) + electronic_variance
        var_probe = probe_e.clamp_min(0.0) + electronic_variance
        var_after = a_after_e.clamp_min(0.0) + electronic_variance
        variance = (
            var_probe
            + ratio ** 2
            * ((1.0 - alpha) ** 2 * var_before + alpha ** 2 * var_after)
        ).clamp_min(self.config.epsilon)
        z = residual / torch.sqrt(variance)

        signal_floor = max(
            float(self.config.min_signal_electrons),
            3.0 * float(reference_config.read_noise_electrons),
        )
        channel_valid = (
            (a_before_e >= signal_floor)
            & (probe_e >= signal_floor)
            & (a_after_e >= signal_floor)
            & (predicted_probe_e >= signal_floor)
            & torch.isfinite(z)
        )
        valid_pixel = channel_valid.all(dim=0) & ~invalid & candidate_mask
        abs_z_pixel = z.abs().amax(dim=0)
        violation_mask = valid_pixel & (abs_z_pixel >= self.config.z_threshold)

        # A-before/A-after drift is a diagnostic, not an attack label. It
        # quantifies how much temporal change the bracketing step had to absorb.
        drift_variance = (var_before + var_after).clamp_min(self.config.epsilon)
        drift_z = (a_after_e - a_before_e) / torch.sqrt(drift_variance)
        drift_abs_z_pixel = drift_z.abs().amax(dim=0)

        candidate_count = int(candidate_mask.sum().item())
        valid_count = int(valid_pixel.sum().item())
        violation_count = int(violation_mask.sum().item())
        valid_fraction = valid_count / max(candidate_count, 1)
        violation_fraction = violation_count / max(valid_count, 1)
        drift_fraction = (
            float((valid_pixel & (drift_abs_z_pixel >= self.config.z_threshold)).sum().item())
            / max(valid_count, 1)
        )

        if valid_count:
            valid_abs_z = abs_z_pixel[valid_pixel]
            median_abs_z = float(valid_abs_z.median().item())
            p95_abs_z = float(torch.quantile(valid_abs_z, 0.95).item())
            median_drift_abs_z = float(drift_abs_z_pixel[valid_pixel].median().item())
            p95_drift_abs_z = float(torch.quantile(drift_abs_z_pixel[valid_pixel], 0.95).item())
            status = (
                "INCONSISTENT"
                if violation_fraction > self.config.max_violation_fraction
                else "CONSISTENT"
            )
        else:
            median_abs_z = float("nan")
            p95_abs_z = float("nan")
            median_drift_abs_z = float("nan")
            p95_drift_abs_z = float("nan")
            status = "INDETERMINATE"

        if valid_count < self.config.min_valid_pixels or valid_fraction < self.config.min_valid_fraction:
            status = "INDETERMINATE"

        return {
            "physical_consistency": status,
            "exposure_ratio": ratio,
            "interpolation_fraction": alpha,
            "valid_pixel_count": valid_count,
            "candidate_pixel_count": candidate_count,
            "valid_fraction": valid_fraction,
            "violation_pixel_count": violation_count,
            "violation_fraction": violation_fraction,
            "median_abs_z": median_abs_z,
            "p95_abs_z": p95_abs_z,
            "reference_drift_fraction": drift_fraction,
            "median_reference_drift_abs_z": median_drift_abs_z,
            "p95_reference_drift_abs_z": p95_drift_abs_z,
            "valid_mask": valid_pixel,
            "violation_mask": violation_mask,
            "z_score_map": torch.where(
                valid_pixel, abs_z_pixel, torch.full_like(abs_z_pixel, float("nan"))
            ),
            "residual_map": torch.where(
                valid_pixel, residual.abs().amax(dim=0), torch.full_like(abs_z_pixel, float("nan"))
            ),
            "reference_drift_z_map": torch.where(
                valid_pixel, drift_abs_z_pixel, torch.full_like(abs_z_pixel, float("nan"))
            ),
            "interpretation": (
                "Probe-time measurement is inconsistent with the temporally interpolated sensor-model prediction."
                if status == "INCONSISTENT"
                else "Insufficient unsaturated, above-noise measurements for A-B-A assessment."
                if status == "INDETERMINATE"
                else "Probe-time measurement is consistent with the temporally interpolated sensor-model prediction."
            ),
        }
