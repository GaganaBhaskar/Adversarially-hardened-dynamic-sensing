# APSV research decisions

## APSV-D01 — Keep the frozen baseline untouched

The existing main branch and v1.0.0-synthetic release remain reference artifacts. APSV implementation is additive on a dedicated research branch. No existing source, results, tags or historical artifacts are overwritten.

## APSV-D02 — Reuse, do not duplicate, the existing M2 noise implementation

The current M2 already implements Poisson shot noise, Gaussian read noise, full-well clipping, gain and ADC quantization. APSV-01A uses those mechanisms as currently implemented. Dark current, fixed-pattern/correlated noise, rolling shutter, CFA/spectral response and sensor calibration are deferred and remain explicit limitations.

## APSV-D03 — Separate active physical verification from M5 recovery probing

M5 probes whether a higher exposure can be safely restored. APSV's M3/M4 probe asks whether observed measurements follow a predicted sensor response after a deliberate exposure perturbation. These are distinct control objectives and should not share labels or be conflated in evaluation.

## APSV-D04 — Do not infer attack intent from physical inconsistency

Natural flicker, scene motion, camera motion, changing headlights and other temporal changes can violate the stationary-scene scaling model. The initial detector outputs CONSISTENT, INCONSISTENT or INDETERMINATE; it does not output attack_detected.

## APSV-D05 — Keep independent evaluation sealed

APSV development and threshold work must use the approved development material only. The reserved independent partition remains untouched until model/protocol freeze and separate authorization.
