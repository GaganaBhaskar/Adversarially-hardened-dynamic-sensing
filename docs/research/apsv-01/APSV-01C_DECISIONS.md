# APSV-01C decisions

## APSV-01C-D01 — Use the M3 joint-controller operating envelope

The observability sweep uses 1–30 ms exposure and gain 1–3, matching the M3 `JointControllerConfig`. The active-probe helper has a separate minimum-exposure guard; the bounds must be reconciled before runtime integration.

## APSV-01C-D02 — Keep observability distinct from trust and attack attribution

`RELIABLE`, `RECOVERABLE` and `UNOBSERVABLE` are measurement-quality classes under an assumed sensor model. They do not represent semantic trust, attack detection or intent. `RECOVERABLE` is not a guarantee of image reconstruction.

## APSV-01C-D03 — Treat the per-pixel envelope as an oracle upper bound

The analyzer receives a known M1 scene-intensity proxy. Its per-pixel best class across 40 configurations is not available from a live capture and cannot be applied as independent pixel-wise exposure settings. Per-configuration summaries are retained to expose the global-setting trade-off.

## APSV-01C-D04 — Keep real-RAW-derived sequence groups separate

The two accepted DNG-derived calibration sequences have different exposure metadata. Aggregate results remain separate. The 4×4 phase-averaged normalized Bayer mosaics are texture/intensity proxies only; no RGB, HDR, radiance or camera-calibration claim is made.

## APSV-01C-D05 — Preserve uncalibrated assumptions and sensitivity strata

SNR and clipping cutoffs remain exploratory. Conversion-factor and read-noise strata are sensitivity analyses, not fitted sensor parameters. The Gaussian clipping-risk approximation is checked against M2, not against a physical camera.

## APSV-01C-D06 — Do not integrate the oracle map into M5/M6

APSV-01D must first test information-preserving global control against clipping, dark/midtone SNR, clean-reference MAE and recovery smoothness. No M5/M6 behavior or independent test partition is changed by APSV-01C.

## APSV-01C-D07 — Preserve raw per-image summaries and categorical maps privately

The 12,800 per-image configuration rows, 320 per-image reachability rows, and 350 synthetic/real pixel-map bundles are preserved in the private evidence archive. The public branch contains only aggregate tables and hashes. Private rows use sequence and anonymous frame ordinal only; source-DNG identifiers, source hashes, camera counters and raw DNG payloads are not included.
