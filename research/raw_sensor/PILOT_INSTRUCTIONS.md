# Running the bounded pilot

No SIDD RAW run has occurred. The executable is a partial statistical pilot; final scientific acceptance additionally requires the diagnostics and uncertainty checks in VALIDATION_PROTOCOL.md. NumPy only is used for statistics; SciPy/h5py support MAT conversion. Tested self-check environment: Python 3.12.10, NumPy 1.26.4. Dependency ranges are requirements, not a reproducible lockfile.

From the repository root, in a fresh versioned result directory:

```sh
python -m pip install -r research/raw_sensor/requirements.txt
python research/raw_sensor/pilot.py self-check --out self_check_v1.json
```

The self-check is synthetic estimator recovery, not physical validation. Outputs use exclusive creation and fail if a file already exists.

1. Preserve hashes of protocol, source and `sidd_training_instances.json` before acquisition. Perform the per-instance capacity and source-access gate in the protocol. Obtain only public training instance RAW/GT/metadata. Current mirror access and download sizes are unverified; stop rather than substituting data or disabling TLS verification. Use free Kaggle CPU only if local archive sizes exceed the bounds. No Kaggle job has been submitted.
2. Inspect actual MAT keys/metadata. The converter does not guess schema, transpose, CFA or normalization. Prepare an explicit private manifest per instance listing exactly captures 1–20, one corresponding supplied GT, and the metadata MAT. `metadata_verified` becomes true only after the fields and source semantics have been checked. `black_level` and `white_level` retain original metadata values even though arrays are already normalized. Missing metadata blocks admission. Review consistency across all 20 capture records.
3. Use this manifest structure, replacing the placeholders with observed values. File paths remain private and are never published:

```json
{
  "role": "calibration",
  "noisy_files": ["capture_01.mat", "...exactly 20 explicit files..."],
  "gt_file": "corresponding_gt.mat",
  "metadata_file": "metadata.mat",
  "noisy_key": "OBSERVED_NOISY_KEY",
  "gt_key": "OBSERVED_GT_KEY",
  "transpose": false,
  "metadata": {
    "instance": "0008_001_S6_00100_00100_5500_N",
    "iso": 100,
    "representation": "SIDD_normalized_mosaic",
    "cfa": "REPLACE_FROM_METADATA",
    "exposure_seconds": null,
    "black_level": null,
    "white_level": null,
    "orientation": "REPLACE_FROM_METADATA",
    "crop_origin": [0, 0],
    "frame_ids": [1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20],
    "nlf_by_plane": null,
    "metadata_verified": false
  }
}
```

4. Prepare/summarize CALIBRATION instances only, each with its own output name:

```sh
python research/raw_sensor/prepare_crop.py --manifest cal_0008_manifest.json --out cal_0008.npz
python research/raw_sensor/pilot.py summarize --role calibration --input cal_0008.npz --out cal_0008.json
```

Repeat for 0014 and 0051. Then fit and archive the calibration summaries/model, recording SHA256 before opening validation arrays:

```sh
python research/raw_sensor/pilot.py fit --summaries cal_0008.json cal_0014.json cal_0051.json --out normalized_affine_v1.json
```

5. Only after model freeze prepare and summarize 0060 and 0062 with `--role validation`, then run:

```sh
python research/raw_sensor/pilot.py validate --summaries val_0060.json val_0062.json --model normalized_affine_v1.json --out validation_v1.json
```

6. Review temporal stability, alignment, clipping, noise correlations and finite-reference effects. Complete paired model-difference and temporal-block uncertainty before adjudication. The executable reports descriptive results only. No automated PASS is a physical validation result.
7. Keep crops and original files private. Publish only approved aggregate summaries after removing paths and capture identities. Preserve source, protocol, split, input identities, results, SHA256 manifests and a readback-verified archive in a new version. Never overwrite frozen Module 2 or reuse this pilot's validation scene to retune v1.

MAT conversion has not been validated on actual SIDD files in this session. HDF5 slicing limits memory; non-HDF5 loading may require a full MAT array and has a 256 MiB source-file cap. Compression can make in-memory size larger; use a free suitable environment if memory is insufficient. No automatic dataset download or arbitrary data-root traversal is included.

Generated-data verification commands (no datasets or PyTorch):

```sh
python research/raw_sensor/test_pilot.py
python research/raw_sensor/test_conversion.py
```

The converter deliberately stores float32 crops. Preserve originals and record this precision reduction; output values are not asserted byte-identical to float64 MAT samples.
