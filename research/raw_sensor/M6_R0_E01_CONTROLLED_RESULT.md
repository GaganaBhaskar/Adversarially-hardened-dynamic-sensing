# M6-R0-E01 — first controlled real-image-derived perception training epoch

**Scope:** R0 (961,364 parameters), epoch 1 of the reconstructed four-arm, 40-epoch-per-arm M6 research plan. Explicit authorization covered this epoch only. This is a development milestone, not a completed comparative study. Historical synthetic benchmark and seven-module architecture are unchanged.

## Experiment and reproducibility

- Exact previously admitted archives: 512 training observation/label pairs, 32 fixed development pairs (256 × 256), no reserved independent-test access. Inputs are real-image-derived observations under modeled sensing, not a live camera experiment.
- Restored the historical R0 initialization; deterministic FP32, Stage A AdamW (learning rate 0.001), batch size four, 128/128 completed optimizer steps, eight development batches. Training and development mean batch losses: 0.574093 and 0.520126.
- Free offline Kaggle Tesla T4, Python 3.13.16, PyTorch 2.11.0+cu130, torchvision 0.26.0+cu130, NumPy 2.1.3, CUDA 13.0, cuDNN 92700, one CPU thread. Epoch including development evaluation: 20.976 s (not an embedded latency measurement).
- Model, optimizer and RNG serialized-state readback exact; all 128 updates journaled with no unresolved step. Immutable private evidence, including model state and predictions, was verified by SHA-256 and CRC through two independent provider readbacks. No private observations, masks, or weights are published.

## Fixed development-set results

| Metric | Historical R0 initialization | R0 after epoch 1 | Change (percentage points) |
|---|---:|---:|---:|
| Foreground mIoU | 32.45% | 25.73% | −6.72 |
| Background IoU | 95.39% | 92.18% | −3.22 |
| Lane IoU | 31.98% | 24.89% | −7.09 |
| Vehicle IoU | 49.00% | 40.63% | −8.37 |
| Pedestrian IoU | 16.36% | 11.68% | −4.68 |
| Pedestrian pixel precision | 22.41% | 13.77% | −8.64 |
| Pedestrian pixel recall | 37.77% | 43.53% | +5.76 |
| Pedestrian pixel false-positive rate | 0.288% | 0.601% | +0.313 |

The development partition contains 1,990,068 valid pixels; 4,374 (0.220%) are pedestrian. Small pedestrian-component misses increased from 46/52 to 47/52 and medium misses from 6/10 to 9/10; large misses remained 0/6. The confusion matrix (ground truth rows, prediction columns; background, lane, vehicle, pedestrian) after epoch 1 is:

```text
1754279 36028 79695 10942
  10789 16059  1551     0
  10648    41 64678   984
    805    58  1607  1904
```

## Scientific interpretation

The recall gain accompanies lower precision and lower foreground mIoU, with every foreground class IoU declining. There is no evidence of an overall improvement at this stage; no model is promoted. The historical initialization result was obtained on the same fixed development observations with the CPU bridge runtime, not an identical T4 evaluation runtime; comparison is descriptive. One epoch, 32 development images, and severe class imbalance do not establish convergence, independent generalization, adversarial robustness, or physical/embedded camera validation. Further matched comparisons and closed-loop evaluation must be authorized separately. The reserved independent-test partition remains untouched.
