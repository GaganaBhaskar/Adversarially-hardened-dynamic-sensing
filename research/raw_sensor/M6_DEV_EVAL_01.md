# M6-DEV-EVAL-01 — Clean development-set initial-state baseline

**Status: exploratory evaluation completed, not controlled-training acceptance.** The four historical initial checkpoints were compared on the same 32 authorized development RGB/mask pairs. The original controlled training protocol remains unrecovered and the reconstructed version remains unapproved. No training or reserved independent-test access occurred.

## Method

- SHA-256 authenticated original outer and dataset manifests, nine relevant source/checkpoint payloads, and all 64 development source files.
- Original clean sensor simulator defaults (10 ms, gain 1, 100 electrons per relative unit per ms, 10,000-electron full well, 12-bit ADC), noise disabled, no augmentation. Input is three normalized channels plus a constant ones channel.
- CPU, Python 3.13.18, PyTorch 2.11.0+cpu, torchvision 0.26.0+cpu, NumPy 2.1.3; deterministic algorithms, one thread, batch size 4. This differs from the historical pinned runtime, and is not a substitute for controlled-training preflight.
- Strict initial checkpoint restores, finite float32 logits, unchanged model state, 128 generated prediction masks. Global confusion with ignored label 255; independently verified by vectorized pixel counts. Each configuration evaluated 1,990,068 valid pixels.
- Foreground mIoU averages lane, car and pedestrian class IoU. Pedestrian component misses are defined by zero predicted pedestrian pixels within an 8-connected ground-truth component; small 1–63, medium 64–255, large at least 256 pixels. No threshold acceptance is claimed.

## Measured development baseline

| Initial configuration | Foreground mIoU (%) | Lane IoU (%) | Car IoU (%) | Pedestrian IoU (%) | Pedestrian precision (%) | Pedestrian recall (%) | Pedestrian false-positive rate (%) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| R0 | 32.4466 | 31.9797 | 48.9957 | 16.3645 | 22.4061 | 37.7686 | 0.2881 |
| R1 | 32.1060 | 29.8112 | 52.4434 | 14.0634 | 21.8458 | 28.3036 | 0.2230 |
| R2 | 6.7943 | 3.6721 | 16.6219 | 0.0889 | 0.0890 | 31.9845 | 79.0590 |
| R3 | 6.7943 | 3.6721 | 16.6219 | 0.0889 | 0.0890 | 31.9845 | 79.0590 |

| Initial configuration | Small missed / 52 | Medium missed / 10 | Large missed / 6 |
| --- | ---: | ---: | ---: |
| R0 | 46 | 6 | 0 |
| R1 | 49 | 9 | 0 |
| R2 | 30 | 2 | 1 |
| R3 | 30 | 2 | 1 |

## Interpretation and limitations

R0 has the highest observed foreground mIoU of these initial checkpoints; R1 improves car IoU but reduces pedestrian recall. R2/R3 share identical initial state and predictions, so these are not independent trained outcomes. Their lower component-miss counts are misleading in isolation: pedestrian false-positive rate is about 79.06% and precision is below 0.1%. This is evidence of poor initial-state discrimination, not a verdict on post-training architecture performance. No model is promoted on this basis.

All 32 clean sensor observations reproduced from ADC codes exactly. Raw float32 inputs, int64 target masks, all prediction masks, source identities, confusion matrices and metrics were retained in the private evidence archive and read back with SHA-256 verification (16 runtime payloads). No private images, masks, weights, or identifiers are published here. No independent-test results, calibrated physical-camera segmentation claims, noise/attack robustness claims, or embedded hardware performance claims follow from this evaluation. Real DNG sensor validation is a separate pilot.

Scientific optimizer updates: 0. Independent-test access: 0. Controlled training remains locked pending protocol, runtime and durable archive prerequisites.
