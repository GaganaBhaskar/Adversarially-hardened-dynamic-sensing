"""Run APSV-01C per-pixel observability envelope experiments.

The study evaluates 40 M3 exposure/gain configurations (1--30 ms, gain 1--3)
using an offline M1 scene-intensity proxy and the unchanged M2 sensor model.
It includes synthetic dynamic-range controls, separately grouped real-RAW-derived
texture proxies, and Monte Carlo checks against M2. It does not estimate scene
radiance from a live capture and does not integrate with M5/M6.

Example:
  PYTHONPATH=src python experiments/apsv_01/run_observability_sweep.py \
    --archive-dir /mnt/data/apsv-phyval-01c --output-dir results/apsv_01c
"""

from __future__ import annotations

import argparse
import csv
import gzip
import io
import json
import math
from pathlib import Path
import statistics
from statistics import NormalDist
from zipfile import ZipFile, ZIP_DEFLATED, ZipInfo

import numpy as np
import torch

from ahds.module2_sensor.sensor_simulator import SensorConfig, simulate_sensor
from ahds.module4_anomaly_detection.observability_analyzer import (
    PixelObservabilityAnalyzer,
    ObservabilityThresholds,
)
from experiments.apsv_01.run_real_raw_proxy_study import (
    bayer_mosaic_to_intensity_proxy,
    load_calibration_proxy_frames,
)


EXPOSURES_MS = (1, 2, 4, 8, 10, 15, 20, 30)
GAINS = (1, 1.5, 2, 2.5, 3)
REAL_PROXY_SCALES = (
    ("very_low", 0.01),
    ("low", 0.1),
    ("nominal_proxy_scale", 1.0),
    ("bright_clipping_stress", 300.0),
)
MODEL_STRATA = (
    ("nominal", 100.0, 3.0),
    ("conversion_low", 50.0, 3.0),
    ("conversion_high", 150.0, 3.0),
    ("read_noise_low", 100.0, 1.0),
    ("read_noise_high", 100.0, 5.0),
)


def build_synthetic_scenes(size: int = 64) -> dict[str, torch.Tensor]:
    yy, xx = torch.meshgrid(torch.arange(size), torch.arange(size), indexing="ij")
    x = xx.float() / max(size - 1, 1)
    y = yy.float() / max(size - 1, 1)
    gradient = (0.0001 + 0.02 * x).unsqueeze(0).repeat(3, 1, 1)

    generator = torch.Generator().manual_seed(20261230)
    texture = 0.02 + 0.45 * torch.rand((1, size, size), generator=generator)
    texture = texture.repeat(3, 1, 1)

    mixed = torch.zeros((1, size, size), dtype=torch.float32)
    band_values = (0.0002, 0.003, 0.03, 0.3, 3.0, 30.0, 150.0, 300.0)
    band_width = max(size // len(band_values), 1)
    for index, value in enumerate(band_values):
        start = index * band_width
        end = size if index == len(band_values) - 1 else min((index + 1) * band_width, size)
        mixed[:, :, start:end] = value
    mixed = mixed.repeat(3, 1, 1)

    highlight = torch.full((1, size, size), 0.08, dtype=torch.float32)
    highlight[:, size // 4:3 * size // 4, size // 4:3 * size // 4] = 120.0
    highlight = highlight.repeat(3, 1, 1)

    return {
        "uniform_dark": torch.full((3, size, size), 0.002, dtype=torch.float32),
        "dark_gradient": gradient,
        "midtone_texture": texture,
        "mixed_dynamic_range": mixed,
        "highlight_stress": highlight,
        "uniform_bright": torch.full((3, size, size), 50.0, dtype=torch.float32),
    }


def _config_id(exposure_ms: float, gain: float) -> str:
    return f"t{exposure_ms:g}_g{gain:g}"


def _csv_text(rows: list[dict]) -> str:
    if not rows:
        raise ValueError("Refusing to write an empty result table.")
    fields = list(dict.fromkeys(key for row in rows for key in row))
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buffer.getvalue()


def _write_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(_csv_text(rows), encoding="utf-8")


def _write_gzip_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = _csv_text(rows).encode("utf-8")
    with path.open("wb") as handle:
        with gzip.GzipFile(filename="", mode="wb", fileobj=handle, mtime=0, compresslevel=9) as gz:
            gz.write(payload)


def _write_deterministic_npz(path: Path, arrays: dict[str, np.ndarray]) -> None:
    """Write an NPZ with fixed ZIP timestamps and stable key order."""
    if not arrays:
        raise ValueError("Refusing to write an empty pixel-map archive.")
    path.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(path, "w", compression=ZIP_DEFLATED, compresslevel=9) as archive:
        for name in sorted(arrays):
            buffer = io.BytesIO()
            np.save(buffer, arrays[name], allow_pickle=False)
            info = ZipInfo(f"{name}.npy", date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = ZIP_DEFLATED
            info.create_system = 3
            info.external_attr = 0o600 << 16
            archive.writestr(info, buffer.getvalue(), compress_type=ZIP_DEFLATED, compresslevel=9)


def _mean_std(values: list[float]) -> tuple[float, float]:
    if not values:
        return float("nan"), float("nan")
    mean = statistics.fmean(values)
    std = statistics.pstdev(values) if len(values) > 1 else 0.0
    return mean, std


def run_synthetic_sweep(analyzer: PixelObservabilityAnalyzer, size: int = 64):
    config_rows = []
    reachability_rows = []
    pixel_arrays = {}
    scenes = build_synthetic_scenes(size)
    for scene_name, scene in scenes.items():
        for stratum_name, conversion, read_noise in MODEL_STRATA:
            base = SensorConfig(
                exposure_ms=10.0,
                gain=1.0,
                electrons_per_unit_ms=conversion,
                full_well_electrons=10000.0,
                read_noise_electrons=read_noise,
                adc_bits=12,
            )
            configs = analyzer.build_config_grid(base, EXPOSURES_MS, GAINS)
            result = analyzer.analyze_grid(scene, configs, include_maps=True)
            pixel_key = f"{scene_name}__{stratum_name}"
            pixel_arrays[f"{pixel_key}__config_classes"] = result["class_maps"].cpu().numpy().astype(np.uint8)
            pixel_arrays[f"{pixel_key}__reachable_class"] = result["reachable_class_map"].cpu().numpy().astype(np.uint8)
            for item in result["configuration_summaries"]:
                config_rows.append({
                    "scene": scene_name,
                    "model_stratum": stratum_name,
                    "electrons_per_unit_ms_assumed": conversion,
                    "read_noise_electrons_assumed": read_noise,
                    "config_id": _config_id(item["exposure_ms"], item["gain"]),
                    **item,
                })
            reachability_rows.append({
                "scene": scene_name,
                "model_stratum": stratum_name,
                "electrons_per_unit_ms_assumed": conversion,
                "read_noise_electrons_assumed": read_noise,
                **result["reachable_summary"],
            })
    return config_rows, reachability_rows, pixel_arrays


def run_real_proxy_sweep(
    analyzer: PixelObservabilityAnalyzer,
    archive_dir: Path,
):
    frames, input_audit = load_calibration_proxy_frames(archive_dir)
    nominal = SensorConfig(
        exposure_ms=10.0,
        gain=1.0,
        electrons_per_unit_ms=100.0,
        full_well_electrons=10000.0,
        read_noise_electrons=3.0,
        adc_bits=12,
    )
    configs = analyzer.build_config_grid(nominal, EXPOSURES_MS, GAINS)
    config_accumulator: dict[tuple, dict[str, list[float]]] = {}
    reach_accumulator: dict[tuple, dict[str, list[float]]] = {}
    private_config_rows = []
    private_reach_rows = []
    pixel_arrays = {}
    image_counts: dict[str, int] = {"sequence_1": 0, "sequence_2": 0}

    metric_names = (
        "reliable_fraction", "recoverable_fraction", "unobservable_fraction",
        "mean_snr", "mean_clip_probability", "max_clip_probability",
        "mean_relative_quantization_sigma", "mean_expected_electrons",
    )
    reach_names = (
        "reliable_reachable_fraction", "recoverable_only_reachable_fraction",
        "unobservable_across_grid_fraction",
    )

    for image_index, ((sequence, frame_ordinal), normalized_mosaic) in enumerate(sorted(frames.items()), 1):
        image_counts[sequence] += 1
        proxy = bayer_mosaic_to_intensity_proxy(normalized_mosaic)
        for scale_name, scale in REAL_PROXY_SCALES:
            # The scale is a synthetic multiplier on a native-DN-derived
            # intensity proxy; it is not an exposure or radiance calibration.
            scene = proxy * float(scale)
            result = analyzer.analyze_grid(
                scene, configs, include_quantiles=False, include_maps=True
            )
            rkey = (sequence, scale_name, scale)
            if rkey not in reach_accumulator:
                reach_accumulator[rkey] = {name: [] for name in reach_names}
            for name in reach_names:
                reach_accumulator[rkey][name].append(
                    float(result["reachable_summary"][name])
                )
            private_reach_rows.append({
                "sequence": sequence,
                "anonymous_frame_ordinal": frame_ordinal,
                "proxy_scale_stratum": scale_name,
                "proxy_scale_multiplier": scale,
                **result["reachable_summary"],
            })
            pixel_key = f"{sequence}__frame_{frame_ordinal:03d}__{scale_name}"
            pixel_arrays[f"{pixel_key}__config_classes"] = result["class_maps"].cpu().numpy().astype(np.uint8)
            pixel_arrays[f"{pixel_key}__reachable_class"] = result["reachable_class_map"].cpu().numpy().astype(np.uint8)
            for item in result["configuration_summaries"]:
                key = (
                    sequence, scale_name, scale,
                    float(item["exposure_ms"]), float(item["gain"]),
                )
                if key not in config_accumulator:
                    config_accumulator[key] = {name: [] for name in metric_names}
                for name in metric_names:
                    config_accumulator[key][name].append(float(item[name]))
                private_config_rows.append({
                    "sequence": sequence,
                    "anonymous_frame_ordinal": frame_ordinal,
                    "proxy_scale_stratum": scale_name,
                    "proxy_scale_multiplier": scale,
                    "config_id": _config_id(item["exposure_ms"], item["gain"]),
                    **item,
                })
        if image_index % 10 == 0:
            print(f"APSV-01C real-proxy images={image_index}/80", flush=True)

    config_rows = []
    for key in sorted(config_accumulator):
        sequence, scale_name, scale, exposure, gain = key
        metrics = config_accumulator[key]
        row = {
            "sequence": sequence,
            "sequence_exposure_group": "1/100 s" if sequence == "sequence_1" else "nominal 1/60 s",
            "proxy_scale_stratum": scale_name,
            "proxy_scale_multiplier": scale,
            "images": image_counts[sequence],
            "config_id": _config_id(exposure, gain),
            "exposure_ms": exposure,
            "gain": gain,
        }
        for name, values in metrics.items():
            mean, std = _mean_std(values)
            row[f"mean_{name}"] = mean
            row[f"std_{name}"] = std
        config_rows.append(row)

    reach_rows = []
    for key in sorted(reach_accumulator):
        sequence, scale_name, scale = key
        row = {
            "sequence": sequence,
            "sequence_exposure_group": "1/100 s" if sequence == "sequence_1" else "nominal 1/60 s",
            "proxy_scale_stratum": scale_name,
            "proxy_scale_multiplier": scale,
            "images": image_counts[sequence],
        }
        for name, values in reach_accumulator[key].items():
            mean, std = _mean_std(values)
            row[f"mean_{name}"] = mean
            row[f"std_{name}"] = std
        reach_rows.append(row)

    if image_counts != {"sequence_1": 40, "sequence_2": 40}:
        raise ValueError(f"Expected 40 + 40 approved calibration proxies, got {image_counts}")
    input_audit.update({
        "study": "APSV-01C per-pixel observability envelope",
        "proxy_replay_images_by_sequence": image_counts,
        "proxy_scale_strata": [
            {"name": name, "multiplier": value, "physical_radiance_claim": False}
            for name, value in REAL_PROXY_SCALES
        ],
        "m3_exposure_range_ms": [1.0, 30.0],
        "m3_gain_range": [1.0, 3.0],
        "configuration_count": len(configs),
        "sequence_aggregates_kept_separate": True,
        "per_image_rows_published": False,
        "pixel_maps_published": False,
        "private_per_image_metrics_preserved": True,
        "private_pixel_class_maps_preserved": True,
        "private_per_image_config_row_count": len(private_config_rows),
        "private_per_image_reachability_row_count": len(private_reach_rows),
        "private_pixel_map_array_count": len(pixel_arrays),
        "source_hash_values_published": False,
        "raw_dng_payloads_read_this_run": False,
        "validation_scenes_accessed": False,
        "independent_test_accessed": False,
    })
    return config_rows, reach_rows, input_audit, private_config_rows, private_reach_rows, pixel_arrays


def run_monte_carlo_validation(samples: int = 100000) -> list[dict]:
    """Compare analytic SNR/clip-risk approximations with unchanged M2 draws."""
    if samples < 20000:
        raise ValueError("Monte Carlo validation requires at least 20,000 samples per case.")
    rows = []
    analyzer = PixelObservabilityAnalyzer()
    torch.set_num_threads(1)

    for case_index, (mu, gain) in enumerate((
        (100.0, 1.0), (1000.0, 1.0), (2500.0, 1.0),
        (100.0, 3.0), (1000.0, 3.0), (2500.0, 3.0),
    )):
        config = SensorConfig(
            exposure_ms=10.0, gain=gain, electrons_per_unit_ms=100.0,
            full_well_electrons=10000.0, read_noise_electrons=3.0, adc_bits=12,
        )
        scene_value = mu / (config.exposure_ms * config.electrons_per_unit_ms)
        scene = torch.full((3, 1, samples), scene_value, dtype=torch.float32)
        seed = 610000 + case_index
        simulated = simulate_sensor(scene, config, add_noise=True, seed=seed)
        observed_e = simulated["normalized_output"].double() * (
            config.full_well_electrons / config.gain
        )
        empirical_mean = float(observed_e.mean().item())
        empirical_std = float(observed_e.std(unbiased=True).item())
        empirical_snr = empirical_mean / max(empirical_std, 1e-12)
        quant_step = config.full_well_electrons / (
            config.gain * ((2 ** config.adc_bits) - 1)
        )
        predicted_snr = mu / math.sqrt(
            mu + config.read_noise_electrons ** 2 + quant_step ** 2 / 12.0
        )
        clip_event = (
            simulated["saturated"]
            | simulated["adc_clipped"]
            | (simulated["normalized_output"] >= 1.0)
        )
        empirical_clip = float(clip_event.double().mean().item())
        expected = analyzer.evaluate_config(scene[:, :, :1], config)
        predicted_clip = float(expected["clip_probability_map"].mean().item())
        rows.append({
            "validation_type": "snr_and_clip_below_or_near_range",
            "case": f"mu{mu:g}_gain{gain:g}",
            "expected_electrons": mu,
            "gain": gain,
            "samples_per_channel": samples,
            "seed": seed,
            "predicted_snr": predicted_snr,
            "empirical_adc_snr": empirical_snr,
            "snr_relative_error": abs(empirical_snr - predicted_snr) / max(predicted_snr, 1e-12),
            "predicted_clip_probability": predicted_clip,
            "empirical_clip_fraction": empirical_clip,
            "clip_probability_absolute_error": abs(empirical_clip - predicted_clip),
        })

    for gain_index, gain in enumerate((1.0, 2.0, 3.0)):
        config = SensorConfig(
            exposure_ms=10.0, gain=gain, electrons_per_unit_ms=100.0,
            full_well_electrons=10000.0, read_noise_electrons=3.0, adc_bits=12,
        )
        adc_max = (2 ** config.adc_bits) - 1
        threshold = min(
            config.full_well_electrons,
            (config.full_well_electrons / gain) * (1.0 - 0.5 / adc_max),
        )
        for probability_index, target_probability in enumerate((0.01, 0.50, 0.99)):
            z = NormalDist().inv_cdf(1.0 - target_probability)
            mu = threshold - z * math.sqrt(threshold + config.read_noise_electrons ** 2)
            mu = max(mu, 1.0)
            scene_value = mu / (config.exposure_ms * config.electrons_per_unit_ms)
            scene = torch.full((3, 1, samples), scene_value, dtype=torch.float32)
            seed = 620000 + gain_index * 10 + probability_index
            simulated = simulate_sensor(
                scene, config, add_noise=True,
                seed=seed,
            )
            clip_event = (
                simulated["saturated"]
                | simulated["adc_clipped"]
                | (simulated["normalized_output"] >= 1.0)
            )
            empirical_clip = float(clip_event.double().mean().item())
            expected = analyzer.evaluate_config(scene[:, :, :1], config)
            predicted_clip = float(expected["clip_probability_map"].mean().item())
            rows.append({
                "validation_type": "clip_probability_threshold_sweep",
                "case": f"target{target_probability:g}_gain{gain:g}",
                "expected_electrons": mu,
                "gain": gain,
                "samples_per_channel": samples,
                "seed": seed,
                "predicted_snr": "",
                "empirical_adc_snr": "",
                "snr_relative_error": "",
                "target_clip_probability": target_probability,
                "predicted_clip_probability": predicted_clip,
                "empirical_clip_fraction": empirical_clip,
                "clip_probability_absolute_error": abs(empirical_clip - predicted_clip),
            })
    return rows


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, default=Path("results/apsv_01c"))
    parser.add_argument("--torch-threads", type=int, default=1)
    parser.add_argument("--mc-samples", type=int, default=100000)
    args = parser.parse_args()
    if args.torch_threads < 1:
        parser.error("--torch-threads must be >= 1")
    torch.set_num_threads(args.torch_threads)

    thresholds = ObservabilityThresholds()
    analyzer = PixelObservabilityAnalyzer(thresholds=thresholds)
    base = SensorConfig()
    config_grid = analyzer.build_config_grid(base, EXPOSURES_MS, GAINS)
    synthetic_config, synthetic_reach, synthetic_pixel_arrays = run_synthetic_sweep(analyzer)
    (
        real_config, real_reach, input_audit,
        private_real_config_rows, private_real_reach_rows, real_pixel_arrays,
    ) = run_real_proxy_sweep(analyzer, args.archive_dir)
    mc_rows = run_monte_carlo_validation(args.mc_samples)

    output = args.output_dir
    output.mkdir(parents=True, exist_ok=True)
    _write_csv(output / "APSV-01C_synthetic_config_sweep.csv", synthetic_config)
    _write_csv(output / "APSV-01C_synthetic_reachability.csv", synthetic_reach)
    _write_csv(output / "APSV-01C_realraw_proxy_config_sweep.csv", real_config)
    _write_csv(output / "APSV-01C_realraw_proxy_reachability.csv", real_reach)
    _write_csv(output / "APSV-01C_monte_carlo_validation.csv", mc_rows)
    private_output = output / "private"
    private_output.mkdir(parents=True, exist_ok=True)
    _write_gzip_csv(
        private_output / "APSV-01C_private_realraw_proxy_per_image_config_metrics.csv.gz",
        private_real_config_rows,
    )
    _write_gzip_csv(
        private_output / "APSV-01C_private_realraw_proxy_per_image_reachability.csv.gz",
        private_real_reach_rows,
    )
    _write_deterministic_npz(
        private_output / "APSV-01C_private_synthetic_pixel_class_maps.npz", synthetic_pixel_arrays
    )
    _write_deterministic_npz(
        private_output / "APSV-01C_private_realraw_pixel_class_maps.npz", real_pixel_arrays
    )
    (output / "APSV-01C_realraw_proxy_input_audit.json").write_text(
        json.dumps(input_audit, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )

    snr_errors = [float(row["snr_relative_error"]) for row in mc_rows if row["snr_relative_error"] != ""]
    clip_errors = [float(row["clip_probability_absolute_error"]) for row in mc_rows]
    run_summary = {
        "task_id": "APSV-01C",
        "status": "EXPLORATORY_OBSERVABILITY_ENVELOPE_COMPLETE",
        "configuration_count": len(config_grid),
        "exposure_grid_ms": list(EXPOSURES_MS),
        "gain_grid": list(GAINS),
        "m3_allowed_exposure_bounds_ms": [1.0, 30.0],
        "m3_allowed_gain_bounds": [1.0, 3.0],
        "synthetic_scenes": len(build_synthetic_scenes()),
        "synthetic_model_strata": [
            {"name": name, "electrons_per_unit_ms": conversion, "read_noise_electrons": read_noise}
            for name, conversion, read_noise in MODEL_STRATA
        ],
        "real_raw_proxy_images": input_audit["input_frame_count"],
        "real_raw_proxy_sequence_counts": input_audit["proxy_replay_images_by_sequence"],
        "real_raw_proxy_scale_strata": [
            {"name": name, "multiplier": scale} for name, scale in REAL_PROXY_SCALES
        ],
        "real_raw_sequences_aggregated_separately": True,
        "private_realraw_per_image_config_rows": len(private_real_config_rows),
        "private_realraw_per_image_reachability_rows": len(private_real_reach_rows),
        "private_synthetic_pixel_class_map_bundles": len(synthetic_pixel_arrays) // 2,
        "private_realraw_pixel_class_map_bundles": len(real_pixel_arrays) // 2,
        "private_artifacts_directory": "private/",
        "private_artifacts": [
            "private/APSV-01C_private_realraw_proxy_per_image_config_metrics.csv.gz",
            "private/APSV-01C_private_realraw_proxy_per_image_reachability.csv.gz",
            "private/APSV-01C_private_synthetic_pixel_class_maps.npz",
            "private/APSV-01C_private_realraw_pixel_class_maps.npz",
        ],
        "monte_carlo_cases": len(mc_rows),
        "monte_carlo_samples_per_channel_case": args.mc_samples,
        "monte_carlo_max_snr_relative_error": max(snr_errors),
        "monte_carlo_max_clip_probability_absolute_error": max(clip_errors),
        "observability_thresholds": {
            "reliable_min_snr": thresholds.reliable_min_snr,
            "recoverable_min_snr": thresholds.recoverable_min_snr,
            "reliable_max_clip_probability": thresholds.reliable_max_clip_probability,
            "recoverable_max_clip_probability": thresholds.recoverable_max_clip_probability,
            "reliable_max_relative_quantization_sigma": thresholds.reliable_max_relative_quantization_sigma,
            "recoverable_max_relative_quantization_sigma": thresholds.recoverable_max_relative_quantization_sigma,
        },
        "thresholds_uncalibrated": True,
        "scene_input_is_oracle_proxy_not_live_estimate": True,
        "physical_camera_capture_performed": False,
        "sensor_noise_calibrated": False,
        "m5_or_m6_integration": False,
        "validation_scenes_accessed": False,
        "independent_test_accessed": False,
        "full_historical_repository_test_suite": "NOT_RERUN",
    }
    (output / "APSV-01C_RUN_SUMMARY.json").write_text(
        json.dumps(run_summary, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(json.dumps(run_summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
