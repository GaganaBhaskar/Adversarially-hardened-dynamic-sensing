# PHY-VAL-01C-03E / 04D — full real-RAW calibration acquisition and diagnostic review

**Acquisition passed; scientific noise calibration inconclusive.**  
28 December 2026. 80 distinct real Samsung Galaxy S6 (SM-G925I) ISO-100 native Bayer DNG captures, across the two preregistered SIDD-CC calibration instances (40 each). Each fixed top-left 512 × 512 native mosaic crop was verified against its original DN and phase map; the two 20-frame groups are disjoint. The first group supplies temporal observations, the second a finite-reference mean, not noiseless truth. No resizing, demosaic, white balance, reorientation, or post-hoc scene/crop selection. The prior 60 admitted captures were reused.

Scene 0008 has nominal 1/100 s exposure; 0051 nominal 1/60 s (recorded DNG exposure 16666666/1000000000 s). Noise parameters are not fit. No held-out physical validation scene, AHDS reserved independent perception test sample, or scientific optimizer was accessed. The frozen simulator and synthetic benchmark are unchanged.

## Preregistered diagnostics

| Scene | Phase | Observation mean range / median SD | Reference mean range / median SD | Pair/temporal variance | Clipped fraction | Supported bins |
|---|---|---:|---:|---:|---:|---:|
| 0008 | G1 | 0.0201 | 0.0277 | 0.9452 | 0.00000000 | 5 |
| 0008 | R | 0.0168 | 0.0212 | 0.9475 | 0.00000000 | 3 |
| 0008 | B | 0.0177 | 0.0155 | 0.9477 | 0.00000000 | 4 |
| 0008 | G2 | 0.0208 | 0.0313 | 0.9456 | 0.00000000 | 5 |
| 0051 | G1 | 2.0792 | 0.0238 | 0.8777 | 0.00000076 | 6 |
| 0051 | R | 1.3011 | 0.0144 | 0.9507 | 0.00000000 | 2 |
| 0051 | B | 1.8189 | 0.0329 | 0.8924 | 0.00000000 | 4 |
| 0051 | G2 | 2.0836 | 0.0251 | 0.8757 | 0.00000000 | 7 |

The prior protocol's stationarity review threshold is 0.25 times median temporal SD (frame-mean range); primary-bin clipping must be below 0.1%, adjacent-pair/temporal variance ratio 0.8–1.2, and five supported reference-intensity bins per phase. Clipping and pair/temporal variance gates pass in all eight scene-phase rows. Scene 0008 does not trigger stationarity review. Scene 0051 triggers review in all four observation phases, but not the reference phases. These differences are not evidence of a specific physical cause.

Across both scenes the supported-bin union is G1=8, R=4, B=5, G2=8. The red phase falls below the five-bin gate. Fixed Hann-windowed, integer-only phase correlation estimates yield 0/780 nonzero estimates for 0008 and 142/780 for 0051 (including 14/156 full-plane estimates). These are diagnostics, not calibrated displacement estimates; subpixel motion cannot be excluded and no registration correction was applied.

## Decision

Do not fit/freeze noise coefficients or open locked validation samples. The approved stationarity and support gates are not satisfied, and full alignment/stochastic diagnostic acceptance is not established. This is a valid negative/inconclusive scientific outcome, not evidence of successful physical calibration. A separately approved revised acquisition with controlled illumination, more intensity support and independently stable scenes is required before fitting. Do not tune thresholds or substitute scenes within this frozen protocol. Hardware-in-the-loop optical disturbance defense, real-world downstream perception and embedded timing remain separate unresolved objectives. No claim of absolute radiometric calibration, confirmed sensor-noise adequacy, or real physical attack defense is made.

## Provenance

Pinned SIDD-CC source revision: `6d0169e354f11ce3d98c1ffa214f9acf9d373155`. Approved ISO-100 split SHA256: `1c40733bbd9bc17131de93e059f2ab32d4d155c9bb1fb69868014c438f90188a`. Existing 03D publication retained. New source and numerical records archived privately; only aggregates and methodology suitable for the public research branch.

Dataset reference: [SIDD](https://abdokamel.github.io/sidd/index.html), Abdelhamed, Lin and Brown, CVPR 2018; SIDD-CC native DNG distribution used at the pinned revision.
