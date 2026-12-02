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
