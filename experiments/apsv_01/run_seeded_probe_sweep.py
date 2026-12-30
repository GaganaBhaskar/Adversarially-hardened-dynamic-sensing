"""Reproduce the APSV-01A synthetic active-probe seed sweep.

Run from the repository root:
    PYTHONPATH=src python experiments/apsv_01/run_seeded_probe_sweep.py

The script writes one row per scenario/seed and an aggregated summary. The
scenarios are controlled synthetic inputs, not physical camera measurements.
"""

from __future__ import annotations

import argparse
import csv
import gzip
from collections import defaultdict
from pathlib import Path

import torch

from ahds.module2_sensor.sensor_simulator import SensorConfig, simulate_sensor
from ahds.module3_dynamic_sensing.active_probe import ActiveProbeController
from ahds.module4_anomaly_detection.probe_consistency_detector import ProbeConsistencyDetector


def build_scenarios(size: int = 64):
    scene = torch.full((3, size, size), 0.25, dtype=torch.float32)
    yy, xx = torch.meshgrid(
        torch.arange(size), torch.arange(size), indexing="ij"
    )
    profile = torch.exp(
        -((xx - size // 2) ** 2 + (yy - size // 2) ** 2).float()
        / (2 * 6.0 ** 2)
    )
    localized = profile.unsqueeze(0)
    return {
        "static_clean": (scene, scene),
        "steady_localized_illumination": (
            scene + 1.5 * localized,
            scene + 1.5 * localized,
        ),
        "modulated_localized_illumination": (
            scene + 0.5 * localized,
            scene + 1.5 * localized,
        ),
        # A deliberate benign confounder: changing scene illumination also
        # violates the stationary-scene assumption and must not be called attack.
        "global_illumination_flicker_confounder": (scene, scene * 1.5),
    }


def run_sweep(seeds: int, size: int):
    reference_config = SensorConfig(
        exposure_ms=10.0,
        gain=1.0,
        read_noise_electrons=3.0,
    )
    plan = ActiveProbeController().plan_probe(reference_config)
    detector = ProbeConsistencyDetector()
    scenarios = build_scenarios(size)

    rows = []
    for scenario_name, (reference_scene, probe_scene) in scenarios.items():
        for seed in range(seeds):
            reference_result = simulate_sensor(
                reference_scene,
                reference_config,
                add_noise=True,
                seed=2 * seed + 1000,
            )
            probe_result = simulate_sensor(
                probe_scene,
                plan.probe_config,
                add_noise=True,
                seed=2 * seed + 1001,
            )
            result = detector.detect(
                reference_result,
                probe_result,
                reference_config,
                plan.probe_config,
            )
            rows.append({
                "scenario": scenario_name,
                "seed": seed,
                "physical_consistency": result["physical_consistency"],
                "violation_fraction": result["violation_fraction"],
                "valid_fraction": result["valid_fraction"],
                "valid_pixel_count": result["valid_pixel_count"],
                "median_abs_z": result["median_abs_z"],
                "p95_abs_z": result["p95_abs_z"],
            })
    return rows


def write_csv(path: Path, rows, fieldnames):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def summarize(rows):
    grouped = defaultdict(list)
    for row in rows:
        grouped[row["scenario"]].append(row)

    summary = []
    for scenario, values in grouped.items():
        count = len(values)
        consistent = sum(v["physical_consistency"] == "CONSISTENT" for v in values)
        inconsistent = sum(v["physical_consistency"] == "INCONSISTENT" for v in values)
        indeterminate = sum(v["physical_consistency"] == "INDETERMINATE" for v in values)
        summary.append({
            "scenario": scenario,
            "seeds": count,
            "consistent_count": consistent,
            "inconsistent_count": inconsistent,
            "indeterminate_count": indeterminate,
            "mean_violation_fraction": sum(v["violation_fraction"] for v in values) / count,
            "min_violation_fraction": min(v["violation_fraction"] for v in values),
            "max_violation_fraction": max(v["violation_fraction"] for v in values),
        })
    return summary


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seeds", type=int, default=100)
    parser.add_argument("--size", type=int, default=64)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("results/apsv_01"),
    )
    args = parser.parse_args()
    if args.seeds < 1 or args.size < 8:
        parser.error("--seeds must be >= 1 and --size must be >= 8")

    rows = run_sweep(args.seeds, args.size)
    summary = summarize(rows)
    write_csv(
        args.output_dir / "APSV-01A_seed_sweep_raw.csv",
        rows,
        [
            "scenario", "seed", "physical_consistency", "violation_fraction",
            "valid_fraction", "valid_pixel_count", "median_abs_z", "p95_abs_z",
        ],
    )
    raw_path = args.output_dir / "APSV-01A_seed_sweep_raw.csv"
    compressed_path = args.output_dir / "APSV-01A_seed_sweep_raw.csv.gz"
    raw_bytes = raw_path.read_bytes()
    compressed_path.write_bytes(gzip.compress(raw_bytes, compresslevel=9, mtime=0))
    write_csv(
        args.output_dir / "APSV-01A_seed_sweep_summary.csv",
        summary,
        [
            "scenario", "seeds", "consistent_count", "inconsistent_count",
            "indeterminate_count", "mean_violation_fraction",
            "min_violation_fraction", "max_violation_fraction",
        ],
    )
    print(f"rows={len(rows)}")
    for row in summary:
        print(row)


if __name__ == "__main__":
    main()
