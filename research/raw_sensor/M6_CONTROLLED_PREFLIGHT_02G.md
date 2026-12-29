# M6-CONTROLLED-PREFLIGHT-02G — First-epoch data admission and class-support audit

**Bounded data-path PASS; scientific training is not yet authorized.** The candidate epoch-1 adapter admitted previously archived, real-image-derived observations without regenerating samples, running inference or changing weights. It reconstructs every 12-bit ADC observation and target byte-exactly before emitting batches, verifies the pinned archive identities, and enforces the shared deterministic order. Independent test data were not accessed.

| Fixed data scope | Training, epoch 1 (augmented) | Development (unaugmented) |
|---|---:|---:|
| Observation/target pairs | 512 | 32 |
| Four-sample batches | 128 | 8 |
| Valid pixels | 30,573,016 | 1,990,068 |
| Background, % valid pixels | 94.130 | 94.517 |
| Lane, % valid pixels | 1.545 | 1.427 |
| Vehicle, % valid pixels | 3.968 | 3.837 |
| Pedestrian, % valid pixels | 0.356 | 0.220 |
| Images containing pedestrian labels | 239 | 17 |
| Batches without a pedestrian target | 10 | 1 |

The four model configuration schedules have the same epoch-1 ordering and use the same sealed observation sequence. All 13 new data-admission guard tests passed. The audit confirms pronounced pixel-level class imbalance; pedestrian recall, precision, false-positive rate and component misses must be interpreted together rather than relying on aggregate pixel accuracy or component misses alone. These are descriptive counts on two fixed partitions; they do not establish representativeness, scene-level independence or downstream accuracy. No class weights, sampling choices or architecture were changed.

The verified adapter is NumPy CPU-side; its Torch device transfer and full 128-step scientific execution have not been run. The development arrays originate from the previously verified CPU baseline. Full production archival/resume preflight, verified durable capacity and explicit reconstructed protocol/runtime approval remain mandatory. No new scientific optimizer steps or accepted scientific training epochs were produced.
