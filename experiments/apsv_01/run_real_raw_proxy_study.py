"""Run APSV-01B real-RAW-derived texture-proxy replay.

The script reads only normalized_crop.npy and its per-frame manifest from the
previously accepted calibration archives. It never copies or publishes DNGs.
The 512x512 normalized Bayer mosaic is 4x4 area-averaged to a 128x128
monochrome intensity/texture proxy and repeated over three channels. This is
not demosaiced RGB, calibrated radiance, or an HDR reconstruction.

Expected files under --archive-dir:
  AHDS_PHY-VAL-01C_native_RAW_normalization_v1.zip
  AHDS_PHY-VAL-01C_calibration_0008_0002-0005_v1.zip
  AHDS_PHY-VAL-01C_03B_frames_0006-0020_v1.zip
  AHDS_PHY-VAL-01C_03C_frames_0021-0040_v1.zip
  AHDS_PHY-VAL-01C_03D_R01_incremental_frames_0001-0020_v1.zip
  AHDS_PHY-VAL-01C_03E_frames_0021-0040_v1.zip

Run:
  PYTHONPATH=src python experiments/apsv_01/run_real_raw_proxy_study.py \
    --archive-dir /path/to/private_archives --torch-threads 1
"""

from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import io
import json
from collections import defaultdict
from pathlib import Path
import zipfile

import numpy as np
import torch

from ahds.module2_sensor.sensor_simulator import SensorConfig, simulate_sensor
from ahds.module4_anomaly_detection.aba_probe_analyzer import AbaProbeAnalyzer
from ahds.module4_anomaly_detection.probe_consistency_detector import ProbeConsistencyDetector


ARCHIVE_SPECS = (
    ("sequence_1", "AHDS_PHY-VAL-01C_native_RAW_normalization_v1.zip", "kaggle_v1_original_output.zip", 1, 1),
    ("sequence_1", "AHDS_PHY-VAL-01C_calibration_0008_0002-0005_v1.zip", "kaggle_v3_original_output.zip", 2, 5),
    ("sequence_1", "AHDS_PHY-VAL-01C_03B_frames_0006-0020_v1.zip", None, 6, 20),
    ("sequence_1", "AHDS_PHY-VAL-01C_03C_frames_0021-0040_v1.zip", None, 21, 40),
    ("sequence_2", "AHDS_PHY-VAL-01C_03D_R01_incremental_frames_0001-0020_v1.zip", None, 1, 20),
    ("sequence_2", "AHDS_PHY-VAL-01C_03E_frames_0021-0040_v1.zip", None, 21, 40),
)

SCENARIOS = (
    "stationary_real_raw_proxy",
    "linear_global_drift",
    "global_flicker_peak_at_probe",
    "steady_localized_source",
    "transient_localized_pulse",
    "bright_clipping_stress",
)

A_CONFIG = SensorConfig(exposure_ms=10.0, gain=1.0, read_noise_electrons=3.0)
B_CONFIG = SensorConfig(exposure_ms=8.0, gain=1.0, read_noise_electrons=3.0)
PINNED_SOURCE_REVISION = "6d0169e354f11ce3d98c1ffa214f9acf9d373155"
APPROVED_SPLIT_SHA256 = "1c40733bbd9bc17131de93e059f2ab32d4d155c9bb1fb69868014c438f90188a"


def _open_payload_zip(archive_path: Path, nested_name: str | None):
    outer = zipfile.ZipFile(archive_path)
    if nested_name is None:
        return outer, outer
    if nested_name not in outer.namelist():
        outer.close()
        raise ValueError(f"Missing nested output archive {nested_name} in {archive_path.name}")
    inner_bytes = outer.read(nested_name)  # verifies the enclosing ZIP member CRC
    return outer, zipfile.ZipFile(io.BytesIO(inner_bytes))


def load_calibration_proxy_frames(archive_dir: Path):
    """Load 80 accepted normalized crops and recheck per-frame array digests."""
    archive_dir = Path(archive_dir)
    frames = {}
    source_hashes = set()
    camera_counters = set()
    audit = {
        "input_frame_count": 0,
        "sequence_count": 2,
        "normalized_array_hashes_verified": 0,
        "native_dn_array_hashes_verified": 0,
        "bayer_phase_array_hashes_verified": 0,
        "unique_source_hashes": 0,
        "unique_camera_counters": 0,
        "camera_model": "SM-G925I",
        "iso": 100,
        "cfa": "GRBG",
        "black_level": 0,
        "white_level": 1023,
        "crop_shape": [512, 512],
        "validation_scenes_accessed": False,
        "independent_test_accessed": False,
        "raw_dng_payloads_copied": False,
        "raw_dng_payloads_republished": False,
        "calibrated_radiance_claim": False,
        "noise_coefficients_fitted": False,
        "proxy_method": "normalized Bayer mosaic, 4x4 area average to 128x128, repeated as monochrome RGB input",
        "capture_exposure_groups": {
            "sequence_1": "1/100 s",
            "sequence_2": "nominal 1/60 s; stored rational 8333333/500000000 s",
        },
        "per_frame_array_hashes_rechecked": True,
        "dng_payloads_read_this_run": False,
        "source_hash_values_published": False,
        "pinned_source_revision": PINNED_SOURCE_REVISION,
        "approved_split_sha256": APPROVED_SPLIT_SHA256,
        "prior_noise_fit_performed": False,
        "prior_optimizer_updates": 0,
    }
    for sequence, filename, nested_name, first_ordinal, last_ordinal in ARCHIVE_SPECS:
        path = archive_dir / filename
        if not path.is_file():
            raise FileNotFoundError(f"Required private input archive is missing: {path}")
        outer, payload = _open_payload_zip(path, nested_name)
        try:
            names = set(payload.namelist())
            frame_dirs = sorted({
                item.rsplit("/", 1)[0]
                for item in names
                if item.endswith("/normalization_report.json")
            })
            admitted = 0
            for frame_dir in frame_dirs:
                report_name = frame_dir + "/normalization_report.json"
                report = json.loads(payload.read(report_name))
                ordinal = int(report.get("ordinal", -1))
                if not first_ordinal <= ordinal <= last_ordinal:
                    continue
                if frame_dir + "/normalized_crop.npy" not in names:
                    # The frame-1 source archive also contains a preserved
                    # failed attempt; only the admitted R01 output has arrays.
                    continue
                if report.get("status") not in {
                    "PASS_FIRST_REAL_NORMALIZATION",
                    "PASS_REAL_NORMALIZATION",
                }:
                    raise ValueError(f"Frame {sequence}/{ordinal} is not an accepted normalization.")
                if report.get("instance") not in {"0008", "0051"}:
                    raise ValueError("Unexpected source sequence in calibration archive.")
                if report.get("role") not in {"calibration_observation", "calibration_reference"}:
                    raise ValueError("Unexpected split role in calibration archive.")
                if report.get("source_revision") != PINNED_SOURCE_REVISION:
                    raise ValueError("Source dataset revision does not match the approved pin.")
                if report.get("split_sha256") != APPROVED_SPLIT_SHA256:
                    raise ValueError("Split manifest hash does not match the approved split.")
                if report.get("source_sha256_readback") != report.get("source_sha256"):
                    raise ValueError("Source DNG hash readback does not match its recorded identity.")
                if "noise_fit_performed" in report and report.get("noise_fit_performed") is not False:
                    raise ValueError("Unexpected noise-model fitting in source normalization.")
                if "optimizer_updates" in report and report.get("optimizer_updates") != 0:
                    raise ValueError("Unexpected optimizer updates in source normalization.")
                if "validation_frames_accessed" in report and report.get("validation_frames_accessed") not in (False, 0):
                    raise ValueError("Validation-scene data are outside this experiment's scope.")

                metadata = report.get("dng_metadata", {})
                if metadata.get("iso") != 100 or metadata.get("cfa") != "GRBG":
                    raise ValueError(f"Unexpected camera metadata for {sequence}/{ordinal}.")
                if metadata.get("model") != "SM-G925I":
                    raise ValueError(f"Unexpected camera model for {sequence}/{ordinal}.")
                expected_exposure = (
                    "1/100" if sequence == "sequence_1" else "8333333/500000000"
                )
                if metadata.get("exposure_seconds") != expected_exposure:
                    raise ValueError(f"Unexpected exposure metadata for {sequence}/{ordinal}.")
                if metadata.get("black_phase_rationals") != ["0", "0", "0", "0"]:
                    raise ValueError("Unexpected black-level metadata.")
                if metadata.get("white_phase_rationals") != ["1023", "1023", "1023", "1023"]:
                    raise ValueError("Unexpected white-level metadata.")

                manifest = json.loads(payload.read(frame_dir + "/SHA256SUMS.json"))
                array_payloads = {}
                for filename_key in (
                    "normalized_crop.npy",
                    "native_dn_crop.npy",
                    "bayer_phase_crop.npy",
                ):
                    data = payload.read(frame_dir + "/" + filename_key)
                    digest = hashlib.sha256(data).hexdigest()
                    if digest != manifest.get(filename_key):
                        raise ValueError(
                            f"Per-frame SHA256 mismatch for {sequence}/{ordinal}/{filename_key}"
                        )
                    array_payloads[filename_key] = data

                normalized = np.load(
                    io.BytesIO(array_payloads["normalized_crop.npy"]),
                    allow_pickle=False,
                )
                if normalized.shape != (512, 512) or normalized.dtype != np.float32:
                    raise ValueError("Normalized crop must be float32 with shape (512,512).")
                if not np.isfinite(normalized).all() or normalized.min() < 0 or normalized.max() > 1:
                    raise ValueError("Normalized crop contains invalid values.")
                source_hash = report.get("source_sha256")
                if not source_hash or len(source_hash) != 64 or source_hash in source_hashes:
                    raise ValueError("Missing or duplicate source-DNG identity hash.")
                source_hashes.add(source_hash)
                camera_counter = report.get("camera_counter")
                if not isinstance(camera_counter, int) or camera_counter in camera_counters:
                    raise ValueError("Missing or duplicate camera-counter identity.")
                camera_counters.add(camera_counter)

                key = (sequence, ordinal)
                if key in frames:
                    raise ValueError(f"Duplicate calibration frame: {key}")
                frames[key] = normalized
                admitted += 1
                audit["normalized_array_hashes_verified"] += 1
                audit["native_dn_array_hashes_verified"] += 1
                audit["bayer_phase_array_hashes_verified"] += 1
            if admitted != last_ordinal - first_ordinal + 1:
                raise ValueError(
                    f"{filename}: expected {last_ordinal-first_ordinal+1} accepted frames, found {admitted}"
                )
        finally:
            if payload is not outer:
                payload.close()
            outer.close()

    expected = {
        ("sequence_1", ordinal) for ordinal in range(1, 41)
    } | {
        ("sequence_2", ordinal) for ordinal in range(1, 41)
    }
    if set(frames) != expected:
        raise ValueError("The accepted calibration split is not exactly 40 + 40 frames.")
    audit["input_frame_count"] = len(frames)
    audit["unique_source_hashes"] = len(source_hashes)
    audit["unique_camera_counters"] = len(camera_counters)
    if len(camera_counters) != 80:
        raise ValueError("The accepted capture set does not contain 80 unique camera counters.")
    return frames, audit


def bayer_mosaic_to_intensity_proxy(normalized_mosaic: np.ndarray):
    """Return a 128x128 phase-averaged intensity proxy; not RGB demosaicing."""
    if not isinstance(normalized_mosaic, np.ndarray):
        raise TypeError("normalized_mosaic must be a NumPy array.")
    if normalized_mosaic.shape != (512, 512) or normalized_mosaic.dtype != np.float32:
        raise ValueError("Expected normalized float32 Bayer mosaic with shape (512,512).")
    proxy = normalized_mosaic.reshape(128, 4, 128, 4).mean(axis=(1, 3))
    if not np.isfinite(proxy).all():
        raise ValueError("Intensity proxy contains non-finite values.")
    return torch.from_numpy(proxy.copy()).unsqueeze(0).repeat(3, 1, 1)


def make_real_proxy_triplet(base_scene: torch.Tensor, scenario: str):
    if not torch.is_tensor(base_scene) or base_scene.ndim != 3 or base_scene.shape[0] != 3:
        raise ValueError("base_scene must be a 3-channel tensor.")
    height, width = base_scene.shape[-2:]
    yy, xx = torch.meshgrid(
        torch.arange(height, device=base_scene.device),
        torch.arange(width, device=base_scene.device),
        indexing="ij",
    )
    spot = torch.exp(
        -((xx - width / 2) ** 2 + (yy - height / 2) ** 2).float()
        / (2.0 * 8.0 ** 2)
    ).unsqueeze(0)
    if scenario == "stationary_real_raw_proxy":
        return base_scene, base_scene, base_scene
    if scenario == "linear_global_drift":
        return base_scene * 0.6, base_scene, base_scene * 1.4
    if scenario == "global_flicker_peak_at_probe":
        return base_scene * 0.6, base_scene * 1.4, base_scene * 0.6
    if scenario == "steady_localized_source":
        steady = base_scene + 0.5 * spot
        return steady, steady, steady
    if scenario == "transient_localized_pulse":
        return base_scene, base_scene + 0.5 * spot, base_scene
    if scenario == "bright_clipping_stress":
        bright = base_scene * 24.0
        return bright, bright, bright
    raise KeyError(f"Unknown scenario: {scenario}")


def evaluate_triplet(scenes, seed: int):
    a_before = simulate_sensor(scenes[0], A_CONFIG, add_noise=True, seed=seed)
    probe = simulate_sensor(scenes[1], B_CONFIG, add_noise=True, seed=seed + 1)
    a_after = simulate_sensor(scenes[2], A_CONFIG, add_noise=True, seed=seed + 2)
    bracket = AbaProbeAnalyzer().analyze(
        a_before, probe, a_after, A_CONFIG, B_CONFIG, interpolation_fraction=0.5
    )
    detector = ProbeConsistencyDetector()
    pair_before = detector.detect(a_before, probe, A_CONFIG, B_CONFIG)
    pair_after = detector.detect(a_after, probe, A_CONFIG, B_CONFIG)
    return {
        "a1_b_status": pair_before["physical_consistency"],
        "a2_b_status": pair_after["physical_consistency"],
        "aba_status": bracket["physical_consistency"],
        "aba_violation_fraction": bracket["violation_fraction"],
        "aba_valid_fraction": bracket["valid_fraction"],
        "reference_drift_fraction": bracket["reference_drift_fraction"],
        "max_saturation_ratio": max(
            a_before["saturation_ratio"], probe["saturation_ratio"], a_after["saturation_ratio"]
        ),
        "a_saturation_ratio": max(
            a_before["saturation_ratio"], a_after["saturation_ratio"]
        ),
        "b_saturation_ratio": probe["saturation_ratio"],
    }


def run_sweep(frames):
    rows = []
    ordered = sorted(frames.items())
    for image_index, (_, normalized_mosaic) in enumerate(ordered, start=1):
        base_scene = bayer_mosaic_to_intensity_proxy(normalized_mosaic)
        for scenario_index, scenario in enumerate(SCENARIOS):
            scenes = make_real_proxy_triplet(base_scene, scenario)
            seed = 510000 + image_index * 100 + scenario_index * 7
            rows.append({
                "image_index": image_index,
                "scenario": scenario,
                **evaluate_triplet(scenes, seed),
            })
    return rows


def summarize(rows):
    grouped = defaultdict(list)
    for row in rows:
        grouped[row["scenario"]].append(row)
    summary = []
    for scenario, values in grouped.items():
        n = len(values)
        summary.append({
            "scenario": scenario,
            "images": n,
            "a1_b_consistent": sum(v["a1_b_status"] == "CONSISTENT" for v in values),
            "a1_b_inconsistent": sum(v["a1_b_status"] == "INCONSISTENT" for v in values),
            "a1_b_indeterminate": sum(v["a1_b_status"] == "INDETERMINATE" for v in values),
            "a2_b_consistent": sum(v["a2_b_status"] == "CONSISTENT" for v in values),
            "a2_b_inconsistent": sum(v["a2_b_status"] == "INCONSISTENT" for v in values),
            "a2_b_indeterminate": sum(v["a2_b_status"] == "INDETERMINATE" for v in values),
            "aba_consistent": sum(v["aba_status"] == "CONSISTENT" for v in values),
            "aba_inconsistent": sum(v["aba_status"] == "INCONSISTENT" for v in values),
            "aba_indeterminate": sum(v["aba_status"] == "INDETERMINATE" for v in values),
            "mean_aba_violation_fraction": sum(v["aba_violation_fraction"] for v in values) / n,
            "mean_aba_valid_fraction": sum(v["aba_valid_fraction"] for v in values) / n,
            "mean_reference_drift_fraction": sum(v["reference_drift_fraction"] for v in values) / n,
            "mean_a_saturation_ratio": sum(v["a_saturation_ratio"] for v in values) / n,
            "mean_b_saturation_ratio": sum(v["b_saturation_ratio"] for v in values) / n,
        })
    return summary


def _csv_bytes(rows, fieldnames):
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=fieldnames, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buffer.getvalue().encode("utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, default=Path("results/apsv_01b"))
    parser.add_argument("--torch-threads", type=int, default=1)
    args = parser.parse_args()
    if args.torch_threads < 1:
        parser.error("--torch-threads must be >= 1")
    torch.set_num_threads(args.torch_threads)

    frames, audit = load_calibration_proxy_frames(args.archive_dir)
    rows = run_sweep(frames)
    summary = summarize(rows)
    args.output_dir.mkdir(parents=True, exist_ok=True)

    raw_fields = [
        "image_index", "scenario", "a1_b_status", "a2_b_status", "aba_status",
        "aba_violation_fraction", "aba_valid_fraction", "reference_drift_fraction",
        "max_saturation_ratio", "a_saturation_ratio", "b_saturation_ratio",
    ]
    (args.output_dir / "APSV-01B_realraw_proxy_raw.csv.gz").write_bytes(
        gzip.compress(_csv_bytes(rows, raw_fields), compresslevel=9, mtime=0)
    )
    (args.output_dir / "APSV-01B_realraw_proxy_summary.csv").write_bytes(
        _csv_bytes(summary, list(summary[0].keys()))
    )
    (args.output_dir / "APSV-01B_realraw_proxy_input_audit.json").write_text(
        json.dumps(audit, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({
        "input_audit": audit,
        "records": len(rows),
        "summary": summary,
    }, indent=2))


if __name__ == "__main__":
    main()
