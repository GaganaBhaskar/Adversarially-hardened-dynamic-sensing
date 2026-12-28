# M7-RW-PROFILE-02 — CPU-specialized mask operations

**Status: candidate accepted on the tested replay; 5 ms target not met.**

This engineering experiment continues M7-RW-PROFILE-01 using the two admitted RAW-derived captures 21 and 40 of the same calibration scene, and the same frozen simulated-disturbance replay. The original source and benchmark are unchanged. The timed baseline is the accepted masked-select candidate from PROFILE-01, not the original baseline; the earlier original result is retained separately. No training, new samples, held-out physical scenes, or independent perception test samples were accessed.

## Candidate design

A CPU-specific implementation was evaluated in a fresh process, on isolated copies of the M4 robust temporal detector, saturation detector and disturbance assessor, and M5 exposure-aware observation estimator and disturbance memory. Unsupported inputs fall back to the previous tensor operations. Thresholds, physical response, control rules, and full-resolution observations are unchanged.

- For contiguous CPU boolean masks of 65,536 or 196,608 elements, count true elements using NumPy and divide the float32 count using the original PyTorch scalar division. Other sizes/devices/layouts retain the tensor mean.
- For matching contiguous CPU float32 input and boolean mask without gradients, use NumPy boolean selection in C order and convert the selected array back to a tensor; otherwise retain torch.masked_select.
- For nonempty contiguous CPU float32 positive finite ratios without gradients, use numpy.partition at index (n-1)//2, preserving the lower median for even sizes. Other inputs retain torch.median.
- When a valid CPU 2-D boolean saturation mask is entirely false and the window is positive and odd, return a zero float32 density map; otherwise run the original separable pooling.

42 synthetic checks covered mask count boundaries, empty/full/sparse selection and non-contiguous inputs, odd/even median sizes, ties and fallback values, and zero/nonzero saturation masks and pooling windows. All passed. The complete detector, tracker, memory and command digests matched the previous accepted archive on all 120 paired frames. The full physical observation estimator output also matched byte-for-byte between arms, including masks and scalar metadata. The historical command traces matched. Each of 1,200 timed frames matched the baseline trace.

## Timing protocol and results

Single-thread Kaggle CPU Intel Xeon @ 2.20 GHz, Python 3.13.18, PyTorch 2.11.0+cpu, NumPy 2.1.3. One full equivalence replay per arm/capture before timing, five alternating timing repeats per arm/capture, fresh state per replay, no outlier removal. Timing excludes sensor generation, digest comparison and serialization; includes assessor, tracker and defense.

| Scope | Previous candidate p50 (ms) | New p50 (ms) | Previous candidate p95 (ms) | New p95 (ms) |
|---|---:|---:|---:|---:|
| Capture 21 (300 per arm) | 28.513 | 18.229 | 31.517 | 22.858 |
| Capture 40 (300 per arm) | 28.342 | 18.340 | 31.049 | 22.159 |
| Pooled (600 per arm) | 28.403 | 18.272 | 31.294 | 22.738 |

**Paired p95 reduction: 27.341% (1.376× speedup).** Both captures improved independently under the predeclared criterion; they are repeated captures from one scene, not independent scene replicates. Pooled stage p95 (ms): assessor 11.196 → 9.625; tracker 0.00745 → 0.00691; defense 20.451 → 14.337. Percentiles of individual stages do not add to the total percentile. Maximum total times were 40.129 and 32.955 ms. The original PROFILE-01 baseline measured 44.580 ms; 22.738 ms is approximately 49.0% lower in a cross-run comparison, not a new paired original-baseline measurement.

The candidate p95 remains 4.55× the 5 ms requirement. This is a software timing result for a single replay workload, not a hardware deployment, energy measurement, calibrated physical validation, independent scene generalization, perception performance, or proof of universal equivalence. The candidate is isolated rather than promoted to production.

## Provenance

- Previous publication commit: e68592b58f9f32777cca44241d9f21be0bf5f34b
- Original source commit: 496bedb7cd199b6cb7fb5a5959608316253d8179
- Accepted previous evidence SHA-256: 60e5bfa7940421ce2d4c2948046688c05ef345ebb4cde7b8f6d5633750d8b77d
- Profile protocol SHA-256: 7ecedb67417fdae055dc76beb54c7a82a62ef25373ebbf475eae4be422c604ea
- Executed worker SHA-256: 861d1594e177c491ce21d99dbae3d10be9e79c9ac3ea6dc2a338737278a2946c
- Evidence manifest SHA-256: b6a8484d2579b8dc914218e14e83e465a591548956e42e5996620cee04b60369
- Private incremental archive SHA-256: c17707a756c820eaba6a37bba912dd0a0890fadd795e69bc7be81f6b07639506
- 58/58 payloads verified locally, including candidate source, previous source, diff, primitive checks, exact digests and timing samples; independent Library readback matched exact bytes. Percentiles recalculated from all timing samples. Worker exit code 0.

Private imagery and per-frame traces are not published.
