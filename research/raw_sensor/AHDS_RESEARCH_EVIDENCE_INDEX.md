# AHDS — research evidence and open engineering questions

**Status: 28 December 2026.** Research prototype, not a deployed or physically certified sensor. This index consolidates the accepted real-RAW and CPU experiments; it does not alter the frozen synthetic benchmark, scientific protocol, production code or release tags.

## Architecture and objective

AHDS investigates whether an intelligent imaging sensor can detect optical disturbances and adjust its sensing configuration in a feedback loop, rather than relying exclusively on downstream software. The seven-module architecture is: optical environment, physics-informed sensor simulator, dynamic sensing, physical-layer anomaly detection, defensive reconfiguration, downstream perception, and evaluation/edge profiling. Modules 3–5 interact with the simulator. Exposure/gain can change the quality of the next measurement; preserving saturation-free samples is not equivalent to preserving task accuracy.

## Accepted evidence

| Milestone | Result | Interpretation |
|---|---|---|
| [Native RAW acquisition and diagnostics](PHY_VAL_01C_03E_04D_CALIBRATION_DIAGNOSTICS.md) | 80 authenticated ISO-100 Bayer DNG captures from two SIDD-CC calibration instances | Real sensor measurements; noise calibration inconclusive, no fitted coefficients |
| [Real-image closed-loop replay](RW_DEMO_01C_REAL_IMAGE_REPLAY.md) | 240 replay frames; two previously admitted captures of one scene, fixed and defensive strategies | Illustrative simulated optical disturbance on real-image proxies; not a physical attack or independent scientific test |
| [CPU profiling 01](M7_RW_PROFILE_01_CPU_OPTIMIZATION.md) | Paired p95 44.58 to 30.98 ms; 120 exact paired frames | Isolated candidate, not production promotion |
| [CPU profiling 02](M7_RW_PROFILE_02_CPU_MASK_OPTIMIZATION.md) | Paired p95 31.29 to 22.74 ms; 120 exact paired frames, 42 primitive checks | 27.34% paired improvement; 5 ms target NOT MET |

### Real-image trade-off

| Capture | Fixed clipped samples (event mean) | Defensive clipped samples | Fixed valid coverage | Defensive valid coverage |
|---|---:|---:|---:|---:|
| 21 | 29.153% | 3.677% | 70.847% | 96.323% |
| 40 | 29.172% | 3.679% | 70.828% | 96.321% |

Both defensive runs reduced simulated exposure from 30 ms to 0.9375 ms and restored exposure during recovery. Event mean radiance-proxy MAE rose from approximately 0.101 to 1.505 and the mean quantization multiplier rose to approximately 24x. These are important adverse trade-offs, not evidence of unconditional sensing or perception improvement. The runs used a relative linear proxy, idealized sensor simulation and disabled sensor noise. Two captures of one scene cannot establish generalization.

### CPU feasibility

The latest accepted isolated candidate used single-thread Intel Xeon CPU, Python 3.13.18, PyTorch 2.11.0+cpu, NumPy 2.1.3. Profile 02 included five alternating timed repeats per capture/arm, 1,200 timed frames, exact output and historic command-trace checks. Its 22.74 ms p95 is about 49% lower than the original Profile 01 baseline of 44.58 ms (cross-run context, not a newly paired original baseline). The scope is assessor, tracker and defense processing: not camera acquisition, downstream inference, or embedded end-to-end latency. No hardware energy or measured bus-bandwidth claims. A subsequent experimental optimization is not included because its full raw evidence could not be independently read back. The accepted result remains Profile 02.

## Scientific boundaries and thesis directions

- The calibration stationarity and supported-intensity-bin gates were not met; no physical noise coefficients were frozen, and locked physical validation scenes were not opened. Controlled illumination and a separately approved acquisition protocol are necessary.
- Demonstrate hardware-in-the-loop optical disturbance sensing with measured clock-to-actuation latency, energy and actual bandwidth. Explore observability under saturation and exposure/gain trade-offs, and quantify uncertainty under sensor perturbation.
- Establish downstream perception robustness with a frozen controlled-training protocol, common observation order, strict checkpoint/resume, development metrics and separately authorized independent test access. Real-world segmentation performance is not established by this replay.
- The 5 ms CPU target remains unmet. Report the latency measurement rather than constraining the claim to a target. Full published-literature originality and nanosystem deployment are not established.

## Reproducibility and provenance

Accepted Git report commits: RAW acquisition/diagnostic `496bedb7cd199b6cb7fb5a5959608316253d8179`; real-image replay `53cd67829751197fd935cab4a0dd066b51224f44`; Profile 01 `e68592b58f9f32777cca44241d9f21be0bf5f34b`; Profile 02 `7e9f9450fff3e2bc605cac0ec40f5e7d72032b04`. All source reports refer to sealed, private SHA-256 evidence packages with verified readback. Public documentation contains aggregate results only; no private RAW rasters, model weights, credentials, or reserved data are distributed here.

**Research status:** working engineering prototype with real-RAW evidence and explicit negative results. No new optimizer updates or independent-test accesses in these experiments. Relevant to adaptive sensing, sensor physics and embedded intelligence research; not a claim of institutional endorsement or completed hardware integration.
