# Real-world evaluation dataset

AHDS uses selected images and semantic annotations from
Mapillary Vistas v1.2 for real-world image-based evaluation.

Dataset provider: Mapillary.

Official dataset access:
https://www.mapillary.com/dataset/vistas

## Experimental partitions

| Partition | Images |
|---|---:|
| Original training | 128 |
| Additional training | 384 |
| Expanded training | 512 |
| Development validation | 32 |
| Reserved independent test | 64 |

The expanded training partition preserves the original
128 training samples. The development partition remains
unchanged. The independent test reservation has not been
accessed for training or evaluation.

## Preparation methodology

Images are center-cropped, converted from sRGB to relative
linear RGB, and resized to 256 x 256 pixels using bilinear
interpolation. Segmentation masks use nearest-neighbor
interpolation.

The relative linear RGB values are image-derived proxies,
not calibrated measurements of physical scene radiance.

## Semantic class mapping

| AHDS class | Original Vistas label IDs |
|---|---|
| Background (0) | 0–18, 25–51 |
| Lane (1) | 24 |
| Car (2) | 55 |
| Pedestrian (3) | 19 |
| Ignore (255) | 20–23, 52–54, 56–65, 255 |

## Sensor preparation

Clean training observations are generated using the
physics-informed AHDS Module 2 sensor simulator.

Exposure is 10 ms, gain is 1.0, and sensor noise,
dynamic adaptation and defensive reconfiguration
are disabled for this clean preparation stage.

The fourth model input channel is an observability
channel initialized to one.

## Dataset access and redistribution

Raw images, original annotations, private sample identifiers,
access credentials, signed download URLs and prepared
tensor files are not redistributed in this repository.

Researchers should obtain dataset access from the provider
and comply with the applicable dataset terms.

Redistribution permissions have not been independently
verified for this project.

This evaluation uses simulated sensor observations derived
from real-world images. It does not establish validation
using a physical camera or deployed embedded hardware.


## Dataset coverage interpretation

The aggregate coverage figures retain their original
experimental labels. In these figures, `vehicle` refers
to the selected Vistas car class (original label ID 55),
not all vehicle categories.

The pedestrian image coverage increased from 32 to 132
eligible images. However, pedestrian representation among
valid pixels decreased from approximately 0.508% to 0.349%.

Image-level coverage and pixel-level class balance are
therefore reported separately. The expanded class weights
account for the observed valid-pixel frequencies.
