# Scientific limitations

AHDS is a seven-module research prototype. The frozen synthetic benchmark and historical development measurements support bounded claims, not deployed physical security guarantees.

- The 5 ms CPU control-loop p95 target remains unmet. Historical A/B/C controller p95 was 13.7101/21.9037/26.6880 ms; perception latency is a separate quantity.
- Physical camera calibration is incomplete. Module 2 lacks Bayer/spectral response, dark current, correlated and fixed-pattern noise, rolling shutter and temperature effects. Its electron and ADC settings are assumptions.
- Real-image experiments use relative linear RGB proxies and simulated sensor observations, not calibrated radiance or acquired RAW validation.
- Primary integrated synthetic evaluation disabled noise. It cannot establish noise-aware closed-loop robustness.
- Embedded hardware deployment, physical bandwidth/energy savings and capture-to-control real-time feasibility remain pending.
- Development foreground mIoU improved to 35.937824%, below the 60% objective. Pedestrian recall regressed; no final accepted candidate or independent generalization result is established.
- Development selection is repeated, data coverage is small, and architecture/training changes confound attribution. Accepted numerical implementation checks do not demonstrate improved trained performance.
- Synthetic frames are temporally dependent. C versus B changes multiple controls; canonical S4 protection trades off quantization/radiometric quality. Universal superiority is not established.
- SIDD pilot validation has one held-out public training scene and one phone. Reference noise, capture dependence, lighting/exposure differences, clipping and alignment can bias estimates. No real SIDD results exist in this package.
- Disturbance detection is not malicious-intent attribution. Image quality does not imply semantic safety, and sample-count reductions do not measure sensor readout savings.
- Comprehensive originality relative to literature has not been established. THEORY-01 must distinguish prior adaptive exposure, robust detection, active sensing and noise-modeling results from AHDS-specific evidence.
- Historical regression counts are recorded results, not tests rerun for PUB-01A. Complete historical reproduction and current platform portability are not established.

Independent evaluation remains reserved. This publication contains no reserved identifiers, labels, sample files, selection details or test metrics. Detailed private evidence and unpublished redesign implementation remain outside the publication delta.
