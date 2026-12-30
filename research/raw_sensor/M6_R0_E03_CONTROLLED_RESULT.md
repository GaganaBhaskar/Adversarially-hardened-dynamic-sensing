# M6-R0-E03 — controlled real-image-derived perception continuation

**Scope:** R0 (961,364 parameters), epoch 3 of the reconstructed four-arm, 40-epoch-per-arm M6 proposal. The seven-module AHDS architecture and historical synthetic benchmark remain unchanged. One epoch was approved; later epochs are locked.

## Controlled execution and reproducibility

- 512 newly epoch-seeded training observation/label pairs; 512/512 differed in content from E02. Eight observation shard manifests verified; identical fixed 32 development pairs (256 × 256). These are real-image-derived observations under modeled sensing, not live camera measurements.
- Exact accepted E02 model, AdamW optimizer and RNG restored, no optimizer reset; Stage A, deterministic FP32, batch size four, 128/128 new updates; optimizer steps 256 to 384. No uncertain journal step. No raw partition reads during training or reserved independent-test access.
- Free offline Kaggle Tesla T4; Python 3.13.16, PyTorch 2.11.0+cu130, torchvision 0.26.0+cu130, NumPy 2.1.3, CUDA 13.0, cuDNN 92700, one CPU thread. Training plus fixed development evaluation: 22.258 s (not embedded latency). Mean training batch loss 0.515675; development batch loss 0.500217.
- Serialized model, optimizer, RNG, journal and predictions read back exactly. Scientific evidence is retained privately, with SHA-256 and two independent provider readbacks. Only aggregate metrics are published.

## Fixed development-set results

| Metric | Historical initialization (rounded) | R0 E01 (rounded) | R0 E02 | R0 E03 | E03 − E02 (percentage points) |
|---|---:|---:|---:|---:|---:|
| Foreground mIoU | 32.447% | 25.732% | 29.238% | 32.780% | +3.543 |
| Background IoU | 95.390% | 92.180% | 93.727% | 95.350% | +1.623 |
| Lane IoU | 31.980% | 24.890% | 31.112% | 28.937% | -2.174 |
| Vehicle IoU | 49.000% | 40.630% | 43.114% | 55.810% | +12.696 |
| Pedestrian IoU | 16.360% | 11.680% | 13.487% | 13.594% | +0.107 |
| Pedestrian pixel precision | 22.410% | 13.770% | 15.831% | 17.623% | +1.791 |
| Pedestrian pixel recall | 37.770% | 43.530% | 47.668% | 37.289% | -10.380 |
| Pedestrian pixel false-positive rate | 0.288% | 0.601% | 0.558% | 0.384% | -0.174 |

Development set: 32 images and 1,990,068 valid pixels (4,374 pedestrian pixels, 0.220%). Epoch-3 pedestrian-component misses: small 45/52 (unchanged), medium 7/10 (up from 6/10), large 0/6 (unchanged). Confusion matrix (ground truth rows, prediction columns: background, lane, vehicle, pedestrian):

```text
1825719   25890   22608    6727
  12208   15777     414       0
  19508     162   55784     897
   2092      70     581    1631
```

## Scientific interpretation

Foreground mIoU improved by 3.54 percentage points compared with E02 and is slightly above the historical initialization (+0.33 points, different bridge runtime). Vehicle IoU increased by 12.70 points while lane IoU fell by 2.17 points. Pedestrian precision increased by 1.79 points and false-positive rate declined by 0.174 points, but recall decreased by 10.38 points. The medium pedestrian-component misses increased by one. Fixed-development loss decreased from 0.507602 to 0.500217. Training loss is not a fixed-input comparison because the training seeds differ across epochs.

Three epochs of one arm and 32 development images with severe class imbalance do not establish convergence, superiority, independent generalization, closed-loop adversarial robustness, live-camera validation, or embedded deployment readiness. No model is promoted. A matched comparison with R1/R2/R3 is needed; the reserved test partition remains untouched.
