# AHDS Experimental Protocol

## Physical-layer comparison

Five defensive strategies are evaluated:

- S0: Fixed sensing.
- S1: Exposure protection.
- S2: Probed exposure.
- S3: State-aware exposure.
- S4: Disturbance-aware defensive reconfiguration.

The canonical comparison and multi-scenario robustness experiments
are separate protocols and must not be pooled indiscriminately.

The multi-scenario evaluation includes 20 disturbance trials and
six benign trials.

Recovery analysis includes 21 evaluated disturbance episodes.

## Integrated comparative evaluation

Three system configurations are evaluated:

- A: Static full-frame sensing.
- B: Unprotected dynamic sensing.
- C: AHDS defensive dynamic sensing.

The archived integrated comparison contains:

- 4,320 system-frame observations.
- 1,440 matched frame groups.
- Four unique synthetic scenes.
- Six scenarios.
- Frozen epoch-38 perception checkpoint.

Sensor noise is disabled in the primary integrated comparison.

Foreground mIoU is aggregated from frame-level measurements.
These values are not recomputed pooled IoU measurements.

Event-active comparisons primarily evaluate C minus B.

## Statistical interpretation

Frames within a scene are temporally dependent.

Scenario and scene-level comparisons are descriptive.
No independent-frame significance test or composite superiority
score is used.

## Computational evaluation

Controlled P0/P1 comparisons establish optimization evidence.
Final computational reprofiling measures the integrated prototype.

These are separate executions and their timing values should not
be combined as a causal optimization estimate.

The validated CPU configuration uses two threads.

## Authoritative protocol references

- `results/module5/five_strategy_comparison/protocol_validation_report.json`
- `results/module5/five_strategy_comparison/runtime_configuration_snapshot.json`
- `results/module5/reproduction/controller_configurations.json`
- `results/module6/acquisition_ablation/ablation_protocol.json`
- `results/module6/acquisition_ablation/configuration_summary.csv`
- `results/module6/closed_loop_perception/experiment_protocol.json`
- `results/module6/heldout_evaluation/evaluation_protocol.json`
- `results/module6/model_training/training_protocol.json`
- `results/module6/recovery_analysis/analysis_protocol.json`
- `results/module6/spatial_sampling_refinement/sampling_protocol.json`
- `results/module7/bottleneck_attribution/attribution_protocol.json`
- `results/module7/computational_profiling/profiling_protocol.json`
- `results/module7/final_computational_reprofiling/profiling_protocol.json`
- `results/module7/integrated_research_evaluation/authoritative_metric_extraction/source_tables/results/module6/acquisition_ablation/configuration_summary.csv`
- `results/module7/integrated_research_evaluation/evidence_consolidation/exact_final_profiling/profiling_protocol.json`
- `results/module7/unified_evaluation/evaluation_protocol.json`
- `results/module7/unified_evaluation/protocol_manifest.json`

## Protocol preservation

The files listed above are indexed from the protected repository.
Their contents remain the authoritative configuration records.

This document summarizes the research methodology; it does not
replace the original experiment drivers or replay notebooks.
