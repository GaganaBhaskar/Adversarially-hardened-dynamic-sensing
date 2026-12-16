# AHDS research questions

1. **Sensor realism:** Over which signal/ISO/CFA strata does frozen Module 2 fail a prespecified normalized variance tolerance? Compare frozen moments, constant noise, affine calibration and device NLF on separate scenes. An affine fit does not identify absolute electron parameters.
2. **Noise-aware defense:** Does a separately versioned noise-aware observation model reduce benign false alarms while preserving recovery and downstream perception? Use paired scenes/noise draws, censoring and semantic metrics; preserve the original comparator and control ablations.
3. **Defensive value:** When do acquisition interventions help or harm relative to fixed sensing and conventional adaptation? Report underexposure, quantization, loss of coverage and class-specific recall alongside censoring reduction.
4. **Perception:** Can development acceptance be reached without sacrificing pedestrian recall under the existing R0–R3 protocol? Do not redefine that protocol or use independent samples to resolve development choices.
5. **Embedded feasibility:** Which measured stages dominate p95 and p99 latency, memory and power? Does reduced sampling change actual camera readout or merely downstream computation?
6. **Observability:** Which disturbances are distinguishable from benign illumination under limited, clipped observations? State non-identifiability cases rather than claiming intent detection.
7. **Closed-loop foundations:** Under stated sensor/noise and disturbance assumptions, can a bounded controller maintain exposure constraints and recover without persistent oscillation? Define states, actions, sampling delay, saturation and feasible sets before proposing stability arguments. Analyze counterexamples and model mismatch.
8. **Decision theory:** What measurement/semantic/latency trade-off is optimized, and which comparisons support causality? Separate empirical multi-objective trade-offs from guaranteed optimality.
9. **Originality and external validity:** Which contributions remain after a documented comparison with adaptive exposure, robust control, active perception and RAW noise modeling literature? Independent evaluation follows model/protocol freeze and separate authorization.

These are prospective questions. No new theorem, physical validation or literature-wide priority claim is asserted by this documentation.
