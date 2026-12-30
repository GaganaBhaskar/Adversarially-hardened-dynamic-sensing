# M6-MATCHED-PILOT — controlled real-image development evaluation

**30 December 2026 | Four matched model arms, three Stage A epochs each.**

## Research question and protocol

Do sensor-aware conditioning and a different segmentation loss improve downstream visual perception under an otherwise identical, controlled training regime? This is a finite, development-only pilot of the reconstructed protocol, **not** the original proposed 40 epochs per configuration. The reserved independent-test partition was not accessed. It uses 512 labeled training images and 32 development images with deterministic noise-disabled sensor simulation. No physical camera actuation, optical attack, embedded device latency or independent generalization is established by these results.

All arms used epoch-specific but identical observations and shuffled order, batch size 4, 128 optimizer updates per epoch, FP32, seed 42, frozen batch-normalization statistics, AdamW (learning rate 0.001, decay 0.0001), global gradient clipping 1.0. Stage A trains the first encoder block and decoder; no Stage B. The R0/R1/R2 loss mixes weighted cross-entropy and foreground Dice equally, R3 uses weighted cross-entropy. R0 is the baseline, R1 uses log-domain RGB conditioning, R2/R3 add a spatial refinement head (R2 vs R3 isolates the loss at fixed architecture and byte-equivalent initial model state). Historical initial observations are shown separately; they do not constitute an extra training epoch.

Each of the 12 completed model epochs was accepted only after exact checkpoint and evidence restoration, including model, optimizer, RNG, journal and predictions, with SHA-256 and independent archive readback. R0 earlier accepted experiments were not rerun. Every reported confusion matrix was recomputed from the sealed development predictions and labels. Total scientific updates in this pilot: 1,536 (384 per arm). All nine new epochs ran on a free, offline Kaggle Tesla T4 in the pinned runtime: Python 3.13.16, PyTorch 2.11.0+cu130, torchvision 0.26.0+cu130, NumPy 2.1.3, CUDA 13.0, cuDNN 92700, one CPU thread. No uncertain optimizer journal step or retry.

## Matched results

| Arm | Initial FG mIoU | E01 | E02 | E03 | Selected epoch | Selected FG mIoU | E03 lane IoU | E03 vehicle IoU | E03 pedestrian IoU | E03 pedestrian precision | E03 pedestrian recall |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| R0 | 32.45% | 25.73% | 29.24% | 32.78% | 3 | 32.78% | 28.94% | 55.81% | 13.59% | 17.62% | 37.29% |
| R1 | 32.11% | 26.15% | 32.52% | 37.70% | 3 | 37.70% | 31.58% | 59.12% | 22.41% | 28.07% | 52.61% |
| R2 | 6.79% | 21.22% | 29.82% | 27.83% | 2 | 29.82% | 29.31% | 54.18% | 0.00% | 0.00% | 0.00% |
| R3 | 6.79% | 21.43% | 30.95% | 29.58% | 2 | 30.95% | 31.68% | 57.00% | 0.05% | 2.86% | 0.05% |

Selection is highest development foreground mIoU across epochs 1–3, earlier epoch on exact tie; all E03 checkpoints have equal update budgets. Initial measurements are not candidates for pilot model selection.

### Paired development-image resampling — equal-budget E03 comparison

| Arm vs R0 | Δ foreground mIoU (percentage points) | 95% percentile interval (pp) |
|---|---:|---:|
| R1 | +4.92 | [+1.10, +7.43] |
| R2 | -4.95 | [-8.51, +0.09] |
| R3 | -3.20 | [-6.78, +1.85] |

10,000 paired image-cluster bootstrap replicates (seed 42); each replicate uses the same sampled development images for both arms, aggregates confusion before computing IoU, and excludes absent unions. Intervals describe only variability from resampling the 32 observed development images. They do not quantify different training seeds, model-selection bias or external-validation uncertainty. No significance or generalization claim is made.

### Pedestrian component misses at E03

| Arm | Small misses / total | Medium misses / total | Large misses / total | Pedestrian false-positive rate |
|---|---:|---:|---:|---:|
| R0 | 45/52 | 7/10 | 0/6 | 0.38% |
| R1 | 46/52 | 5/10 | 0/6 | 0.30% |
| R2 | 52/52 | 10/10 | 6/6 | 0.00% |
| R3 | 52/52 | 10/10 | 5/6 | 0.00% |

## Interpretation

R1 improved over the equal-budget baseline by **4.92 percentage points** in foreground mIoU (37.70% versus 32.78%), including improvement in each foreground class and pedestrian recall (52.61% versus 37.29%). Its small pedestrian component misses remain 46/52, however; pixel-level improvement does not imply reliable small-object detection. R2/R3 improved substantially from their initial background-to-pedestrian collapse but at E03 rarely predicted pedestrians: low false-positive rates are not a sign of successful pedestrian perception. R3’s modest advantage over R2 does not establish a superior loss. R1 is the development-preferred candidate at this fixed budget; no final configuration is promoted on independent data.

## Evidence and limitations

The accepted synthetic closed-loop benchmark remains frozen and the seven-module architecture is unchanged. The existing real RAW demonstration (RW-DEMO-01C/D) used two captures from the same scene with modeled disturbance, not a physical optical attack. The adaptive controller reduced mean disturbance clipping from 29.16% to 3.68%, but increased whole-sequence clean-reference MAE from 0.08700 to 0.15096, illustrating the need for joint perception and recovery evaluation. Those figures are separate historical sensing evidence; this pilot alone does not establish an end-to-end perception benefit under adaptive control.

The one-seed, three-epoch pilot is intentionally limited. Development selection and image resampling cannot substitute for the sealed independent test, the full Stage A/B study, multiple training seeds, calibrated real hardware validation or edge latency measurements. Module 7 historical CPU p95 target of 5 ms was not met; no new latency claim is made. The project is a documented research prototype, not a production-ready or physically validated sensor defense.

Private scientific artifacts are retained under versioned SHA-256 manifests and verified archival readback. Only aggregate results and methods are public; no private model weights, source image or label arrays, sample identifiers, credentials, or test partition material are included.
