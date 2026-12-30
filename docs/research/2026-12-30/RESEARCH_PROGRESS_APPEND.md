# AHDS research progress — append-only update

**Update date:** 30 December 2026  
**Scope:** New real-image-derived M6 work, M7 evidence synthesis, and archival verification only. This addendum does not replace or rewrite the historical research journal.

## M7-RW-PROFILE-02 — accepted historical CPU profiling result

The latest accepted real-image CPU profiling result recorded in the 28 December master handoff remains M7-RW-PROFILE-02. The exact-equivalence CPU mask-specialization candidate reduced paired pooled p95 from 31.2935 ms to 22.7376 ms (27.34%). The reported 120 paired frame outputs and 1,200 timed frame traces matched the baseline; the archive recorded 58/58 payload checks. It was accepted as an experimental profiling result but not promoted to frozen production source. The 5 ms target remained unmet. A later PROFILE-03 candidate is not accepted because its output archive was not independently read back; its 13.8285 ms figure is excluded from accepted claims.

## M6-MATCHED-PILOT — accepted development-only perception pilot

Four model arms (R0–R3) were evaluated using 512 training pairs and 32 development pairs. Each arm completed three Stage A epochs; total accepted work was 12 epochs and 1,536 optimizer updates. R1 achieved 37.70% E03 foreground mIoU versus 32.78% for R0. The paired development-image bootstrap difference was +4.92 percentage points with a 95% percentile interval of [+1.10, +7.43] pp. R1 is a development-preferred candidate only; no independent-test promotion is made. The original 40-epoch proposal, Stage B and multi-seed study were not completed.

## M6-DEV-CLOSED-LOOP-01 — exploratory development comparison

The frozen R1 model was compared under fixed sensing and defensive reconfiguration on 32 development images, 60 frames per image per arm (3,840 frame records). Inputs were ADC-derived quantized radiance proxies, not RAW or calibrated radiance. The optical event was modeled, noise was disabled, ROI was unused, and a one-frame command delay was applied. No optimizer updates occurred and the reserved independent test was not accessed.

Defensive reconfiguration reduced whole-sequence ADC clipping from 9.7486% to 1.2146% (87.54% relative reduction). Foreground mIoU changed from 28.1931% to 29.3668% (+1.17 pp), but the paired 32-image bootstrap 95% interval was [−0.89, +2.57] pp and includes zero. Clean-reference MAE increased from 0.09194 to 0.14501 (+57.7%). Event-phase mIoU was slightly lower under defense (−0.58 pp); event clipping and event clean-reference MAE improved. The finding is a clipping/fidelity trade-off, not an established net perception improvement.

## M6-DEV-CLOSED-LOOP-AUDIT-01 — independent archive and metric audit

The Library-held archive passed ZIP CRC validation, outer SHA-256 verification, and all five internal manifest payload hashes. All 3,840 frame records were checked; each arm/image contained 60 sequential frames; one-frame command linkage errors were zero. Confusion matrices and derived summaries were recomputed and matched the report for all eight arm/phase combinations. A paired image-cluster bootstrap with 10,000 replicates and seed 42 was run and retained with its source script and JSON output.

Outer archive SHA-256: `b63421922025e9b23ae442c70b57b062c8f92f24e23e4b3b15ebb280ad6cd923`.

This verifies the Library-held archive. A fresh Kaggle-side download/readback is still pending and must not be inferred from the Library check.

## DOC-FINAL-01 — integrated research synthesis and private archive

An integrated research synthesis, application-facing summary, current checkpoint, reproducibility script, audit output and source evidence were assembled in a versioned private bundle. The bundle was uploaded to `/AHDS_Final_2026-12-30/` and materialized back from Library. Its SHA-256 matched exactly: `437ee3732f66ba02a3c6b2ab07f279e01e09a5f54ffc051eb84552055e39385f`. The standalone synthesis report and checkpoint v1 also matched byte-for-byte on Library readback. Checkpoint v2 records the completed Library readback and outstanding Kaggle/GitHub tasks.

## Current status

AHDS is ready to be presented as an application-ready independent software research prototype with controlled development evidence and explicit limitations. It is not physically validated, independently generalized, or embedded-real-time validated. The 5 ms CPU target remains unmet. GitHub publication of the consolidated synthesis is pending because the GitHub connector is not connected in this session. The Windows E: secondary backup is not accessible here.
