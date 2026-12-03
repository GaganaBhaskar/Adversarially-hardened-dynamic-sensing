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


## RW-03I-05B — Perception redesign research checkpoint

### Accepted scientific work

- Diagnostic investigation completed within its defined scope.
- Redesign specification completed.
- Architecture implementation checks completed.
- Numerical, interface and resource validation completed.
- Synthetic benchmark preserved without modification.

### Outstanding scientific work

- Controlled retraining of the R0-R3 configurations.
- Development-set candidate acceptance.
- Integrated defensive sensing evaluation.
- Control-loop computational performance optimization.
- Independent test evaluation after protocol and model freeze.
- Final research consolidation.

The current expanded-training foreground mIoU is 35.937824%.
The original target remains 60%.

Pedestrian recall decreased from 37.768633% to 26.748971%.
This regression remains an explicit research acceptance issue.

The 5 ms control-loop p95 target remains unmet.

### Research evidence and publication

Thirty-one research report identities have been reconciled
into the reviewed research evidence index.

The private research journal and scientific artifacts remain
separate from this public documentation.

The publication does not include the redesigned architecture
source, model weights, private reports or dataset identifiers.

No scientific experiment was repeated for this publication.
No independent test data was accessed.

Last accepted scientific task: RW-03I-05B-03.

Next scientific task: RW-03I-05C-01,
Controlled Retraining Protocol.
