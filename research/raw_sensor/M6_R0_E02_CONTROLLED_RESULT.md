# M6-R0-E02 — controlled real-image-derived perception continuation

**Scope:** R0 (961,364 parameters), epoch 2 of the reconstructed four-arm, 40-epoch-per-arm M6 plan. The authorized continuation is limited to this epoch; no subsequent training is authorized. The historical synthetic benchmark and seven-module AHDS architecture remain unchanged.

## Controlled execution and reproducibility

- 512 newly epoch-seeded training observation/label pairs and the identical 32 fixed development pairs (256 × 256); no reserved independent-test access. These are real-image-derived observations under modeled sensing, not live-camera measurements. The observation volume was verified by SHA-256 and archive readback. Reconstructed deterministic preprocessing matched all eight original shard manifests; the outer archive was newly sealed, not claimed to be identical to the previous temporary container.
- Strict model/optimizer/RNG restore from the accepted epoch-1 state; unchanged Stage A AdamW, deterministic FP32, batch size four, 128/128 new optimizer updates, optimizer step 128 to 256. No unresolved journal step and no raw partition reads during training.
- Free offline Kaggle Tesla T4, Python 3.13.16, PyTorch 2.11.0+cu130, torchvision 0.26.0+cu130, NumPy 2.1.3, CUDA 13.0, cuDNN 92700, one CPU thread. Training plus fixed development evaluation: 21.664 s (not an embedded latency measurement). Mean training batch loss: 0.545027; mean development batch loss: 0.507602.
- Serialized model, optimizer, RNG, journal and prediction readback exact. The sealed scientific evidence was verified through two independent private provider readbacks. Only aggregate metrics are published; no private observations, masks, or model checkpoints.

## Fixed development-set results

| Metric | Historical R0 initialization | R0 epoch 1 | R0 epoch 2 | E02 − E01 (percentage points) |
|---|---:|---:|---:|---:|
| Foreground mIoU | 32.45% | 25.73% | 29.24% | +3.51 |
| Background IoU | 95.39% | 92.18% | 93.73% | +1.55 |
| Lane IoU | 31.98% | 24.89% | 31.11% | +6.22 |
| Vehicle IoU | 49.00% | 40.63% | 43.11% | +2.49 |
| Pedestrian IoU | 16.36% | 11.68% | 13.49% | +1.81 |
| Pedestrian pixel precision | 22.41% | 13.77% | 15.83% | +2.06 |
| Pedestrian pixel recall | 37.77% | 43.53% | 47.67% | +4.14 |
| Pedestrian pixel false-positive rate | 0.288% | 0.601% | 0.558% | -0.042 |

The 32-image development partition contains 1,990,068 valid pixels, of which 4,374 (0.220%) are pedestrian. Small pedestrian-component misses changed from 47/52 to 45/52, medium misses from 9/10 to 6/10, and large misses remained at 0/6. Epoch-2 confusion matrix (ground truth rows, prediction columns; background, lane, vehicle, pedestrian):

```text
1785743   17402   68384    9415
  12149   14260    1986       4
  10959      13   63713    1666
   1210      21    1058    2085
```

## Scientific interpretation

Compared with epoch 1, foreground mIoU increased by 3.51 percentage points. Each foreground class IoU improved, pedestrian precision and recall improved, and the pedestrian false-positive rate declined. Fixed-development mean loss decreased from 0.520126 to 0.507602. However, foreground mIoU is still 3.21 percentage points below the historical R0 initialization, which had a different bridge runtime. This is partial recovery relative to E01, not demonstrated overall improvement over initialization. The training observation seeds differ by epoch, so training loss alone is not a controlled fixed-input comparison.

Two epochs of one arm and 32 development images, with severe class imbalance, do not establish convergence, independent generalization, adversarial robustness, physical-camera validation, or embedded deployment readiness. No model is promoted. Further matched arms, closed-loop evaluation, and independent validation require separately approved protocol gates. The reserved test partition remains untouched.
