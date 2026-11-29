# AHDS Reproducibility Guide

## Repository

https://github.com/GaganaBhaskar/Adversarially-hardened-dynamic-sensing.git

Repository checkpoint at documentation generation:

`a9258ba4a307d6a6ad4ff23788a392c16260ed48`

The working tree includes research changes not yet committed.
Cloning this checkpoint alone is not sufficient to reconstruct
the final validated prototype.

Use the forthcoming complete synthetic freeze archive together
with its integrity manifest.

## Runtime

- Python: 3.13.18
- PyTorch: 2.14.1+cpu
- NumPy: 2.4.6
- Validated execution device: CPU.
- Validated thread configuration: 2.

See environment_snapshot.json for the current dependency snapshot.

Historical benchmark environments are preserved separately.

## Frozen model identity

Epoch: 38

Checkpoint SHA256:

`5a4d3736aef265bce70dc540cad07a83e4c4555244c2185806478507cdce257f`

## Selected implementation identity

Spatial pooling implementation: P1

Detector SHA256:

`b7afdb006f3dda66f39cbef7142aec92ca141015d6e465279595e564c9525b80`

## Regression validation

From the restored repository root, run:

```bash
export PYTHONPATH="$PWD/src"
export OMP_NUM_THREADS=2
export MKL_NUM_THREADS=2
export OPENBLAS_NUM_THREADS=2
export PYTHONDONTWRITEBYTECODE=1

python -c "import torch, pytest; torch.set_num_threads(2); torch.set_num_interop_threads(2); raise SystemExit(pytest.main(['-q', '-p', 'no:cacheprovider', 'tests']))"
```

Expected result: 208 passing tests.

## Research artifact verification

Use ARTIFACT_INDEX.csv to locate protected research files and
verify their SHA256 identities.

Use the individual stage manifests to verify archived outputs.

## Experimental reproduction

Restore the exact archived experiment drivers, model checkpoint,
protocol configurations and source identities before replay.

The research repository includes notebook-driven experimental
workflows. A complete clean-environment replay of every historical
experiment has not been established by this documentation task.

Regression reproducibility and experimental reproducibility
must therefore be distinguished.

## Timing reproducibility

CPU timing depends on host scheduling, runtime conditions,
thread configuration and software versions.

Identical numerical behavior does not guarantee identical
latency measurements.

## Real-world and hardware validation

Neither synthetic regression success nor artifact integrity
establishes real-world generalization or physical embedded
deployment readiness.
