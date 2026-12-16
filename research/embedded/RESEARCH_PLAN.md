# EDGE-VAL-01/02 research plan

Status: proposed; no embedded deployment executed. Preserve original source and benchmark, and do not modify ongoing R0–R3 training. Use available hardware and free tooling only; no purchases or paid cloud sessions are implied.

## EDGE-VAL-01 — feasibility

Specify board/CPU/accelerator, OS/runtime, camera path, image shape, thread counts, precision and measured thermal state before reporting results. First profile representative synthetic/development inputs without reserved data. Separate sensor acquisition/readout, preprocessing, Modules 3–5 controller, Module 6 perception, memory transfer and complete pipeline.

Record warm-up policy (100 iterations where feasible), at least 1000 timed iterations over repeated runs, monotonic timing, accelerator synchronization, p50/p95/p99, missed deadlines, peak resident/device memory and sustained thermal behavior. Report uncertainty across runs; do not treat correlated frames as independent trials. Compare batch=1 end-to-end paths, not only isolated kernels. Existing CPU timings are historical and not board measurements.

The controller goal is p95 ≤5 ms. This does not imply a 5 ms capture-to-decision pipeline. Define an application-specific complete-pipeline budget separately before evaluation. Log accuracy/behavior differences for precision/export/optimization changes using versioned variants and matched inputs. Reject optimizations that violate existing behavior/accuracy acceptance; do not relax that acceptance post hoc. Export and quantization experiments must never overwrite historical models.

Measure bytes actually transferred and sensor modes used. Post-ADC masks alone cannot support claims of reduced physical readout, energy or sensor bandwidth. Estimate energy only as explicitly modeled; claim measured power/energy only with an instrumented method and baseline subtraction. If hardware is unavailable, close only a feasibility analysis, not EDGE-VAL-02.

## EDGE-VAL-02 — physical deployment

After feasibility and RAW/noise evidence, integrate a controlled physical sensor interface with verified exposure/gain units and limits. Characterize command-to-effect delay, dropped/queued frames, rolling shutter and device timestamp synchronization. Use benign controlled illumination and repeatable disturbances with documented physical conditions. Compare fixed, adaptive and defensive policies on matched acquisition tasks; log exposure, clipping, false alarms, recovery, perception, deadline misses, power and temperature.

Use a safe bounded command envelope and rollback/fallback acquisition mode on stale telemetry or missed deadlines. Report all failed trials and parameter ranges. Demonstrate repeated sustained operation and measured camera actuation before claiming deployment. Physical results and an unchanged frozen synthetic reference remain separately versioned. Release only reviewed source and aggregate metrics, never raw private captures or credentials.
