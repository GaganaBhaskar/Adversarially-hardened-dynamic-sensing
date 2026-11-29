# AHDS System Architecture

## Fixed seven-module structure

| module | directory | python_files |
| --- | --- | --- |
| 1 | src/ahds/module1_environment | 3 |
| 2 | src/ahds/module2_sensor | 2 |
| 3 | src/ahds/module3_dynamic_sensing | 4 |
| 4 | src/ahds/module4_anomaly_detection | 9 |
| 5 | src/ahds/module5_defense | 7 |
| 6 | src/ahds/module6_perception | 5 |
| 7 | src/ahds/module7_evaluation | 2 |

## Functional responsibilities

### Module 1 — Scene and Optical Environment

Constructs optical scenes, illumination conditions and controlled
disturbance scenarios.

### Module 2 — Physics-Informed Sensor Simulator

Models exposure, gain, electron accumulation, sensor noise,
full-well saturation, ADC conversion and physical censoring.

### Module 3 — Dynamic Sensing Controller

Implements adaptive sensing and observation allocation.

### Module 4 — Physical-Layer Anomaly Detection

Assesses saturation, temporal changes and disturbance evidence.
The selected P1 spatial pooling implementation is retained.

### Module 5 — Defensive Reconfiguration Controller

Implements protective exposure and state-aware defensive adaptation.

### Module 6 — Downstream Perception

Evaluates semantic information preservation using the frozen
epoch-38 perception model.

### Module 7 — Evaluation and Edge Profiling

Evaluates comparative physical, semantic, efficiency and
computational performance.

## Conceptual closed-loop data flow

```mermaid
flowchart TD
    M1["M1: Optical environment"] --> M2["M2: Sensor"]
    M2 --> M3["M3: Dynamic sensing"]
    M2 --> M4["M4: Disturbance detection"]
    M4 --> M5["M5: Defensive reconfiguration"]
    M3 --> M5
    M5 -->|"Subsequent sensor commands"| M2
    M3 --> M6["M6: Perception"]
    M5 -->|"Defensive observation coverage"| M6
    M6 --> M7["M7: Evaluation"]
    M2 --> M7
    M5 --> M7
```

This diagram describes conceptual information and control flow.
Exact execution ordering and interfaces are defined by the source
implementation and archived experimental protocols.

Module 3 adaptation is disabled in specific isolation experiments.
This does not imply that the module is absent from the architecture.
