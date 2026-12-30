# Adversarially-Hardened Dynamic Sensing (AHDS)
## Integrated research status and evidence synthesis

**As of:** 30 December 2026  
**Project:** *Adversarially-Hardened Dynamic Sensing: Closed-Loop Physical-Layer Self-Defense for Adaptive Smart Sensors*  
**Status:** Application-ready software research prototype; physical validation and independent generalization remain open.

---

## 1. Executive conclusion

AHDS now has an integrated seven-module software research prototype, a controlled real-image-derived perception pilot, a development-only closed-loop comparison, and previously accepted CPU profiling evidence. The strongest current result is a substantial reduction in modeled ADC clipping under defensive reconfiguration. That reduction is accompanied by a whole-sequence clean-reference error increase, while the measured perception mIoU difference is uncertain across the 32 development images. The results therefore support **improved modeled sensor clipping resilience**, not a blanket claim of improved perception or validated physical self-defense.

The project can be presented today as a completed **software research prototype and development-evidence package**. It must not be described as a physically validated, independently generalized, real-time embedded sensor system. The original 5 ms CPU target remains unmet.

## 2. Research objective and architecture

The research investigates whether an imaging sensor can detect optical disturbance, adapt its acquisition settings, preserve usable sensor information, and maintain downstream perception while accounting for computational cost.

The committed seven-module architecture remains unchanged:

1. **M1 — Scene and Optical Environment**
2. **M2 — Physics-Informed Sensor Simulator**
3. **M3 — Dynamic Sensing Controller**
4. **M4 — Physical-Layer Anomaly Detection**
5. **M5 — Defensive Reconfiguration Controller**
6. **M6 — Downstream Perception**
7. **M7 — Evaluation and Edge Profiling**

M3/M4/M5 form the adaptive feedback path around the sensor model. The project is independent research aligned conceptually with EMINENT and the University of Siegen Learning to Sense direction; this does not imply official affiliation or endorsement.

## 3. Evidence status by research area

### 3.1 Synthetic foundation and controller

The frozen synthetic benchmark and historical release tags remain preserved. The established seven-module implementation and its prior regression evidence are retained as the baseline; this synthesis does not claim that every historical test was rerun on 30 December. The defensive controller has prior synthetic trial evidence and is now exercised in a separate development-only closed-loop experiment described below.

### 3.2 Real RAW normalization

A bounded protocol processed **80 real DNG captures** from SIDD-CC-DNG and verified native digital-number normalization and exact reconstruction. The calibration assessment remained **inconclusive** because stationarity and supported intensity-bin gates were not satisfied. No noise coefficients were fitted or frozen, and this work does not establish calibrated radiance or a validated physical noise model.

### 3.3 Real-image illustrative sensing replay

A prior demonstration used **240 modeled replay records** from two captures of the same scene. Mean disturbance clipping fell from approximately **29.16% to 3.68%** under adaptive reconfiguration. Whole-sequence clean-reference MAE increased from approximately **0.08700 to 0.15096**. This is an illustrative modeled disturbance replay, not a physical optical attack, calibrated radiance experiment, or independent scene generalization test.

### 3.4 M6 matched perception pilot

The controlled pilot compared four model arms (R0–R3), each with three Stage A epochs. It used 512 training pairs and 32 development pairs, one seed, FP32, batch size 4, 128 optimizer updates per epoch, and frozen batch-normalization statistics. Total accepted work was **12 epochs and 1,536 optimizer updates** (384 per arm). The nine additional epochs were performed on a free Kaggle T4 runtime; previously accepted R0 epochs were not rerun.

| Arm | E03 foreground mIoU | Best selected epoch | E03 pedestrian recall | E03 pedestrian precision |
|---|---:|---:|---:|---:|
| R0 baseline | 32.78% | 3 | 37.29% | 17.62% |
| R1 log-domain RGB conditioning | **37.70%** | 3 | **52.61%** | **28.07%** |
| R2 spatial refinement + mixed loss | 27.83% | 2 | 0.00% | 0.00% |
| R3 spatial refinement + weighted CE | 29.58% | 2 | 0.05% | 2.86% |

R1 is the development-preferred candidate at this fixed pilot budget. Its E03 foreground mIoU improvement over R0 was **+4.92 percentage points**, with a paired development-image bootstrap 95% percentile interval of **[+1.10, +7.43] pp**. This interval resamples the 32 observed development images only; it does not cover training-seed variability, selection bias, or external generalization. Small pedestrian objects remain difficult: R1 still missed 46 of 52 small pedestrian components in the reported component analysis. No model was promoted on independent data.

This is a finite three-epoch-per-arm pilot, not the originally proposed 40-epoch study and not a Stage B or multi-seed experiment.

### 3.5 M6 development closed-loop evaluation

The selected R1 checkpoint was frozen and evaluated against a fixed-sensing arm on all **32 admitted development images**, with **60 frames per image per arm**: 3,840 frame records total (1,920 per arm). The input was a nominal clean ADC output multiplied by ten and checked for exact nominal round-trip; it is an **ADC-derived quantized radiance proxy, not RAW or calibrated radiance**. The disturbance was a modeled static laser event on frames 10–29, followed by recovery frames 30–59. Sensor noise was disabled, ROI was not used, and the controller command had a one-frame delay. There were zero optimizer updates and no independent-test access.

**Whole-sequence results**

| Metric | Fixed sensing | Defensive reconfiguration | Difference / interpretation |
|---|---:|---:|---|
| ADC clipping | 9.7486% | **1.2146%** | −8.5339 pp; **87.54% relative reduction** |
| Foreground mIoU | 28.1931% | 29.3668% | +1.1737 pp; image-cluster interval includes zero |
| Pedestrian precision | 19.14% | 25.81% | +6.67 pp |
| Pedestrian recall | 34.42% | 37.38% | +2.96 pp; interval includes zero |
| Clean-reference MAE | **0.09194** | 0.14501 | +0.05307 (about +57.7%); a clear recovery/quality cost |

**Disturbance and recovery behavior**

| Phase | Fixed clipping | Defensive clipping | Fixed mIoU | Defensive mIoU | Fixed MAE | Defensive MAE |
|---|---:|---:|---:|---:|---:|---:|
| Clean | 0.00% | 0.00% | 32.5339% | 32.5339% | 0.0000 | 0.0000 |
| Event | 29.2457% | **3.6439%** | 17.6590% | 17.0756% | 0.27582 | 0.23644 |
| Recovery | 0.00% | 0.00% | 32.5339% | 34.4470% | 0.0000 | 0.13240 |

The event-phase clipping reduction is strong, and event-phase clean-reference MAE is lower under defense. However, event-phase foreground mIoU is slightly lower, and the controller incurs a non-zero recovery MAE after the event. The whole-sequence mean mIoU increase is not enough to establish a perception benefit.

**Additional paired image-cluster bootstrap**

An independent reproducibility script was run against the archived per-frame metrics. It resampled the 32 development images as clusters (retaining all frames within each sampled image), used 10,000 paired bootstrap replicates and seed 42, pooled confusion matrices before computing nonlinear metrics, and calculated percentile 95% intervals.

| Whole-sequence defensive-minus-fixed difference | Estimate | 95% percentile interval |
|---|---:|---:|
| Foreground mIoU | +1.17 pp | [−0.89, +2.57] pp |
| Pedestrian precision | +6.67 pp | [+0.32, +9.75] pp |
| Pedestrian recall | +2.96 pp | [−0.71, +3.90] pp |
| ADC clipping | −8.53 pp | [−8.64, −8.43] pp |
| Clean-reference MAE | +0.05307 | [+0.04240, +0.06427] |

The mIoU interval includes zero, whereas clipping reduction and the increase in whole-sequence reference MAE do not. This supports a trade-off: lower modeled clipping, but worse average clean-reference fidelity, with no established whole-sequence perception improvement. Event-phase mIoU difference was −0.58 pp with a 95% interval [−4.68, +2.40] pp, also including zero.

These intervals describe resampling variability across the 32 admitted development images only. They do not quantify model-training randomness, model-selection bias, dataset shift, or external generalization.

### 3.6 M7 computational profiling

The latest accepted real-image CPU profiling milestone was M7-RW-PROFILE-02. On a single-thread Intel Xeon 2.20 GHz host, with two captures from the same scene, the exact-equivalence CPU mask-specialization candidate reduced paired pooled p95 from **31.2935 ms to 22.7376 ms** (27.34% reduction). All 120 paired frame outputs and all 1,200 timed frame traces matched the baseline; the accepted archive recorded 58/58 payload checks. The candidate was accepted as an experimental profiling result, **not promoted into frozen production source**. The 5 ms target remained unmet.

A later M7-RW-PROFILE-03 candidate reported 13.8285 ms p95 but its archive was not independently read back, the saved notebook had no output files, and raw timings were unavailable. It was explicitly **not accepted** and is excluded from the final performance claim.

The newer M6 closed-loop archive separately reports sensor-control CPU timing of p50 17.91 ms / p95 33.24 ms and Tesla T4 batched inference timing of p50 13.76 ms / p95 15.04 ms. These are different measurement scopes and environments; they must not be added together or represented as an end-to-end camera pipeline measurement. No embedded-board latency, energy, power, or measured camera frame rate is available.

## 4. Independent audit performed for this synthesis

The `AHDS_M6_DEV_CLOSED_LOOP_v1.zip` archive was independently checked in the current working session:

- ZIP CRC/integrity check: passed.
- Outer archive SHA-256: `b63421922025e9b23ae442c70b57b062c8f92f24e23e4b3b15ebb280ad6cd923`.
- Five manifest-covered payload hashes: **5/5 matched**.
- Frame records: **3,840**, with 32 images × 60 frames × 2 arms.
- Phase counts per arm: clean 320, event 640, recovery 960.
- One-frame command-to-next-frame exposure linkage errors: **0**.
- Confusion matrices and reported mIoU/precision/recall/clipping/MAE: recomputed from per-frame records and matched the archived report for all eight arm/phase combinations.
- Paired image-cluster bootstrap: 10,000 replicates, seed 42, script and output retained in the package.

This verifies the integrity and internal consistency of the **Library-held archive**. It does not establish a fresh independent Kaggle-side readback in this session.

## 5. Overall status and remaining limits

| Area | Status | Boundary |
|---|---|---|
| Seven-module software architecture | Established | Historical synthetic baseline retained |
| Modeled sensor/controller loop | Demonstrated | Noise disabled in current M6 closed-loop run |
| Real RAW ingestion/normalization | 80 captures processed | Calibration inconclusive; no calibrated noise model |
| Real-image modeled sensing replay | Demonstrated on 2 same-scene captures | Not a physical attack or independent scene study |
| M6 perception pilot | 12 accepted epochs, 1,536 updates | One seed; 3 Stage A epochs per arm; no Stage B/40-epoch completion |
| M6 closed-loop development comparison | Audited, exploratory | 32 development images; ADC-derived proxies; no independent test |
| M7 CPU profiling | Accepted PROFILE-02 evidence | p95 22.74 ms; 5 ms target not met; not embedded hardware |
| Physical camera/optical attack validation | Not completed | No physical attack or camera experiment |
| Embedded latency/energy validation | Not completed | No edge-board measurements |
| Independent generalization | Not completed | Reserved test partition deliberately untouched |
| Kaggle-side archive readback for latest closed-loop package | Pending fresh verification | Library copy verified; no Kaggle connector/session tool available here |
| Consolidated GitHub publication | Pending | GitHub connector not connected in this session; no push claimed |

## 6. Defensible project conclusion

The evidence supports the feasibility of an integrated AHDS software prototype and shows that defensive exposure reconfiguration can markedly reduce clipping under the tested modeled optical event. It also reveals a meaningful cost in clean-reference fidelity during recovery. The development-only perception results favor R1 in the matched pilot, but the closed-loop mIoU difference is uncertain and the event-phase mIoU does not improve. The strongest honest conclusion is therefore **sensor clipping resilience under a bounded modeled disturbance, with explicit perception and recovery trade-offs**.

AHDS is ready to be described as an independent, application-ready software research prototype with real RAW normalization work, a controlled development perception pilot, and an audited modeled closed-loop evaluation. It is not yet a physically validated or independently generalized sensing system, and it does not meet the original 5 ms CPU target.

## 7. Next actions (no change to frozen evidence)

1. Obtain an independent Kaggle-side readback of the latest closed-loop archive and record the exact downloaded SHA-256; do not claim it passed until performed.
2. Publish the aggregate synthesis and reproducibility script to the established research branch only after GitHub access is connected; preserve `main`, all frozen tags, private model weights, private image/label data, and reserved test material.
3. Keep independent-test access locked unless a separate formal protocol authorization is given.
4. Treat physical camera/optical attack testing, calibrated noise characterization, multi-seed/full-schedule perception training, and embedded timing/energy measurements as future validation—not as completed work.

---

**Evidence sources:** `M6_MATCHED_PILOT_CONTROLLED_RESULT.md`; `AHDS_M6_DEV_CLOSED_LOOP_v1.zip` (SHA-256 above); `M6_DEV_CLOSED_LOOP_INDEPENDENT_AUDIT.py` and its JSON output; accepted M7-RW-PROFILE-02 record in the 28 December master continuation handoff. The unaccepted PROFILE-03 candidate is explicitly excluded.
