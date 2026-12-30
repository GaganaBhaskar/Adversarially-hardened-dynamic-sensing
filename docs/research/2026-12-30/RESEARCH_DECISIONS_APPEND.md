# AHDS research decisions — append-only update

**Date:** 30 December 2026  
**Policy:** These are additive decisions. No historical decision, frozen benchmark, release tag, or prior result is overwritten.

## D-20261230-01 — Development candidate selection

**Decision:** Retain R1 as the development-preferred M6 candidate at the completed matched pilot budget.  
**Basis:** R1 E03 foreground mIoU 37.70% versus R0 32.78%; paired development-image bootstrap difference +4.92 pp, 95% interval [+1.10, +7.43] pp.  
**Boundary:** One seed, three Stage A epochs per arm, 32 development images. Do not describe R1 as independently validated or promoted on test data.

## D-20261230-02 — Freeze the model for closed-loop evaluation

**Decision:** Use the selected R1 checkpoint unchanged for M6-DEV-CLOSED-LOOP-01.  
**Basis:** Exact checkpoint state hash retained; report records model unchanged and zero optimizer updates.  
**Boundary:** The evaluation is development-only and exploratory.

## D-20261230-03 — Interpret defensive sensing as a trade-off

**Decision:** Report clipping reduction and clean-reference fidelity cost together; do not claim that the current closed-loop experiment establishes improved perception.  
**Basis:** Clipping reduced 87.54%, while whole-sequence reference MAE increased about 57.7%. The whole-sequence mIoU difference was +1.17 pp with a 95% image-cluster interval [−0.89, +2.57] pp, including zero. Event-phase mIoU difference was −0.58 pp, also with an interval including zero.

## D-20261230-04 — Exclude unaccepted PROFILE-03 performance claim

**Decision:** Keep M7-RW-PROFILE-03 as partial/unaccepted evidence and exclude its 13.83 ms p95 candidate from accepted performance claims.  
**Basis:** No independent archive readback, saved notebook had no output files, and raw timing records were unavailable. Use accepted PROFILE-02 p95 22.74 ms instead.

## D-20261230-05 — Preserve independent-test boundary

**Decision:** Continue to keep the reserved independent-test partition inaccessible.  
**Basis:** Current work is explicitly development-only; no formal independent-test protocol was authorized in this update.

## D-20261230-06 — Preserve physical and embedded validation boundaries

**Decision:** Do not claim physical optical attack validation, calibrated radiance/noise characterization, embedded latency/energy, or 5 ms real-time compliance.  
**Basis:** RAW calibration remained inconclusive; optical disturbances were modeled; CPU/T4 timings are not edge-board measurements; accepted CPU p95 remains 22.74 ms.

## D-20261230-07 — Versioned private archival

**Decision:** Preserve the final synthesis as a new versioned Library bundle and verify readback; do not overwrite historical evidence.  
**Basis:** Bundle SHA-256 `437ee3732f66ba02a3c6b2ab07f279e01e09a5f54ffc051eb84552055e39385f` matched the materialized Library copy exactly. Kaggle-side readback remains pending.
