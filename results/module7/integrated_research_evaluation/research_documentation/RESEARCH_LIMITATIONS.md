# AHDS Research Limitations

## Experimental Scope

- Synthetic optical scenes and disturbances.
- Four unique scenes in integrated comparative evaluation.
- Limited noise seeds in Module 5.
- Noise disabled in integrated comparative evaluation.

## Statistical Scope

- Consecutive frames are temporally dependent.
- Scenario-level means are descriptive.
- No population-level statistical significance claimed.
- No composite superiority score.

## Physical Scope

- Fixed gain and disabled Module 3 adaptation in Module 5 robustness experiments.
- Physical disturbance detection does not establish malicious intent.
- Physical censoring and semantic quality are distinct objectives.
- Exposure and ROI contributions are not fully isolated.

## Computational Scope

- Host CPU timing variability.
- Historical and final profiling are separate executions.
- Controlled P0/P1 comparison is primary optimization evidence.
- The final 5 ms controller target remains unmet.

## Deployment Scope

- Ideal sample reduction is not measured bandwidth or energy.
- Real-world image-based evaluation remains pending.
- Physical camera and embedded hardware validation remain pending.

## Computational target

Final controller p95:

26.688045 ms

Controller target:

5.00 ms

Target met:

False

Remaining p95 speedup requirement:

5.337609x

## Reproducibility boundary

All 208 regression tests passed in the final repository
validation. Historical evidence integrity was verified.

This does not constitute an independent reproduction of all
experiments in a clean environment.

## Interpretation boundary

Physical disturbance awareness is not malicious-intent
classification.

Reduced censoring does not guarantee semantic recovery.

Ideal sample-count reduction is not measured hardware energy
or bandwidth reduction.

## Remaining research milestones

1. Freeze the complete synthetic benchmark.
2. Create the final synthetic repository checkpoint.
3. Perform real-world image-based evaluation.
4. Evaluate generalization and document limitations.
5. Conduct physical camera and embedded validation separately.
