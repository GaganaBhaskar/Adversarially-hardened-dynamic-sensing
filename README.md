# AHDS: Adversarially-Hardened Dynamic Sensing

### Closed-Loop Physical-Layer Self-Defense for Adaptive Smart Sensors

![Research status](https://img.shields.io/badge/Synthetic%20Prototype-Completed-brightgreen)
![Python](https://img.shields.io/badge/Python-3.13-blue)
![PyTorch](https://img.shields.io/badge/Framework-PyTorch-orange)
![Tests](https://img.shields.io/badge/Regression%20Tests-208%20Passed-brightgreen)

AHDS investigates how adaptive smart sensors can detect abnormal physical-layer measurements and autonomously reconfigure acquisition to preserve reliable downstream perception under optical interference. It integrates optical modeling, physics-informed sensor simulation, adaptive acquisition, disturbance assessment, defensive control, semantic perception and computational evaluation.

**Status:** Seven-module synthetic prototype completed, evaluated, documented and frozen. [Frozen release: v1.0.0-synthetic](https://github.com/GaganaBhaskar/Adversarially-hardened-dynamic-sensing/tree/v1.0.0-synthetic).

Current extension: real-image development evidence is reconciled below; RAW validation is prepared but not executed. Physical camera calibration and embedded deployment remain incomplete. See [the approved roadmap](docs/RESEARCH_ROADMAP.md).
## Follow-up study: active sensing (simulation only)

Code and results are on the
[APSV branch](https://github.com/GaganaBhaskar/Adversarially-hardened-dynamic-sensing/tree/research/apsv-01a-active-physical-self-verification).

- **Exposure probe:** a 20% A-B-A probe added no detection over comparing
  unperturbed frames (A-A-A).
- **Static scenes:** two-exposure fusion had lower error than the S4 defense.
- **Motion:** S4 had lower error than unaligned fusion once motion was large
  (about 4 to 8 px with the long exposure as reference, on 256 px frames).

Limitations: synthetic scenes, uncalibrated sensor model, no aligned HDR
baseline, no motion blur, and no physical camera tests.
## When should a camera adapt one exposure instead of fusing two?

![How motion affects each method](https://raw.githubusercontent.com/GaganaBhaskar/Adversarially-hardened-dynamic-sensing/research/apsv-01a-active-physical-self-verification/docs/research/apsv-01/figures/motion_crossover.png)

This study maps where each approach works best (simulation). Two-exposure
fusion is stronger for static scenes. Single-capture adaptive control is
stronger than unaligned fusion under large motion.

**Next steps:** aligned HDR baselines and physical camera validation.

[Read the full study](https://github.com/GaganaBhaskar/Adversarially-hardened-dynamic-sensing/blob/research/apsv-01a-active-physical-self-verification/docs/research/apsv-01/STUDY.md)

## 1. Research Motivation

Conventional adaptive sensing adjusts exposure, gain and spatial sampling to improve measurement quality and efficiency. Optical disturbances can corrupt both current measurements and subsequent acquisition decisions. AHDS investigates intervention directly within the sensing feedback loop rather than relying solely on downstream image processing.

## 2. Research Question and Objectives

Can an adaptive sensing system identify abnormal physical-layer measurements and autonomously reconfigure acquisition to preserve useful information and reliable perception under optical interference?

- Model optical disturbances and sensor-level measurement effects.
- Establish conventional dynamic sensing baselines and physical-layer disturbance detection.
- Develop disturbance-aware defensive reconfiguration.
- Evaluate information preservation, semantic performance, recovery, sampling efficiency and computational feasibility.
- Establish a reproducible experimental foundation.

## 3. Central Research Contribution

AHDS combines physics-informed sensing, exposure-aware observation, spatial and temporal evidence, persistent disturbance memory, defensive exposure control and adaptive spatial sampling. The central contribution is their integration into a closed-loop physical-layer defensive sensing architecture. Originality relative to the complete published literature and physical hardware effectiveness have not been established.

## 4. System Architecture

```mermaid
flowchart TD
    M1[Scene and Optical Environment] --> M2[Physics-Informed Sensor Simulator]
    M2 --> M3[Dynamic Sensing Controller]
    M2 --> M4[Physical-Layer Anomaly Detection]
    M3 --> M5[Defensive Reconfiguration Controller]
    M4 --> M5
    M3 -->|Nominal acquisition| M2
    M5 -->|Defensive reconfiguration| M2
    M5 -->|Sensing coordination| M3
    M2 --> M6[Downstream Perception]
    M2 --> M7[Evaluation and Edge Profiling]
    M3 --> M7
    M4 --> M7
    M5 --> M7
    M6 --> M7
```

Modules 3, 4 and 5 form the central feedback system with Module 2. This is a conceptual architecture, not an exact software call graph.

## 5. Implementation Status

All seven modules are implemented; historical final repository validation recorded 208 passing regression tests. Those tests were not rerun for PUB-01A.

| Module | Component | Implemented capabilities |
|---|---|---|
| M1 | Scene and Optical Environment | Procedural scenes, illumination conditions, localized and distributed optical disturbances, temporal pulses and benign changes |
| M2 | Physics-Informed Sensor Simulator | Exposure-dependent photoelectrons, shot/read noise, full-well saturation, gain and ADC quantization |
| M3 | Dynamic Sensing Controller | Exposure and gain control, saturation feedback, ROI allocation and sparse background sampling |
| M4 | Physical-Layer Anomaly Detection | Saturation, robust temporal compensation, evidence fusion, disturbance assessment and state tracking; P1 separable pooling |
| M5 | Defensive Reconfiguration Controller | Reactive, probed and state-aware exposure control, exposure-aware observation, disturbance memory and defensive reconfiguration |
| M6 | Downstream Perception | Procedural segmentation dataset, lightweight segmentation, losses, metrics, acquisition experiments and recovery analysis |
| M7 | Evaluation and Edge Profiling | Information preservation, integrated evaluation, CPU profiling, optimization and archival |

## 6. Experimental Methodology

Controlled scenes, defined disturbance intervals and matched comparisons support the synthetic experiments.

| Strategy | Description |
|---|---|
| S0 | Fixed acquisition |
| S1 | Reactive exposure protection |
| S2 | Probed exposure protection (reconstructed behavioral comparator) |
| S3 | State-aware exposure control |
| S4 | Disturbance-aware defensive reconfiguration |

| System | Description |
|---|---|
| A | Fixed full-frame sensing |
| B | Conventional adaptive sensing |
| C | Disturbance-aware defensive sensing |

C and B differ in multiple control behaviors; their comparison does not isolate every individual contribution.

| Evaluation coverage | Count |
|---|---:|
| Robustness scenario classes | 20 |
| Scenario-seed trials | 26 |
| Multi-scenario strategy-frame records | 7,950 |
| Integrated system-frame observations | 4,320 |
| Matched frame groups | 1,440 |
| Integrated synthetic scenes | 4 |
| Integrated scenarios | 6 |
| Final CPU profiling observations | 300 |
| Regression tests | 208 passed |

## 7. Key Synthetic Research Findings

### Physical measurement protection

Canonical S4 versus S0:

| Metric | Observed change |
|---|---:|
| Sensor censoring | 95.00% reduction |
| Reference MAE | 35.34% reduction |
| Gradient MAE | 27.06% reduction |
| Valid observation coverage | +3.77 percentage points |
| Quantization step | 78.61% increase |
| Conditional radiance MAE | 46.99% increase |

These results describe a protection-versus-measurement-quality trade-off in a controlled synthetic scenario, not a universal guarantee.

![Canonical physical protection](results/module7/integrated_research_evaluation/final_research_figures/F01.png)

### Multi-scenario robustness

Across 20 disturbance trials, S4 censoring relative to each comparator was:

| Comparator | Lower | Equal | Higher |
|---|---:|---:|---:|
| S0 | 17 | 3 | 0 |
| S1 | 19 | 0 | 1 |
| S2 | 0 | 19 | 1 |
| S3 | 17 | 3 | 0 |

Superior censoring performance relative to S2 was not established.

### Disturbance awareness and recovery

| Metric | Result |
|---|---:|
| Active disturbance recall, including unknown states | 94.15% |
| Uncensored active disturbance detection rate | 93.43% |
| S3 restored episodes | 18/21 |
| S4 restored episodes | 18/21 |
| S3 mean delay among restored episodes | 6.17 frames |
| S4 mean delay among restored episodes | 4.61 frames |
| Relative mean delay reduction | 25.23% |

Recovery delay is conditional on restoration. Benign illumination can produce positive disturbance evidence; detection is not malicious-intent classification.

### Downstream semantic preservation

Event-active mean frame mIoU:

| Scenario | A | B | C | C minus B |
|---|---:|---:|---:|---:|
| P02 | 39.03% | 32.32% | 40.40% | +8.08 pp |
| P03 | 39.03% | 32.14% | 40.44% | +8.30 pp |
| P04 | 97.48% | 73.57% | 92.23% | +18.66 pp |
| P05 | 97.52% | 93.04% | 93.04% | 0.00 pp |
| P06 | 64.72% | 56.38% | 61.81% | +5.43 pp |

C improved over B in four of five event scenarios and tied in one. Universal superiority over A was not established. Metrics are frame-level averages rather than pooled confusion-matrix IoU; temporal observations are dependent.

![Semantic preservation](results/module7/integrated_research_evaluation/final_research_figures/F06.png)

## 8. Computational Evaluation and Sensing Efficiency

P1 separable spatial pooling satisfied the selected behavioral-equivalence checks. Controlled comparisons reported 20.28% lower median controller latency, 29.19% lower p95, 1.25x paired median speedup and approximately 12.20% higher p99.

| System | Mean pipeline latency | Pipeline p95 | Controller p95 | Ideal sample reduction |
|---|---:|---:|---:|---:|
| A | 126.01 ms | 242.61 ms | 13.71 ms | 0.00% |
| B | 134.89 ms | 336.95 ms | 21.90 ms | 59.40% |
| C | 59.68 ms | 72.27 ms | 26.69 ms | 25.20% |

The 5 ms controller target remains unmet. Sampling savings are idealized post-ADC sample counts, not measured bandwidth or energy. CPU timings do not establish embedded real-time feasibility.

![CPU profiling](results/module7/integrated_research_evaluation/final_research_figures/F11.png)

## 9. Repository Structure

```text
src/ahds/
  module1_environment/
  module2_sensor/
  module3_dynamic_sensing/
  module4_anomaly_detection/
  module5_defense/
  module6_perception/
  module7_evaluation/
datasets/ahds_procedural_v1/
docs/
experiments/module5/
results/module6/
results/module7/integrated_research_evaluation/
tests/
README.md
```

## 10. Technology Stack

Python, PyTorch, NumPy, Matplotlib, Pillow, Pytest, Google Colab and Git. The recorded validation environment used Python 3.13.18, PyTorch 2.14.1+cpu, NumPy 2.4.6 and two PyTorch CPU threads.

## 11. Installation and Regression Validation

```bash
git clone https://github.com/GaganaBhaskar/Adversarially-hardened-dynamic-sensing.git
cd Adversarially-hardened-dynamic-sensing
git checkout v1.0.0-synthetic
python -m pip install torch numpy matplotlib pillow pytest
```

Core dependencies are listed above; a pinned lockfile and fresh-environment compatibility validation are not provided. From the repository root on Linux or Colab:

```bash
PYTHONPATH=src OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1 python -c "import torch, pytest; torch.set_num_threads(2); torch.set_num_interop_threads(2); raise SystemExit(pytest.main(['-q', '-p', 'no:cacheprovider', 'tests']))"
```

Recorded result: **208 passed**. Historical scripts may require notebook context or supplementary archived artifacts; single-command reproduction of the complete historical experimental program has not been established.

See [Module 5 experiments](experiments/module5/) and [Module 6 recovery materials](docs/module6/recovery/).

## 12. Frozen Model and Research Release

- Release: `v1.0.0-synthetic`
- Commit: `6c2afbc810cedfa4a0c95059fea34e4655a8b0a5`
- Perception checkpoint: Epoch 38, checkpoint retained in the frozen historical archive (not included in this publication delta)
- Model SHA256: `5a4d3736aef265bce70dc540cad07a83e4c4555244c2185806478507cdce257f`
- Selected detector: [P1 separable pooling](src/ahds/module4_anomaly_detection/saturation_detector.py)
- Detector SHA256: `b7afdb006f3dda66f39cbef7142aec92ca141015d6e465279595e564c9525b80`
- Frozen protected benchmark: 830 files; post-freeze protected inventory: 838 files.

The complete research archive is preserved separately. GitHub contains selected publication and reproducibility artifacts.

## 13. Research Documentation

| Document | Description |
|---|---|
| [Research overview](results/module7/integrated_research_evaluation/research_documentation/RESEARCH_OVERVIEW.md) | Motivation and objectives |
| [System architecture](results/module7/integrated_research_evaluation/research_documentation/SYSTEM_ARCHITECTURE.md) | Seven-module architecture |
| [Experimental protocol](results/module7/integrated_research_evaluation/research_documentation/EXPERIMENTAL_PROTOCOL.md) | Evaluation methodology |
| [Research results](results/module7/integrated_research_evaluation/research_documentation/RESEARCH_RESULTS.md) | Quantitative findings |
| [Reproducibility](results/module7/integrated_research_evaluation/research_documentation/REPRODUCIBILITY.md) | Experimental identities and environment |
| [Research limitations](results/module7/integrated_research_evaluation/research_documentation/RESEARCH_LIMITATIONS.md) | Scientific boundaries |
| [Quantitative interpretation](results/module7/integrated_research_evaluation/quantitative_interpretation/) | Comparative tables and claims |
| [Publication figures](results/module7/integrated_research_evaluation/final_research_figures/) | Figures and captions |
| [Dataset card](datasets/ahds_procedural_v1/dataset_card.md) | Procedural dataset |
| [Research log](docs/research_log.md) | Development record |

## 14. Scientific Limitations

- Synthetic scenes and simulated optical disturbances; no calibrated physical camera model.
- Some experiments use fixed gain or disabled nominal adaptation; primary integrated evaluation is noise-disabled.
- Limited synthetic scenes and temporally dependent observations.
- Reduced censoring does not guarantee improved radiometric or semantic quality.
- Disturbance evidence does not establish malicious intent.
- Ideal sampling estimates and CPU timings do not establish hardware bandwidth, energy or real-time feasibility.
- The 5 ms controller target remains unmet; universal superiority has not been established.
- Independent full historical experiment reproduction, real-world image generalization and physical hardware effectiveness remain unestablished.

## 15. Project Status

**Seven-module synthetic research prototype: Completed.** The frozen synthetic benchmark is preserved independently of subsequent research development.


## Current research evidence and expanded roadmap (PUB-01A)

The seven-module architecture and `v1.0.0-synthetic` remain unchanged. Subsequent real-image work uses simulated sensor observations; physical camera calibration is incomplete and embedded hardware deployment is pending. Comprehensive originality relative to literature has not been established. The 5 ms CPU control-loop target remains unmet.

| Historical development stage | Foreground mIoU |
|---|---:|
| Frozen synthetic model on real-image development data | 4.0521% |
| Initial real-image fine-tuning | 15.7298% |
| Optimized lightweight model | 18.5283% |
| Sensor-aware transfer learning | 32.446634% |
| Expanded training | 35.937824% |

The expanded result remains below the 60% objective. Pedestrian recall fell from 37.768633% to 26.748971%, despite pedestrian IoU improving from 16.364537% to 20.141160%. Accepted redesign implementation/numerical checks do not establish final candidate acceptance. These are historical development records, not independent evaluation or experiments rerun for publication. Sources: [development progress](experiments/real_world/reports/development_progress.csv) and [reviewed aggregate evidence](results/publication/pub_01a_v1/).

PHY-VAL-01A provides a scene-separated SIDD training-instance protocol and NumPy pilot. Real RAW acquisition and validation have not run; no calibrated simulator is substituted. Module 2 has no implemented dark-current term or Bayer model. The pilot compares normalized noise statistics and cannot identify full-well capacity, conversion gain or ADC resolution from normalized data alone.

- [Approved research roadmap](docs/RESEARCH_ROADMAP.md)
- [Scientific limitations](docs/SCIENTIFIC_LIMITATIONS.md)
- [Research questions](docs/RESEARCH_QUESTIONS.md)
- [RAW validation protocol](research/raw_sensor/VALIDATION_PROTOCOL.md) and [pilot instructions](research/raw_sensor/PILOT_INSTRUCTIONS.md)
- [Embedded feasibility and deployment plan](research/embedded/RESEARCH_PLAN.md)

Current R0–R3 scientific controls remain unchanged. Independent evaluation remains reserved. Publication includes reviewed source, documentation and aggregate results; private datasets, weights, credentials, reserved-test information and unpublished redesign details are excluded from this change set.

## 16. Author

**Gagana Bhaskar** â€” Electronics and Communication Engineering.

[GitHub profile](https://github.com/GaganaBhaskar)

## 17. Citation and Licensing

When referencing AHDS, identify the repository, release tag and corresponding experimental documentation. No software license file is currently provided; contact the repository owner regarding reuse permissions.
