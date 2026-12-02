# AHDS real-world research progress

## Current research status

The seven-module synthetic AHDS prototype is completed
and frozen. The current phase investigates real-world
image-based evaluation using simulated sensor observations.

## Completed real-world milestones

| Milestone | Result |
|---|---|
| Initial fine-tuning | 15.7298% development foreground mIoU |
| Training optimization | 18.5283% development foreground mIoU |
| Transfer learning | 32.446634% development foreground mIoU |
| RW-03I-01: Dataset expansion | 128 to 512 training images |
| RW-03I-02: Training readiness | Technical validation passed |

## Dataset expansion

The training partition has increased fourfold while
retaining the original development partition.

The expanded dataset contains 512 training images and
32 development images. A separate reservation of 64
independent test images remains untouched.

## Training readiness

- 2,176 expanded sample file identities verified.
- 640 historical sample file identities preserved.
- 160 historical sensor observations reproduced bitwise.
- 298 model state entries restored exactly.
- Historical development confusion matrix reproduced exactly.
- Development foreground mIoU reproduced at 32.446634%.
- Loss edge-case and gradient readiness checks passed.
- 838 protected synthetic research files preserved.

No expanded-data training or independent test evaluation
has been performed at this checkpoint.

## Next research milestone

RW-03I-03: Expanded Dataset Transfer Learning.

The research objective is to improve foreground perception
performance while preserving the physics-informed sensing
methodology and independent test isolation.

## Limitations

The current development partition is small. Development
performance does not establish independent generalization.

Image-derived relative linear RGB is not calibrated
physical radiance. Real-world image-based simulation is
distinct from physical camera and embedded deployment
validation.

The synthetic control-loop latency target of 5 ms at p95
was not achieved in the frozen CPU evaluation.
