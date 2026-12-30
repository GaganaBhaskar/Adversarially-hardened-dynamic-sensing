#!/usr/bin/env python3
"""Reproduce structural, integrity, metric, and paired image-cluster bootstrap checks
for AHDS_M6_DEV_CLOSED_LOOP_v1.zip. Requires Python 3, NumPy.

This audit reads only the admitted development-derived archive. It does not access
training images, RAW partitions, reserved independent-test data, or model weights.
"""
from __future__ import annotations
import hashlib
import json
import math
import sys
import zipfile
from pathlib import Path
from collections import Counter
import numpy as np

ARCHIVE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("AHDS_M6_DEV_CLOSED_LOOP_v1.zip")
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("M6_DEV_CLOSED_LOOP_INDEPENDENT_AUDIT.json")
BOOTSTRAP_REPLICATES = 10_000
BOOTSTRAP_SEED = 42


def sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def summarize(cm: np.ndarray) -> dict:
    d = np.diag(cm).astype(np.float64)
    den = cm.sum(axis=0) + cm.sum(axis=1) - d
    iou = np.divide(d, den, out=np.full(4, np.nan), where=den > 0)
    return {
        "foreground_miou": float(np.nanmean(iou[1:])),
        "iou": [None if np.isnan(v) else float(v) for v in iou],
        "pedestrian_precision": float(d[3] / cm[:, 3].sum()) if cm[:, 3].sum() else None,
        "pedestrian_recall": float(d[3] / cm[3, :].sum()) if cm[3, :].sum() else None,
        "confusion_matrix": cm.astype(np.int64).tolist(),
    }


def close(a, b, tol=1e-12):
    return math.isclose(float(a), float(b), rel_tol=0.0, abs_tol=tol)

with zipfile.ZipFile(ARCHIVE, "r") as z:
    bad = z.testzip()
    if bad is not None:
        raise RuntimeError(f"ZIP CRC failure: {bad}")
    names = set(z.namelist())
    required = {"protocol.json", "dev_closed_loop.py", "report.json", "frame_metrics.json", "warmups.json", "SHA256SUMS.json"}
    if names != required:
        raise RuntimeError(f"Unexpected archive member set: {sorted(names ^ required)}")
    payload = {n: z.read(n) for n in names}

manifest = json.loads(payload["SHA256SUMS.json"])
manifest_results = {}
for name, expected in sorted(manifest.items()):
    actual = sha256(payload[name])
    manifest_results[name] = {"expected": expected, "actual": actual, "match": actual == expected}
    if actual != expected:
        raise RuntimeError(f"Manifest mismatch: {name}")

protocol = json.loads(payload["protocol.json"])
report = json.loads(payload["report.json"])
rows = json.loads(payload["frame_metrics.json"])
if len(rows) != 3840:
    raise RuntimeError(f"Expected 3840 frame records, got {len(rows)}")

arm_counts = Counter(r["arm"] for r in rows)
phase_counts = {a: dict(Counter(r["phase"] for r in rows if r["arm"] == a)) for a in ("fixed", "defense")}
if arm_counts != Counter({"fixed": 1920, "defense": 1920}):
    raise RuntimeError(f"Unexpected arm counts: {arm_counts}")
expected_phase_counts = {"clean": 320, "event": 640, "recovery": 960}
for arm in ("fixed", "defense"):
    if phase_counts[arm] != expected_phase_counts:
        raise RuntimeError(f"Unexpected phase counts for {arm}: {phase_counts[arm]}")

# Verify per-image temporal sequence and one-frame command application.
link_errors = []
for arm in ("fixed", "defense"):
    for image_id in range(32):
        group = sorted((r for r in rows if r["arm"] == arm and r["image_ordinal"] == image_id), key=lambda x: x["frame"])
        if len(group) != 60 or [r["frame"] for r in group] != list(range(60)):
            raise RuntimeError(f"Frame coverage error: arm={arm}, image={image_id}")
        for t in range(59):
            if not close(group[t]["next_exposure_ms"], group[t+1]["exposure_ms"], 1e-9):
                link_errors.append({"arm": arm, "image": image_id, "frame": t})
if link_errors:
    raise RuntimeError(f"One-frame command linkage errors: {len(link_errors)}")

# Recompute pooled summaries from raw frame records and compare to report.json.
recomputed = {a: {} for a in ("fixed", "defense")}
for arm in recomputed:
    for phase in ("clean", "event", "recovery", "all"):
        subset = [r for r in rows if r["arm"] == arm and (phase == "all" or r["phase"] == phase)]
        cm = np.sum([np.asarray(r["confusion_matrix"], dtype=np.int64) for r in subset], axis=0)
        s = summarize(cm)
        s.update({
            "frames": len(subset),
            "clip": float(np.mean([r["clip"] for r in subset])),
            "reference_mae": float(np.mean([r["reference_mae"] for r in subset])),
        })
        expected = report["summaries"][arm][phase]
        for key in ("foreground_miou", "clip", "reference_mae", "pedestrian_precision", "pedestrian_recall"):
            if not close(s[key], expected[key], 1e-12):
                raise RuntimeError(f"Report mismatch {arm}/{phase}/{key}: {s[key]} != {expected[key]}")
        if s["confusion_matrix"] != expected["confusion_matrix"] or s["frames"] != expected["frames"]:
            raise RuntimeError(f"Confusion matrix/frame count mismatch: {arm}/{phase}")
        recomputed[arm][phase] = s

# Paired image-cluster bootstrap. The 32 development images are the resampling
# units; all 60 frames within a sampled image remain together. Confusions are
# pooled before computing nonlinear IoU/precision/recall metrics.
bootstrap = {}
rng = np.random.default_rng(BOOTSTRAP_SEED)
for phase in ("all", "event", "recovery"):
    per_image = {a: [] for a in ("fixed", "defense")}
    for arm in per_image:
        for image_id in range(32):
            subset = [r for r in rows if r["arm"] == arm and r["image_ordinal"] == image_id and (phase == "all" or r["phase"] == phase)]
            cm = np.sum([np.asarray(r["confusion_matrix"], dtype=np.int64) for r in subset], axis=0)
            per_image[arm].append({
                "cm": cm,
                "clip": float(np.mean([r["clip"] for r in subset])),
                "reference_mae": float(np.mean([r["reference_mae"] for r in subset])),
            })
    deltas = np.empty((BOOTSTRAP_REPLICATES, 5), dtype=np.float64)
    for b in range(BOOTSTRAP_REPLICATES):
        ids = rng.integers(0, 32, size=32)
        stats = {}
        for arm in ("fixed", "defense"):
            cm = np.sum([per_image[arm][i]["cm"] for i in ids], axis=0)
            m = summarize(cm)
            stats[arm] = [
                m["foreground_miou"],
                m["pedestrian_precision"],
                m["pedestrian_recall"],
                float(np.mean([per_image[arm][i]["clip"] for i in ids])),
                float(np.mean([per_image[arm][i]["reference_mae"] for i in ids])),
            ]
        deltas[b] = np.asarray(stats["defense"]) - np.asarray(stats["fixed"])
    point_fixed = recomputed["fixed"][phase]
    point_defense = recomputed["defense"][phase]
    names = ["foreground_miou_delta", "pedestrian_precision_delta", "pedestrian_recall_delta", "clip_delta", "reference_mae_delta"]
    intervals = {}
    for j, name in enumerate(names):
        intervals[name] = {
            "estimate": float(np.asarray([
                point_defense["foreground_miou"] - point_fixed["foreground_miou"],
                point_defense["pedestrian_precision"] - point_fixed["pedestrian_precision"],
                point_defense["pedestrian_recall"] - point_fixed["pedestrian_recall"],
                point_defense["clip"] - point_fixed["clip"],
                point_defense["reference_mae"] - point_fixed["reference_mae"],
            ])[j]),
            "ci95_percentile": [float(np.percentile(deltas[:, j], 2.5)), float(np.percentile(deltas[:, j], 97.5))],
        }
    bootstrap[phase] = {
        "resampling_unit": "development image cluster (32 images); all frames within each sampled image retained",
        "replicates": BOOTSTRAP_REPLICATES,
        "seed": BOOTSTRAP_SEED,
        "intervals": intervals,
    }

result = {
    "task": "M6-DEV-CLOSED-LOOP-01 independent audit",
    "status": "PASS_STRUCTURAL_HASH_AND_METRIC_RECOMPUTATION",
    "archive": {
        "filename": ARCHIVE.name,
        "size_bytes": ARCHIVE.stat().st_size,
        "sha256": sha256(ARCHIVE.read_bytes()),
        "zip_crc": "PASS",
        "member_count": len(names),
        "manifest_covered_member_count": len(manifest),
        "member_hashes": manifest_results,
    },
    "scope": {
        "protocol_task": protocol["task"],
        "development_images": protocol["samples"],
        "frames_per_image_per_arm": protocol["frames"],
        "arms": ["fixed", "defense"],
        "frames_total": len(rows),
        "arm_frame_counts": dict(arm_counts),
        "phase_frame_counts_per_arm": phase_counts,
        "one_frame_command_linkage_errors": len(link_errors),
        "independent_test_access": protocol["independent_test_access"],
        "training_updates": report["training_updates"],
        "model_unchanged": report["model_unchanged"],
        "checkpoint_state_hash_exact": report["checkpoint_state_hash_exact"],
    },
    "recomputed_summaries": recomputed,
    "paired_image_cluster_bootstrap": bootstrap,
    "interpretation_guardrails": [
        "Bootstrap intervals quantify resampling variability across the 32 admitted development images only.",
        "They do not quantify training-seed variability, model-selection bias, or external generalization.",
        "The perception mIoU differences have intervals that include zero for the all/event/recovery phases.",
        "Clipping reduction is accompanied by higher whole-sequence clean-reference MAE; it is a trade-off, not an unqualified improvement.",
        "The input is an ADC-derived quantized radiance proxy, not RAW or calibrated radiance.",
        "The optical disturbance is modeled; no physical camera or physical optical attack was used."
    ],
}
OUT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
print(json.dumps({"status": result["status"], "archive_sha256": result["archive"]["sha256"], "member_hashes_passed": sum(v["match"] for v in manifest_results.values()), "frame_records": len(rows), "linkage_errors": len(link_errors), "bootstrap_replicates": BOOTSTRAP_REPLICATES, "output": str(OUT)}, indent=2))
