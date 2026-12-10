# ARTEFACT Computer Vision

Offline camera calibration, ArUco marker detection, and 3D pose estimation toolkit developed for a robotics localization project, featuring a headless CLI/API (`vision.py`), unit test suite, and preserved legacy webcam prototypes.

## Key Capabilities

- **Camera Calibration (`calibrate`)**: Multi-view chessboard corner detection with sub-pixel refinement (`cornerSubPix`) and calibration parameter validation (`3x3` intrinsics + distortion coefficients).
- **ArUco Detection & 3D Pose Estimation (`detect`)**: OpenCV `DICT_6X6_1000` marker detection and `SOLVEPNP_IPPE_SQUARE` pose recovery returning translation vectors (meters), rotation vectors, and per-marker reprojection RMSE (pixels).
- **Deterministic Offline Demo (`demo`)**: Generates a synthetic ArUco marker image and known pinhole camera matrix to verify end-to-end detection and depth estimation without hardware.
- **Safe Output Handling**: Writes `result.json` and `annotated.png` (or `camera_calib_data.npz`) into fresh `--output` directories to prevent accidental overwrites.

## Repository Structure

- `vision.py` — Offline CLI and Python module (`demo`, `detect`, `calibrate`) with zero side effects on import.
- `tests/test_vision.py` — Unit tests covering pinhole geometry, `solvePnP` pose recovery, synthetic 6-view calibration, archive round-trip, and input validation.
- `requirements.txt` — Pinned Python dependencies (`numpy`, `opencv-contrib-python-headless`).
- `legacy/` — Original robotics vision prototypes (`Test_camera.py`, webcam scripts, calibration archive `camera_calib_data.npz`, and test images).

## Quickstart

```bash
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\python.exe -m pip install -r requirements.txt
# macOS/Linux: .venv/bin/python -m pip install -r requirements.txt
```

Run the deterministic camera-free demo:

```bash
python vision.py demo --output outputs/demo
```

Detect ArUco markers on the included test image:

```bash
python vision.py detect legacy/test.png --output outputs/detect-test
```

## Verification

```bash
python -m unittest tests/test_vision.py -v
```

- **Unit tests:** `6/6` tests pass (`test_vision.py`).
- **Demo check:** Detects synthetic marker ID `4` with `z ≈ 0.2013 m` and `reprojection_rmse_px ≈ 0.014 px`.
- **Image check (`legacy/test.png`):** Detects `DICT_6X6_1000` marker IDs `13`, `29`, and `26`.

## Notes

- Scripts in `legacy/` are preserved for archival reference and assume physical webcam (`src=0`) or OpenCV GUI windows; use `vision.py` for reproducible headless runs.
