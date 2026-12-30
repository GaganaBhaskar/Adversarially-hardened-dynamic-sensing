# Adversarially-Hardened Dynamic Sensing (AHDS)

**Closed-Loop Physical-Layer Self-Defense for Adaptive Smart Sensors**  
**Research snapshot:** 30 December 2026

AHDS is an independent seven-module software research prototype investigating whether an imaging sensor can detect modeled optical disturbances, adapt acquisition settings, and preserve usable information for downstream perception while accounting for computational cost.

This dated directory is an additive publication snapshot. The research-progress and integrated-synthesis documents are point-in-time records; the separate `PUBLICATION_RECEIPT.md` records the later GitHub publication verification. No pre-existing repository file, frozen synthetic benchmark, historical result, or release tag is modified by this snapshot.

## Architecture

1. **M1 — Scene and Optical Environment**
2. **M2 — Physics-Informed Sensor Simulator**
3. **M3 — Dynamic Sensing Controller**
4. **M4 — Physical-Layer Anomaly Detection**
5. **M5 — Defensive Reconfiguration Controller**
6. **M6 — Downstream Perception**
7. **M7 — Evaluation and Edge Profiling**

M3/M4/M5 form the adaptive feedback path around the sensor model. The central research contribution is the closed-loop physical-layer sensing response, not segmentation alone. The work is conceptually aligned with EMINENT and the University of Siegen Learning to Sense direction; this does not imply official affiliation or endorsement.

## Main evidence

### M6 matched development pilot

- Four model arms (R0–R3), three Stage A epochs per arm.
- 512 training pairs and 32 development pairs; one seed.
- 12 accepted epochs and 1,536 optimizer updates.
- R1 achieved **37.70%** E03 development foreground mIoU versus **32.78%** for R0.
- Paired 32-image development bootstrap difference: **+4.92 percentage points**, 95% interval **[+1.10, +7.43] pp**.

R1 is the development-preferred candidate at this fixed pilot budget only. This was not the proposed 40-epoch study, Stage B, a multi-seed evaluation, or an independent-test promotion. Small pedestrian objects remain difficult.

### M6 closed-loop development comparison

The selected R1 model was frozen and compared under fixed sensing and defensive reconfiguration on 32 development images, 60 frames per image per arm (3,840 frame records).

- Modeled ADC clipping: **9.7486% → 1.2146%**, an **87.54% relative reduction**.
- Whole-sequence foreground mIoU: **28.1931% → 29.3668%** (+1.17 pp); the 95% image-cluster bootstrap interval **[−0.89, +2.57] pp** includes zero.
- Whole-sequence clean-reference MAE: **0.09194 → 0.14501**, approximately **57.7% higher** under defense.
- Event-phase mIoU was slightly lower under defense (−0.58 pp), despite lower clipping and event-phase reference error.

This is evidence of a modeled clipping/fidelity trade-off, not proof of reliable overall perception improvement.

### RAW normalization and computational profile

- 80 real DNG captures were processed through native digital-number normalization and exact reconstruction. Calibration remained inconclusive; no calibrated noise model is claimed.
- The accepted CPU profiling result M7-RW-PROFILE-02 reported p95 **22.74 ms** (from 31.29 ms baseline, 27.34% reduction) on a single-thread host CPU. The original **5 ms target was not met**.
- Separate T4 batched inference timings are not end-to-end camera pipeline timings.

## Scope and limitations

The closed-loop disturbance was modeled, sensor noise was disabled, ROI was unused, and the input was an ADC-derived quantized radiance proxy—not RAW or calibrated radiance. The real-image replay used two captures of one scene. The reserved independent-test partition was not accessed.

No physical optical attack or physical camera validation, calibrated noise fit, independent generalization study, embedded-board latency/energy measurement, or production validation is claimed. AHDS should be described as an **application-ready software research prototype**, not a physically validated or production-ready sensor defense.

## Reproducibility and files

- `AHDS_APPLICATION_RESEARCH_SUMMARY.md` — concise application-facing summary.
- `AHDS_INTEGRATED_RESEARCH_SYNTHESIS.md` — full evidence synthesis and limitations.
- `RESEARCH_PROGRESS_APPEND.md` — append-only progress update.
- `RESEARCH_DECISIONS_APPEND.md` — append-only research decisions.
- `EXPERIMENT_REGISTER_APPEND.csv` — experiment register additions.
- `CURRENT_CHECKPOINT.json` — sanitized checkpoint snapshot; private Library IDs omitted.
- `M6_DEV_CLOSED_LOOP_INDEPENDENT_AUDIT.py` and `.json` — reproducibility audit source and recorded output.
- `SHA256SUMS.json` — SHA-256 hashes for the nine snapshot payload files (not including the manifest or later publication receipt).

To rerun the archive audit, place the exact source archive `AHDS_M6_DEV_CLOSED_LOOP_v1.zip` beside the script and run:

```bash
python M6_DEV_CLOSED_LOOP_INDEPENDENT_AUDIT.py AHDS_M6_DEV_CLOSED_LOOP_v1.zip audit_output.json
```

The source archive (SHA-256 `b63421922025e9b23ae442c70b57b062c8f92f24e23e4b3b15ebb280ad6cd923`, 89,948 bytes) is retained in the private project archive and is not included in this public text snapshot. The audit script checks ZIP integrity, internal payload hashes, frame/linkage structure, recomputed metrics, and paired image-cluster bootstrap results. A successful rerun requires the exact archive.

## Preservation boundary

The frozen synthetic baseline, existing repository files, release tags, historical records, private model weights/data, and reserved independent-test material remain outside this additive snapshot. The historical status wording inside the progress and synthesis documents is retained as a point-in-time record; consult `PUBLICATION_RECEIPT.md` for the subsequent GitHub publication state.
