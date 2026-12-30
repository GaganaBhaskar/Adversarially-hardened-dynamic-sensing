# APSV-01B decisions

## APSV-D06 — Add temporal bracketing as an analysis path, not an attack classifier

Use the A-before / B-probe / A-after sequence to interpolate the expected B response at the B timestamp. Preserve CONSISTENT, INCONSISTENT and INDETERMINATE semantics. No attack label is introduced.

## APSV-D07 — State the temporal interpolation assumption

A-B-A midpoint interpolation is justified only when the probe timestamp is bracketed and per-pixel irradiance is approximately linear between the A capture centers. It does not compensate for arbitrary temporal modulation or spatial motion.

## APSV-D08 — Keep motion and non-linear flicker as explicit confounders

Object motion, camera motion, global/localized periodic flicker and transient pulses remain possible causes of INCONSISTENT output. Do not use inconsistency as an attack attribution or as an M5 trigger without additional evidence and confounder handling.

## APSV-D09 — Keep clipping and low signal as unobservable

Exclude clipped/full-scale pixels and measurements below the signal floor. Return INDETERMINATE when the valid-pixel gate is not met. Do not force an answer for low-SNR or fully saturated frames.

## APSV-D10 — Do not claim a steady-source distinction

A steady localized optical source follows the same exposure-scaling law as a steady natural source in this model. APSV exposure scaling alone cannot identify source intent.

## APSV-D11 — Preserve research-branch isolation

The APSV-01B work is additive on `research/apsv-01a-active-physical-self-verification`. Frozen `main` and `v1.0.0-synthetic` remain unchanged. The APSV-01A specification header contains a shorter branch-name typo; the actual verified branch is the name above.

## APSV-D12 — Gate the next integration

Do not integrate A-B-A status into M5 or M6. Proceed to per-pixel observability analysis (APSV-01C) first, with thresholds still treated as uncalibrated and independent evaluation kept sealed.


## APSV-D13 — Use the 80 DNG-derived arrays only as texture proxies

The 80 previously accepted normalized Bayer mosaics may be used in a separately versioned synthetic replay as relative intensity/texture inputs. Their native-DN normalization is not radiance calibration. The 4×4 phase-averaged proxy is not demosaiced RGB. No source DNG payload, image array or per-image source hash is published.

## APSV-D14 — Keep the original acquisition and split boundaries

The real-RAW proxy extension uses only the two already approved calibration sequences (40 observations each). It does not access validation scenes or the reserved independent perception test. The two sequences have different recorded exposure groups; their absolute normalized brightness values are not pooled as a cross-scene radiometric comparison.

## APSV-D15 — Do not describe the source set as HDR or as a physical A-B-A capture

The 80 inputs are single-exposure DNG captures. A/B/A exposure changes and disturbances in APSV-01B-R are simulated by M2. This extension is a real-image-derived software replay, not an HDR bracket, physical camera experiment, or physical optical attack test.
