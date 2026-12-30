"""Retrospective APSV observability alignment against existing M5 traces.

This script does not rerun or modify M5. It reconstructs the M1 scene for each
recorded frame and evaluates the APSV-01C observability classes at the exposure
and gain already selected by each M5 strategy.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import random
import statistics
from dataclasses import replace
from pathlib import Path

import torch

from ahds.module2_sensor.sensor_simulator import SensorConfig
from ahds.module4_anomaly_detection.observability_analyzer import PixelObservabilityAnalyzer

DEFAULT_TRIAL_IDS = (
    "R17_seed_42", "R17_seed_123", "R17_seed_2026",
    "R18_seed_42", "R18_seed_123", "R18_seed_2026",
    "R20_seed_42", "R20_seed_123", "R20_seed_2026",
)


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def summarize_scene(
    scene: torch.Tensor,
    config: SensorConfig,
    analyzer: PixelObservabilityAnalyzer,
    sample_stride: int = 2,
) -> dict:
    """Summarize one scene using the APSV-01C analyzer on a fixed pixel grid."""
    if sample_stride < 1:
        raise ValueError("sample_stride must be >= 1")
    sampled = scene[:, ::sample_stride, ::sample_stride].contiguous()
    evaluated = analyzer.evaluate_config(sampled, config)
    summary = evaluated["summary"]
    clip_map = evaluated["clip_probability_map"]
    return {
        "reliable_fraction": float(summary["reliable_fraction"]),
        "recoverable_only_fraction": float(summary["recoverable_fraction"]),
        "unobservable_fraction": float(summary["unobservable_fraction"]),
        "predicted_clip_risk_1pct_fraction": float((clip_map > 0.01).double().mean().item()),
        "predicted_clip_risk_5pct_fraction": float((clip_map > 0.05).double().mean().item()),
        "mean_snr": float(summary["mean_snr"]),
        "mean_relative_quantization_sigma": float(summary["mean_relative_quantization_sigma"]),
    }


def _pearson(rows: list[dict], x_key: str, y_key: str) -> dict:
    pairs = [
        (float(row[x_key]), float(row[y_key]))
        for row in rows
        if row.get(x_key) is not None and row.get(y_key) is not None
    ]
    if len(pairs) < 3:
        return {"n": len(pairs), "r": None}
    xs, ys = zip(*pairs)
    mean_x, mean_y = statistics.mean(xs), statistics.mean(ys)
    sum_xx = sum((x - mean_x) ** 2 for x in xs)
    sum_yy = sum((y - mean_y) ** 2 for y in ys)
    sum_xy = sum((x - mean_x) * (y - mean_y) for x, y in pairs)
    if sum_xx <= 0 or sum_yy <= 0:
        return {"n": len(pairs), "r": None}
    return {"n": len(pairs), "r": sum_xy / (sum_xx * sum_yy) ** 0.5}


def _cluster_bootstrap(
    rows: list[dict], x_key: str, y_key: str, reps: int = 2000, seed: int = 0xA51D2026
) -> dict:
    groups: dict[str, list[dict]] = {}
    for row in rows:
        groups.setdefault(str(row["trial_id"]), []).append(row)
    trial_ids = sorted(groups)
    if len(trial_ids) < 2:
        return {"lower_95": None, "upper_95": None, "replicates": 0, "clusters": len(trial_ids)}
    rng = random.Random(seed)
    values = []
    for _ in range(reps):
        sample = []
        for _ in trial_ids:
            sample.extend(groups[rng.choice(trial_ids)])
        value = _pearson(sample, x_key, y_key)["r"]
        if value is not None:
            values.append(value)
    values.sort()
    if not values:
        return {"lower_95": None, "upper_95": None, "replicates": 0, "clusters": len(trial_ids)}
    return {
        "lower_95": values[int(0.025 * (len(values) - 1))],
        "upper_95": values[int(0.975 * (len(values) - 1))],
        "replicates": len(values),
        "clusters": len(trial_ids),
        "method": "trial-cluster bootstrap",
    }


def _mean(rows: list[dict], key: str) -> float | None:
    values = [float(row[key]) for row in rows if row.get(key) is not None]
    return statistics.mean(values) if values else None


def _group_summary(rows: list[dict], group_keys: tuple[str, ...]) -> list[dict]:
    groups: dict[tuple, list[dict]] = {}
    for row in rows:
        groups.setdefault(tuple(row[key] for key in group_keys), []).append(row)
    metrics = (
        "applied_exposure_ms",
        "clean_unobservable_fraction",
        "observed_unobservable_fraction",
        "observed_predicted_clip_risk_1pct_fraction",
        "m5_censored_ratio",
        "m5_full_reference_mae",
        "m5_full_radiance_reconstruction_mae",
        "m5_full_clean_radiance_reconstruction_mae",
    )
    output = []
    for key, group in sorted(groups.items()):
        item = dict(zip(group_keys, key))
        item["n_frames"] = len(group)
        for metric in metrics:
            item[f"mean_{metric}"] = _mean(group, metric)
        output.append(item)
    return output


def analyze_trial_document(
    document: dict,
    trial_id: str,
    source_path: Path,
    analyzer: PixelObservabilityAnalyzer,
    base_config: SensorConfig,
    sample_stride: int = 2,
) -> tuple[list[dict], dict]:
    """Convert one archived M5 trial JSON into APSV/M5 per-frame rows."""
    spec = document["scenario_spec"]
    result = document["result"]
    if not spec.get("noise_enabled", False):
        raise ValueError(f"Refusing noise-disabled M5 trial: {trial_id}")
    if spec.get("scenario_id") not in {"R17", "R18", "R20"}:
        raise ValueError(f"Trial outside the preregistered APSV-01D subset: {trial_id}")

    # Import lazily so the metric helpers remain independently unit-testable.
    from experiments.module5.robustness_scenarios import RobustnessScenario

    scenario = RobustnessScenario(spec)
    regional = {
        (row["strategy"], int(row["frame"])): row
        for row in result["regional_metrics"]
        if row["region"] == "full"
    }
    output = []
    for frame_record in result["frames"]:
        frame_index = int(frame_record["frame"])
        frame_data = scenario.frame(frame_index)
        config = replace(
            base_config,
            exposure_ms=float(frame_record["applied_exposure_ms"]),
            gain=float(frame_record["gain"]),
        )
        clean = summarize_scene(frame_data.benign_scene, config, analyzer, sample_stride)
        observed = summarize_scene(frame_data.observed_scene, config, analyzer, sample_stride)
        m5 = regional[(frame_record["strategy"], frame_index)]
        sampled_height = frame_data.benign_scene[:, ::sample_stride, ::sample_stride].shape[-2]
        sampled_width = frame_data.benign_scene[:, ::sample_stride, ::sample_stride].shape[-1]
        output.append({
            "trial_id": trial_id,
            "scenario_id": spec["scenario_id"],
            "scenario_name": spec["name"],
            "seed": int(result["seed"]),
            "event_type": spec["event_type"],
            "illumination": spec["illumination"],
            "noise_enabled": True,
            "strategy": frame_record["strategy"],
            "frame": frame_index,
            "phase": frame_record["phase"],
            "event_active": bool(frame_data.disturbance_active or frame_data.benign_event_active),
            "applied_exposure_ms": config.exposure_ms,
            "gain": config.gain,
            "sample_stride": sample_stride,
            "sample_pixels": int(sampled_height * sampled_width),
            "clean_reliable_fraction": clean["reliable_fraction"],
            "clean_recoverable_only_fraction": clean["recoverable_only_fraction"],
            "clean_unobservable_fraction": clean["unobservable_fraction"],
            "observed_reliable_fraction": observed["reliable_fraction"],
            "observed_recoverable_only_fraction": observed["recoverable_only_fraction"],
            "observed_unobservable_fraction": observed["unobservable_fraction"],
            "observed_predicted_clip_risk_1pct_fraction": observed["predicted_clip_risk_1pct_fraction"],
            "observed_predicted_clip_risk_5pct_fraction": observed["predicted_clip_risk_5pct_fraction"],
            "observed_mean_snr": observed["mean_snr"],
            "observed_mean_relative_quantization_sigma": observed["mean_relative_quantization_sigma"],
            "m5_censored_ratio": float(frame_record["censored_ratio"]),
            "m5_adc_clipping_ratio": float(frame_record["adc_clipping_ratio"]),
            "m5_saturation_ratio": float(frame_record["saturation_ratio"]),
            "m5_full_valid_observation_coverage": float(m5["valid_observation_coverage"]),
            "m5_full_clean_valid_coverage": float(m5["clean_valid_coverage"]),
            "m5_full_reference_mae": float(m5["reference_mae"]),
            "m5_full_radiance_reconstruction_mae": float(m5["radiance_reconstruction_mae"]),
            "m5_full_clean_radiance_reconstruction_mae": float(m5["clean_radiance_reconstruction_mae"]),
        })
    audit = {
        "trial_id": trial_id,
        "scenario_id": spec["scenario_id"],
        "seed": int(result["seed"]),
        "noise_enabled": True,
        "frame_rows": len(output),
        "source_file": str(source_path),
        "source_file_sha256": _sha256(source_path),
    }
    return output, audit


def run(args: argparse.Namespace) -> dict:
    source_dir = Path(args.source_dir)
    output_dir = Path(args.output_dir)
    if output_dir.exists() and any(output_dir.iterdir()):
        raise FileExistsError(f"Refusing to overwrite non-empty output directory: {output_dir}")
    output_dir.mkdir(parents=True, exist_ok=True)

    torch.set_num_threads(args.torch_threads)
    analyzer = PixelObservabilityAnalyzer()
    base_config = SensorConfig()
    rows: list[dict] = []
    trial_audit = []
    for trial_id in args.trial_ids:
        source_path = source_dir / f"{trial_id}.json"
        document = json.loads(source_path.read_text(encoding="utf-8"))
        trial_rows, audit = analyze_trial_document(
            document, trial_id, source_path, analyzer, base_config, args.sample_stride
        )
        rows.extend(trial_rows)
        trial_audit.append(audit)

    pairs = (
        ("observed_unobservable_fraction", "m5_censored_ratio"),
        ("observed_predicted_clip_risk_1pct_fraction", "m5_censored_ratio"),
        ("clean_unobservable_fraction", "m5_full_clean_radiance_reconstruction_mae"),
        ("observed_unobservable_fraction", "m5_full_radiance_reconstruction_mae"),
        ("observed_unobservable_fraction", "m5_full_reference_mae"),
        ("observed_reliable_fraction", "m5_full_valid_observation_coverage"),
    )
    overall = []
    for x_key, y_key in pairs:
        item = {"x": x_key, "y": y_key, **_pearson(rows, x_key, y_key)}
        item.update(_cluster_bootstrap(rows, x_key, y_key, args.bootstrap_reps))
        overall.append(item)

    by_phase = {}
    for phase in ("clean", "disturbance", "recovery"):
        group = [row for row in rows if row["phase"] == phase]
        by_phase[phase] = {
            "n": len(group),
            "clip_risk_vs_censored": _pearson(group, "observed_predicted_clip_risk_1pct_fraction", "m5_censored_ratio"),
            "observed_unobservable_vs_radiance_mae": _pearson(group, "observed_unobservable_fraction", "m5_full_radiance_reconstruction_mae"),
            "clean_unobservable_vs_clean_mae": _pearson(group, "clean_unobservable_fraction", "m5_full_clean_radiance_reconstruction_mae"),
        }
    by_scenario = {}
    for scenario_id in ("R17", "R18", "R20"):
        group = [row for row in rows if row["scenario_id"] == scenario_id]
        by_scenario[scenario_id] = {
            "n": len(group),
            "clip_risk_vs_censored": _pearson(group, "observed_predicted_clip_risk_1pct_fraction", "m5_censored_ratio"),
            "observed_unobservable_vs_radiance_mae": _pearson(group, "observed_unobservable_fraction", "m5_full_radiance_reconstruction_mae"),
        }

    differences = [row["observed_predicted_clip_risk_1pct_fraction"] - row["m5_censored_ratio"] for row in rows]
    correlations = {
        "task_id": "APSV-01D",
        "n_frames": len(rows),
        "n_trials": len(trial_audit),
        "overall": overall,
        "by_phase": by_phase,
        "by_scenario": by_scenario,
        "clip_risk_error": {
            "n": len(differences),
            "bias": statistics.mean(differences),
            "mae": statistics.mean(abs(value) for value in differences),
            "rmse": statistics.mean(value * value for value in differences) ** 0.5,
            "within_1_percentage_point": sum(abs(value) <= 0.01 for value in differences) / len(differences),
            "within_5_percentage_points": sum(abs(value) <= 0.05 for value in differences) / len(differences),
        },
        "interpretation_notes": [
            "The near-perfect clip-risk/censoring agreement is a model-consistency check, not independent validation: both use the same M2 assumptions and reconstructed scene.",
            "Pooled observability/MAE associations are phase-confounded; the disturbance-only association between observed unobservable fraction and radiance reconstruction MAE must be interpreted separately.",
            "APSV reliable-class fraction is not equivalent to M5 valid-observation coverage.",
        ],
    }

    strategy_summary = _group_summary(rows, ("scenario_id", "strategy"))
    phase_summary = _group_summary(rows, ("phase", "strategy"))
    outputs = {
        "APSV-01D_M5_frame_alignment.csv": rows,
        "APSV-01D_M5_strategy_scenario_summary.csv": strategy_summary,
        "APSV-01D_M5_phase_strategy_summary.csv": phase_summary,
    }
    for filename, table in outputs.items():
        with (output_dir / filename).open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(table[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(table)
    (output_dir / "APSV-01D_M5_correlations.json").write_text(
        json.dumps(correlations, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )

    source_code_paths = (
        Path("src/ahds/module1_environment/optical_environment.py"),
        Path("src/ahds/module1_environment/optical_scenarios.py"),
        Path("src/ahds/module2_sensor/sensor_simulator.py"),
        Path("src/ahds/module4_anomaly_detection/observability_analyzer.py"),
        Path("experiments/module5/robustness_scenarios.py"),
    )
    source_code_audit = [
        {"path": str(path), "sha256": _sha256(path)}
        for path in source_code_paths if path.is_file()
    ]
    input_audit = {
        "task_id": "APSV-01D",
        "source_trial_files": trial_audit,
        "source_code_files": source_code_audit,
        "sample_stride": args.sample_stride,
        "sampled_pixels_per_frame": rows[0]["sample_pixels"],
        "joined_region": "full",
        "controller_rerun": False,
        "m5_controller_modified": False,
        "m6_training": False,
        "independent_test_accessed": False,
    }
    (output_dir / "APSV-01D_INPUT_AUDIT.json").write_text(
        json.dumps(input_audit, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    run_summary = {
        "task_id": "APSV-01D",
        "source_trial_count": len(trial_audit),
        "scenario_families": sorted({row["scenario_id"] for row in rows}),
        "seeds": sorted({row["seed"] for row in rows}),
        "noise_enabled": True,
        "strategy_count": len({row["strategy"] for row in rows}),
        "frame_rows": len(rows),
        "trial_ids": [item["trial_id"] for item in trial_audit],
        "bootstrap_reps": args.bootstrap_reps,
        "sample_stride": args.sample_stride,
        "sampled_pixels_per_frame": rows[0]["sample_pixels"],
        "method": "Retrospective model-based observability fractions from M1 scene generation and APSV-01C M2 equations, joined to existing M5 full-region frame metrics.",
        "controller_rerun": False,
        "controller_modified": False,
        "m6_training": False,
        "independent_test_accessed": False,
    }
    (output_dir / "APSV-01D_RUN_SUMMARY.json").write_text(
        json.dumps(run_summary, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    files = sorted(path for path in output_dir.iterdir() if path.is_file())
    manifest = "".join(f"{_sha256(path)}  {path.name}\n" for path in files)
    (output_dir / "APSV-01D_SHA256SUMS.txt").write_text(manifest, encoding="utf-8")
    return run_summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", default="results/module5/multi_scenario_robustness/trials")
    parser.add_argument("--output-dir", default="results/apsv_01d/run_01")
    parser.add_argument("--trial-ids", nargs="+", default=list(DEFAULT_TRIAL_IDS))
    parser.add_argument("--sample-stride", type=int, default=2)
    parser.add_argument("--bootstrap-reps", type=int, default=2000)
    parser.add_argument("--torch-threads", type=int, default=1)
    args = parser.parse_args()
    print(json.dumps(run(args), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
