# AHDS — Real-World Image-Based Evaluation

This directory documents the real-world image-based evaluation
of Adversarially-Hardened Dynamic Sensing (AHDS).

The central research objective remains physical-layer information
preservation through disturbance detection and defensive sensor
reconfiguration. Downstream perception provides a task-level
measure of the information retained by the sensing system.

## Experimental setting

- Dataset: Mapillary Vistas v1.2.
- Training partition: 128 images.
- Development partition: 32 images.
- Input resolution: 256 x 256.
- Input channels: simulated RGB sensor measurements and sampling mask.
- Output classes: background, lane markings, vehicle and pedestrian.
- Ignore label: 255.

Real-world images are used as relative linear RGB scene proxies.
Sensor observations are generated through the physics-informed
AHDS sensor simulator. These experiments do not constitute
physical camera or embedded hardware validation.

## Development results

| Experiment | Foreground mIoU |
|---|---:|
| Frozen synthetic model | 4.0521% |
| Initial real-world fine-tuning | 15.7298% |
| Optimized lightweight model | 18.5283% |
| Sensor-aware MobileNetV3-Small | 32.4466% |

Foreground mIoU is calculated over lane markings, vehicles and
pedestrians, excluding background and ignored pixels.

The selected MobileNetV3 candidate contains 961,364 parameters.
The architecture uses an ImageNet-pretrained encoder adapted
to four-channel sensor observations and a lightweight
segmentation decoder.

## Transfer-learning protocol

The controlled transfer-learning experiment used decoder warm-up
followed by partial encoder fine-tuning. Encoder BatchNorm
statistics remained frozen.

Geometric augmentation was applied before sensor simulation.
The selected candidate was obtained at epoch 16.
Training stopped after epoch 24.

## Interpretation

The transfer-learning experiment improved development foreground
mIoU by 13.9183 percentage points relative to the optimized
lightweight model.

The experiment changes architecture, initialization and training
procedures. The improvement cannot be attributed exclusively
to pretraining.

The research target of 60% foreground mIoU has not been met.
Independent test performance has not been evaluated.

## Reproducibility and data availability

The original synthetic benchmark remains preserved.

This publication checkpoint includes the sensor-aware architecture
and aggregate research results. Additional experiment harnesses
are subject to source and publication review.

Raw dataset imagery, semantic annotations, private acquisition
metadata, reserved test identifiers, training tensors and
optimizer states are not distributed in this directory.


<!-- AHDS:RW-03I-02-publication -->
## Dataset expansion and training readiness

The training partition has expanded from 128 to 512 images.
The original 32-image development partition remains unchanged.
The 64-image independent test reservation has not been accessed.

- [Dataset methodology and attribution](datasets/README.md)
- [Dataset statistics](datasets/dataset_statistics.json)
- [Dataset expansion summary](reports/dataset_expansion_summary.json)
- [Training readiness summary](reports/training_readiness_summary.json)
- [Current research progress](RESEARCH_PROGRESS.md)

Expanded-data training has not yet been performed.


## Real-world perception research update

The AHDS research framework retains its seven-module
architecture and physical-layer defensive sensing objective.
The completed synthetic benchmark remains frozen.

The current real-world image-based evaluation uses Mapillary
Vistas image proxies with 512 training samples, 32 development
samples and 64 reserved independent test samples. The independent
test set has not been accessed.

### Development perception results

| Metric | Historical transfer learning | Expanded training |
|---|---:|---:|
| Foreground mIoU | 32.446634% | 35.937824% |
| Pedestrian IoU | 16.364537% | 20.141160% |
| Pedestrian recall | 37.768633% | 26.748971% |

Expanded training improved foreground mIoU and pedestrian IoU
but reduced pedestrian recall. The original foreground mIoU
target of 60% remains unmet. No final perception model has
been selected.

### Diagnostic and redesign progress

Sensor-domain conditioning, activation distributions,
spatial information loss, objective gradients and prediction
interventions have been investigated.

No tested prediction intervention satisfied the complete
acceptance screen. Causal attribution remains incomplete.

A redesigned perception candidate has completed implementation,
numerical, interface and preliminary resource validation.

- Implementation checks: 62 passed.
- Numerical checks: 160 passed.
- Synthetic condition pairs: 28 validated.
- Historical parameters: 961,364.
- Redesigned parameters: 962,004.
- Historical MACs: 128,577,536.
- Redesigned MACs: 136,179,712.
- Parameter and MAC budgets: passed.

These results do not establish improved trained perception.
Controlled retraining remains pending.

### Outstanding research requirements

The original control-loop p95 latency target of 5 ms has
not been achieved. Preliminary perception inference timing
must not be interpreted as control-loop timing.

Final closed-loop real-world image evaluation, independent
test evaluation and final model selection remain pending.

The image-based experiments use relative linear RGB proxies,
not calibrated physical radiance. Physical camera validation,
embedded hardware validation and actual Learning to Sense
integration have not been established.

The latest accepted scientific task is RW-03I-05B-03.
The next scientific task is RW-03I-05C-01,
Controlled Retraining Protocol.

This publication is documentation-only. Redesigned
implementation source, model checkpoints, private research
reports and dataset sample identities are excluded.

See:

- [Perception redesign summary](reports/perception_redesign_summary.json)
- [Research evidence index](reports/research_evidence_index.json)
- [Publication manifest](publication_manifest_rw03i05b.json)
