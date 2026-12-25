# PHY-VAL-01C-03D-R01 — second-scene native RAW calibration observations

**Date:** 2026-12-25. **Scope:** real-world RAW normalization and calibration input acquisition, not calibrated physical sensor validation or model performance.

The approved ISO-100 SIDD DNG protocol, scene partition, fixed native 512 × 512 top-left mosaic crop, and per-phase (DN − black)/(white − black) normalization are unchanged. Scene 0008's 40 accepted captures were not reacquired or recomputed. This batch processes scene 0051 ordinals 1–20 (calibration observations), camera counters 11891–11910; distinct references 21–40 remain pending.

## Metadata correction and results

The first attempt blocked on the DNG exposure tag. The camera's stored exact rational is 16,666,666/1,000,000,000 seconds, differing from the nominal 1/60 second by −2/3 nanosecond. The DNG records EXIF orientation 6. The correction requires exactly this stored representation and checks ISO 100, TIFF/EXIF agreement, LibRaw flip 6, native mosaic equality, active area, CFA, black and white levels. No orientation rotation, demosaic, white balance, clipping, or spatial gain correction is applied. The initial DNG is reused from the sealed failed attempt; no accepted experiments are repeated.

| Check | Result |
| --- | ---: |
| Second-scene admitted observations | 20/20 |
| Distinct real calibration captures across both scenes | 60/80 |
| Native mosaic dimensions | 3000 × 5328 |
| Fixed crop | 512 × 512 |
| Normalized pixels | 5,242,880 |
| Normalized range | 0–0.7624633312 |
| Maximum float32 rounding error | 2.9541e−8 |
| Below-black / at-or-above-white pixels | 0 / 0 |
| At-black pixels | 2 |
| Direct phase check / DN round trip | Exact, 20/20 |
| Independently verified batch manifest payloads | 128/128 |

The four Bayer-phase mean DN ranges across these 20 observations were approximately 412.86–466.12, 142.51–160.95, 269.67–305.03, and 419.57–473.81. This variation is **not** a stationarity acceptance or noise-fit result. Burst alignment, temporal stationarity, supported signal bins and residual noise modeling must be evaluated before any calibration claim. The DNG embedded NoiseProfile was recorded, not fitted or treated as physical ground truth.

Reproducibility: immutable upstream source revision `6d0169e354f11ce3d98c1ffa214f9acf9d373155`; split SHA-256 `1c40733bbd9bc17131de93e059f2ab32d4d155c9bb1fb69868014c438f90188a`; source cell SHA-256 `d972cefd5de3bc9e5ab068a4578970b913bae3b16082a48f354618fffd6193d4`; batch manifest SHA-256 `91053ef36d143e62faa3a9fea5afcd72112456c2ae9445606191e069fc88d76a`. Raw captures and private package remain outside the public repository.

No held-out physical validation scene or reserved independent perception-test sample was accessed; no optimizer updates or new training. The synthetic benchmark, original methodology, main and release tags are unchanged. This advances the real-world RAW input acquisition milestone; it does not establish hardware-in-the-loop timing, physical radiometric calibration, defense performance, or embedded deployment.

**Next:** collect the approved 0051 reference frames (21–40), then evaluate stationarity and alignment across both complete calibration bursts prior to fit/freeze and the approved held-out evaluation.
