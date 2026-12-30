# APSV-01D-PREFLIGHT-01 — evidence readback audit

**Status:** Preservation and integrity verification passed.  
**Scope:** Private evidence-bundle readback plus the separately published frame-alignment table. This audit does not rerun the experiment or validate its scientific calculations.

## Private evidence bundle

- Bundle: APSV-01D_EVIDENCE_v1.zip
- SHA-256: 86a53ffb99c61c8a70ae5b339b5825efee3af961aa0f4bbd18bca60cb86ece63
- Original bundle and materialized Library readback had identical SHA-256 values and passed an exact byte comparison.
- ZIP integrity test: PASS.
- The bundle's SHA-256 manifest lists 17 payloads. Sixteen payloads are physically included in the bundle; all 16 passed SHA-256 verification.

## Separately retained GitHub frame table

The 2,700-row frame-alignment CSV is intentionally not duplicated in the private ZIP; the bundle contains a reference note and the manifest entry, while the full table is retained on the APSV research branch.

- Path: results/apsv_01d/APSV-01D_M5_frame_alignment.csv
- Size: 803,298 bytes
- Git blob SHA-1: c18de319e0acb0de108df7117c7b4a2e083400ab
- Independently computed SHA-256 from the full GitHub file readback: 8e48f02e363685cebc07545199baf5c87f6bceac04b19a8c1a21a1bbb04ebed6
- Recorded manifest SHA-256: 8e48f02e363685cebc07545199baf5c87f6bceac04b19a8c1a21a1bbb04ebed6
- Result: PASS.

Therefore, all 17 manifest payloads are verified across the private Library bundle and the public research-branch artifact (16 in the bundle, one separately retained on GitHub).

## Scientific validation boundary

This is an archival-integrity result only. The full Python reproduction over all nine source trials and 2,700 rows remains unexecuted in the recorded checkpoint. The existing preflight report records two representative Python parity checks and three new targeted tests; the checkpoint records 43 targeted tests passed. Those checks do not replace the full reproduction. The preflight remains diagnostic and does not authorize M5/M6 integration.

No M5 controller was rerun or modified. No M6 training, reserved independent-test access, or physical camera validation occurred.

## Next gate

Proceed to APSV-01D-01 only as a separately preregistered, frozen-baseline controlled M5 ablation. Keep clipping, dark/midtone SNR, clean-information MAE and temporal recovery smoothness as separate outcomes; do not use the APSV-01C oracle map as a live controller input.
