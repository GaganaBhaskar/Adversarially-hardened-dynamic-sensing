# APSV-01A — Active physical self-verification

This branch carries the first additive APSV research artifact bundle.

- Baseline: `main` at `f4cb7d470e07cdb199f66bde175b78b06bcfd398`
- Scope: M3 bounded exposure probe; M4 physics-normalized consistency residual; targeted tests; 100-seed synthetic sweep; raw and summary outputs; research specification, register, decisions and SHA-256 manifest.
- Validation: 12 targeted tests passed; 400 seeded records generated.
- Interpretation boundary: inconsistent response is model mismatch, not attack attribution. Static bright sources remain indistinguishable under the current exposure-scaling test; natural flicker is a known confounder.
- M2 was reused unchanged. No existing source, result, tag or main-branch file was modified.

Extract `APSV-01A_ARTIFACT_BUNDLE.tar.xz` at the repository root to restore the included paths. The bundle contains an exact copy of the existing M2 simulator as a baseline reference; it is not a replacement for that file.
