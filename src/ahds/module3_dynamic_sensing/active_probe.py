"""Controlled exposure micro-perturbations for active physical verification.

This controller schedules a short exposure-only probe. It deliberately keeps
analog gain and all other SensorConfig parameters fixed so that Module 4 can
compare the observed response against a single exposure-scaling prediction.
"""

from dataclasses import dataclass, replace
import math

from ahds.module2_sensor.sensor_simulator import SensorConfig


@dataclass(frozen=True)
class ActiveProbeConfig:
    exposure_reduction_fraction: float = 0.20
    min_exposure_ms: float = 0.10
    max_exposure_ms: float = 30.0
    min_relative_step: float = 0.05

    def validate(self):
        values = (
            self.exposure_reduction_fraction,
            self.min_exposure_ms,
            self.max_exposure_ms,
            self.min_relative_step,
        )
        if not all(math.isfinite(value) for value in values):
            raise ValueError("Active-probe parameters must be finite.")
        if not 0 < self.exposure_reduction_fraction < 1:
            raise ValueError("Exposure reduction fraction must be in (0, 1).")
        if not 0 < self.min_exposure_ms <= self.max_exposure_ms:
            raise ValueError("Invalid active-probe exposure bounds.")
        if not 0 < self.min_relative_step < 1:
            raise ValueError("Minimum relative step must be in (0, 1).")


@dataclass(frozen=True)
class ActiveProbePlan:
    reference_config: SensorConfig
    probe_config: SensorConfig
    exposure_ratio: float
    probe_type: str = "EXPOSURE_SCALE_DOWN"
    gain_held_constant: bool = True


class ActiveProbeController:
    """Create a bounded exposure probe and retain the exact restore settings."""

    def __init__(self, config=None):
        self.config = config or ActiveProbeConfig()
        self.config.validate()

    def plan_probe(self, current_config):
        if not isinstance(current_config, SensorConfig):
            raise TypeError("current_config must be a SensorConfig.")
        current_config.validate()
        exposure = float(current_config.exposure_ms)
        if not self.config.min_exposure_ms <= exposure <= self.config.max_exposure_ms:
            raise ValueError("Current exposure is outside active-probe bounds.")

        proposed = max(
            self.config.min_exposure_ms,
            exposure * (1.0 - self.config.exposure_reduction_fraction),
        )
        relative_step = (exposure - proposed) / exposure
        if relative_step < self.config.min_relative_step:
            raise ValueError("Insufficient exposure headroom for a valid probe.")

        probe_config = replace(current_config, exposure_ms=float(proposed))
        probe_config.validate()
        ratio = probe_config.exposure_ms / current_config.exposure_ms
        if not 0 < ratio < 1:
            raise RuntimeError("Exposure probe must reduce exposure.")

        return ActiveProbePlan(
            reference_config=replace(current_config),
            probe_config=probe_config,
            exposure_ratio=float(ratio),
        )

    @staticmethod
    def restore_config(plan):
        if not isinstance(plan, ActiveProbePlan):
            raise TypeError("plan must be an ActiveProbePlan.")
        return replace(plan.reference_config)
