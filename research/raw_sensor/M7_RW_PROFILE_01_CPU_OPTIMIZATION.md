# M7-RW-PROFILE-01 — Exact-equivalence CPU optimization

**Status: experimental candidate accepted on the tested replay; 5 ms target not met.**

The baseline is the unchanged source from commit 496bedb7cd199b6cb7fb5a5959608316253d8179, used in RW-DEMO-01C. This is a separate engineering profile on the two previously admitted same-scene RAW-derived captures (21 and 40), not the historical frozen latency benchmark or hardware deployment. No new data, reserved test samples, physical validation scenes, or training were used.

## Candidate

Five boolean-index selection expressions were replaced with torch.masked_select, preserving selected-element order, arithmetic, lower-median selection, all thresholds, and the control logic. The candidate was constructed in an isolated copy; the production implementation and frozen benchmark were not modified.

| Module | Baseline expression | Candidate expression |
|---|---|---|
| M4 robust temporal detector | `current_gray[valid]` | `torch.masked_select(current_gray, valid)` |
| M4 robust temporal detector | `previous_gray[valid]` | `torch.masked_select(previous_gray, valid)` |
| M5 disturbance memory | `image[scale_support]` | `torch.masked_select(image, scale_support)` |
| M5 disturbance memory | `self.reference[scale_support]` | `torch.masked_select(self.reference, scale_support)` |
| M5 disturbance memory | `residual[common]` | `torch.masked_select(residual, common)` |

## Protocol and results

Single-thread Kaggle CPU Intel Xeon @ 2.20 GHz, Python 3.13.18, PyTorch 2.11.0+cpu, NumPy 2.1.3. A separate 60-frame equivalence replay per arm per capture served as warm-up. Five timing repeats per arm and capture, alternating order by repeat and capture; fresh controller state each run. Measured assessor, tracker, and defense together, excluding sensor simulation and comparison/serialization. No timing outliers removed. Nested output SHA-256 digests include tensor shape, dtype and bytes plus detector, tracker, controller and memory outputs, and all historical command traces matched exactly. All 120 paired frames passed; all 1,200 timed frames matched their baseline traces.

| Scope | Baseline p50 (ms) | Candidate p50 (ms) | Baseline p95 (ms) | Candidate p95 (ms) |
|---|---:|---:|---:|---:|
| Capture 21 (300 per arm) | 41.008 | 28.599 | 44.641 | 30.835 |
| Capture 40 (300 per arm) | 40.710 | 28.342 | 44.421 | 31.184 |
| Pooled (600 per arm) | 40.878 | 28.474 | 44.580 | 30.984 |

Pooled p95 reduction: **30.499% (1.439× speedup)**. Both captures independently meet the predeclared lower-p95 acceptance criterion; they are repeated captures of one scene, not independent scene replicates. Pooled stage p95: assessor 12.752 → 11.210 ms; tracker 0.00771 → 0.00727 ms; defense 32.472 → 20.265 ms. Stage percentiles do not add to total percentile. The remaining cost is concentrated in M5 defense and M4 assessment. Baseline and candidate maximum total times were 60.646 ms and 38.871 ms.

The candidate is faster on this workload but p95 remains about 6.20× the 5 ms target. The result does not prove timing on embedded hardware, energy or bandwidth savings, independent-scene generalization, perception accuracy, or general equivalence outside the tested inputs. The original frozen benchmark and implementation remain intact. The optimization is a research candidate, not a deployed production change.

## Provenance

- Previous evidence publication: 53cd67829751197fd935cab4a0dd066b51224f44
- Baseline source manifest SHA-256: 311627b1f86802f9b0fdfd3f6b5370cc1b530104090fd6a52670a8ae7d42efd6
- New protocol SHA-256: e5f2891475c1e5ec42075b35864675376431c4ff123a6e807a70693b67230c8d
- Evidence manifest SHA-256: abb9a07f60995095453399270d60ab0fbe0579f5d6118e2afb86f14b8c6fa0bd
- Private incremental archive SHA-256: 60e5bfa7940421ce2d4c2948046688c05ef345ebb4cde7b8f6d5633750d8b77d
- 48/48 payloads verified locally, including baseline source, candidate source/diff, executed cell, paired digests and timing samples; independent Library archive readback matched exact bytes. Percentiles recalculated from all samples.

No private source imagery or per-frame traces published.
