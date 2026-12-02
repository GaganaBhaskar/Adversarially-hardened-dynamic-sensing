# Sensor-Aware Real-World Methodology

## Scene preparation

Real-world RGB images are center-square cropped and converted
from sRGB into relative linear RGB scene proxies.

RGB data is resized using bilinear interpolation. Semantic
annotations use nearest-neighbor interpolation.

The resulting semantic representation contains four AHDS classes
and an ignored-pixel label.

## Sensor observations

The baseline observation configuration uses 10 ms exposure,
unit gain, disabled sensor noise and full-frame sampling.

The downstream model receives the simulated sensor RGB output
and an explicit sampling-mask channel. Original RGB scenes
are not supplied directly as a bypass around sensor simulation.

## Model adaptation

Training data is used for parameter updates.
Development data is used for checkpoint selection.

The independent test partition remains reserved and must not
be used for architecture selection, hyperparameter tuning or
training.

## Evaluation

The primary downstream metric is pooled foreground mean
intersection over union across lane markings, vehicles and
pedestrians.

The current results describe clean development observations.
They do not yet establish real-world disturbance robustness
or final independent-test generalization.

## Benchmark preservation

The original seven-module synthetic implementation and its
frozen benchmark evidence remain unchanged.


<!-- AHDS:RW-03I-02-publication -->
## Expanded dataset preparation — RW-03I-01 / RW-03I-02

The training partition contains 512 images, including all
128 original training samples. The development partition
remains fixed at 32 images.

The independent test reservation contains 64 images and
remains inaccessible to training and development evaluation.

Clean sensor observations use exposure 10 ms, gain 1.0,
disabled sensor noise, disabled dynamic adaptation and
disabled defensive reconfiguration. The fourth input channel
is initialized to one.

Historical training and development sensor observations
were reproduced bitwise exactly for all 160 samples.

The expanded training class weights are computed using
inverse square-root valid-pixel frequency, normalized to
arithmetic mean one. Ignore label 255 is excluded.

The original vectorized weighted cross entropy and
foreground soft Dice objective is retained.

These results establish training readiness, not improved
generalization or physical hardware validation.
