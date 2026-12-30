"""Run the APSV-01B A-B-A temporal-bracketing confounder study.

A: 10 ms normal exposure, B: 8 ms probe exposure, A: 10 ms restored exposure.
The simulated capture windows are [0,10], [10,18], and [18,28] ms, giving
capture centers at 5, 14, and 23 ms. Dynamic scene inputs are averaged over
samples within each exposure before being passed to the unchanged M2 model.

Run from the repository root:
    PYTHONPATH=src python experiments/apsv_01/run_aba_confounder_study.py --seeds 100 --size 64

This is a controlled synthetic study, not physical-camera validation.
"""

from __future__ import annotations

import argparse
import csv
import gzip
import io
import math
import platform
from collections import defaultdict
from pathlib import Path

import torch

from ahds.module2_sensor.sensor_simulator import SensorConfig, simulate_sensor
from ahds.module4_anomaly_detection.aba_probe_analyzer import AbaProbeAnalyzer
from ahds.module4_anomaly_detection.probe_consistency_detector import ProbeConsistencyDetector


SCENARIOS = (
    "static_clean",
    "static_texture",
    "steady_localized_source",
    "gradual_global_drift",
    "gradual_localized_flicker",
    "global_flicker_peak_at_probe",
    "localized_flicker_peak_at_probe",
    "object_motion",
    "camera_motion",
    "transient_localized_pulse",
    "clipped_highlight",
    "low_snr",
    "fully_saturated",
)

CAPTURE_WINDOWS_MS = {
    "a_before": (0.0, 10.0),
    "probe": (10.0, 8.0),
    "a_after": (18.0, 10.0),
}


def _static_components(size: int):
    yy, xx = torch.meshgrid(torch.arange(size), torch.arange(size), indexing="ij")
    xx = xx.float()
    yy = yy.float()
    profile = torch.exp(-((xx - size / 2) ** 2 + (yy - size / 2) ** 2) / (2 * 6.0 ** 2))
    generator = torch.Generator().manual_seed(20261230)
    texture = 0.08 + 0.35 * torch.rand((size, size), generator=generator)
    return profile, texture


def scene_at(scenario: str, time_ms: float, size: int, profile, texture):
    base = torch.full((1, size, size), 0.25, dtype=torch.float32)
    profile_3 = profile.unsqueeze(0)
    if scenario == "static_clean":
        scene = base.expand(3, -1, -1)
    elif scenario == "static_texture":
        scene = texture.unsqueeze(0).expand(3, -1, -1)
    elif scenario == "steady_localized_source":
        scene = (base + 0.30 * profile_3).expand(3, -1, -1)
    elif scenario == "gradual_global_drift":
        scale = 0.40 + 1.20 * (time_ms / 28.0)
        scene = (base * scale).expand(3, -1, -1)
    elif scenario == "gradual_localized_flicker":
        amplitude = 0.05 + 0.15 * (time_ms / 28.0)
        scene = (base + amplitude * profile_3).expand(3, -1, -1)
    elif scenario == "global_flicker_peak_at_probe":
        modulation = 1.0 + 0.60 * math.cos(2.0 * math.pi * (time_ms - 14.0) / 20.0)
        scene = (base * modulation).expand(3, -1, -1)
    elif scenario == "localized_flicker_peak_at_probe":
        modulation = 0.08 + 0.25 * (0.5 + 0.5 * math.cos(2.0 * math.pi * (time_ms - 14.0) / 20.0))
        scene = (base + modulation * profile_3).expand(3, -1, -1)
    elif scenario == "object_motion":
        scene = torch.full((3, size, size), 0.12, dtype=torch.float32)
        left = int(round(16.0 + 0.80 * time_ms))
        right = min(left + 10, size)
        left = max(0, min(left, size - 1))
        scene[:, size // 2 - 8:size // 2 + 8, left:right] += 0.60
    elif scenario == "camera_motion":
        shift = int(round(1.50 * time_ms))
        moving_texture = torch.roll(texture, shifts=shift, dims=1)
        scene = moving_texture.unsqueeze(0).expand(3, -1, -1)
    elif scenario == "transient_localized_pulse":
        pulse = math.exp(-0.5 * ((time_ms - 14.0) / 2.5) ** 2)
        scene = (base + (0.80 * pulse) * profile_3).expand(3, -1, -1)
    elif scenario == "clipped_highlight":
        scene = base.expand(3, -1, -1).clone()
        scene[:, size // 4:3 * size // 4, size // 4:3 * size // 4] += 20.0
    elif scenario == "low_snr":
        scene = torch.full((3, size, size), 1e-4, dtype=torch.float32)
    elif scenario == "fully_saturated":
        scene = torch.full((3, size, size), 20.0, dtype=torch.float32)
    else:
        raise KeyError(f"Unknown scenario: {scenario}")
    return scene.clamp_min(0.0)


def temporal_average_scene(scenario: str, start_ms: float, exposure_ms: float, size: int, samples: int):
    profile, texture = _static_components(size)
    total = torch.zeros((3, size, size), dtype=torch.float32)
    for index in range(samples):
        sample_time = start_ms + (index + 0.5) * exposure_ms / samples
        total += scene_at(scenario, sample_time, size, profile, texture)
    return total / float(samples)


def build_scenario_captures(scenario: str, size: int = 64, temporal_samples: int = 24):
    if scenario not in SCENARIOS:
        raise KeyError(f"Unknown scenario: {scenario}")
    return {
        name: temporal_average_scene(scenario, start, duration, size, temporal_samples)
        for name, (start, duration) in CAPTURE_WINDOWS_MS.items()
    }


def _csv_bytes(rows, fieldnames):
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=fieldnames, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buffer.getvalue().encode("utf-8")


def run_one(captures, seed: int, reference_config=None, probe_config=None):
    reference_config = reference_config or SensorConfig(exposure_ms=10.0, gain=1.0, read_noise_electrons=3.0)
    probe_config = probe_config or SensorConfig(exposure_ms=8.0, gain=1.0, read_noise_electrons=3.0)
    seed_base = int(seed) * 3 + 1000
    a_before = simulate_sensor(captures["a_before"], reference_config, add_noise=True, seed=seed_base)
    probe = simulate_sensor(captures["probe"], probe_config, add_noise=True, seed=seed_base + 1)
    a_after = simulate_sensor(captures["a_after"], reference_config, add_noise=True, seed=seed_base + 2)

    analyzer = AbaProbeAnalyzer()
    bracket = analyzer.analyze(
        a_before, probe, a_after, reference_config, probe_config,
        interpolation_fraction=0.5,
    )
    pairwise = ProbeConsistencyDetector()
    before_probe = pairwise.detect(a_before, probe, reference_config, probe_config)
    after_probe = pairwise.detect(a_after, probe, reference_config, probe_config)

    return {
        "a1_b_status": before_probe["physical_consistency"],
        "a2_b_status": after_probe["physical_consistency"],
        "aba_status": bracket["physical_consistency"],
        "aba_violation_fraction": bracket["violation_fraction"],
        "aba_valid_fraction": bracket["valid_fraction"],
        "aba_valid_pixel_count": bracket["valid_pixel_count"],
        "reference_drift_fraction": bracket["reference_drift_fraction"],
        "median_abs_z": bracket["median_abs_z"],
        "p95_abs_z": bracket["p95_abs_z"],
        "a1_b_violation_fraction": before_probe["violation_fraction"],
        "a2_b_violation_fraction": after_probe["violation_fraction"],
        "max_saturation_ratio": max(
            a_before["saturation_ratio"], probe["saturation_ratio"], a_after["saturation_ratio"]
        ),
        "max_adc_clip_ratio": max(
            a_before["adc_clip_ratio"], probe["adc_clip_ratio"], a_after["adc_clip_ratio"]
        ),
    }


def run_sweep(seeds: int, size: int, temporal_samples: int):
    rows = []
    for scenario_index, scenario in enumerate(SCENARIOS):
        captures = build_scenario_captures(scenario, size, temporal_samples)
        for seed in range(seeds):
            result = run_one(captures, seed + scenario_index * 100000)
            rows.append({"scenario": scenario, "seed": seed, **result})
    return rows


def summarize(rows):
    grouped = defaultdict(list)
    for row in rows:
        grouped[row["scenario"]].append(row)
    summary = []
    for scenario, values in grouped.items():
        count = len(values)
        summary.append({
            "scenario": scenario,
            "seeds": count,
            "a1_b_consistent": sum(v["a1_b_status"] == "CONSISTENT" for v in values),
            "a1_b_inconsistent": sum(v["a1_b_status"] == "INCONSISTENT" for v in values),
            "a1_b_indeterminate": sum(v["a1_b_status"] == "INDETERMINATE" for v in values),
            "a2_b_consistent": sum(v["a2_b_status"] == "CONSISTENT" for v in values),
            "a2_b_inconsistent": sum(v["a2_b_status"] == "INCONSISTENT" for v in values),
            "a2_b_indeterminate": sum(v["a2_b_status"] == "INDETERMINATE" for v in values),
            "aba_consistent": sum(v["aba_status"] == "CONSISTENT" for v in values),
            "aba_inconsistent": sum(v["aba_status"] == "INCONSISTENT" for v in values),
            "aba_indeterminate": sum(v["aba_status"] == "INDETERMINATE" for v in values),
            "mean_aba_violation_fraction": sum(v["aba_violation_fraction"] for v in values) / count,
            "mean_aba_valid_fraction": sum(v["aba_valid_fraction"] for v in values) / count,
            "mean_reference_drift_fraction": sum(v["reference_drift_fraction"] for v in values) / count,
            "mean_a1_b_violation_fraction": sum(v["a1_b_violation_fraction"] for v in values) / count,
            "mean_a2_b_violation_fraction": sum(v["a2_b_violation_fraction"] for v in values) / count,
            "max_saturation_ratio": max(v["max_saturation_ratio"] for v in values),
            "max_adc_clip_ratio": max(v["max_adc_clip_ratio"] for v in values),
        })
    return summary


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seeds", type=int, default=100)
    parser.add_argument("--size", type=int, default=64)
    parser.add_argument("--temporal-samples", type=int, default=24)
    parser.add_argument("--torch-threads", type=int, default=1)
    parser.add_argument("--output-dir", type=Path, default=Path("results/apsv_01b"))
    args = parser.parse_args()
    if args.seeds < 1 or args.size < 16 or args.temporal_samples < 2 or args.torch_threads < 1:
        parser.error("--seeds >= 1, --size >= 16, --temporal-samples >= 2, and --torch-threads >= 1 are required")
    torch.set_num_threads(args.torch_threads)

    rows = run_sweep(args.seeds, args.size, args.temporal_samples)
    summary = summarize(rows)
    raw_fields = [
        "scenario", "seed", "a1_b_status", "a2_b_status", "aba_status",
        "aba_violation_fraction", "aba_valid_fraction", "aba_valid_pixel_count",
        "reference_drift_fraction", "median_abs_z", "p95_abs_z",
        "a1_b_violation_fraction", "a2_b_violation_fraction",
        "max_saturation_ratio", "max_adc_clip_ratio",
    ]
    summary_fields = list(summary[0].keys())
    args.output_dir.mkdir(parents=True, exist_ok=True)
    raw = _csv_bytes(rows, raw_fields)
    (args.output_dir / "APSV-01B_aba_seed_sweep_raw.csv.gz").write_bytes(
        gzip.compress(raw, compresslevel=9, mtime=0)
    )
    (args.output_dir / "APSV-01B_aba_seed_sweep_summary.csv").write_bytes(
        _csv_bytes(summary, summary_fields)
    )
    print(f"python={platform.python_version()} torch={torch.__version__}")
    print(f"scenarios={len(SCENARIOS)} seeds_per_scenario={args.seeds} raw_records={len(rows)}")
    for row in summary:
        print(row)


if __name__ == "__main__":
    main()
