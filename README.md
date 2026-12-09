# ARTEFACT Computer Vision

Offline camera calibration, ArUco marker detection, and 3D pose estimation tools curated from the `ARTEFACT` robotics vision project, with original scripts and test media preserved under `legacy/`.

## Status and provenance

- **Status:** Curated and CPU-verified for offline calibration, marker detection, and pose estimation (`vision.py`). Physical webcam capture scripts in `legacy/` are preserved untouched for provenance and have not been run against physical hardware.
- **Provenance:** Authored in Nov–Dec 2024 in `C:\Users\ntang\Desktop\ARTEFACT`, preserved byte-for-byte in `STAGING/intake/a05e61544b24` and under `legacy/`.

## Repository layout

- `vision.py` — Supported offline CLI and Python module (`demo`, `detect`, `calibrate`) with no camera, GUI, or side effects on import.
- `tests/test_vision.py` — Independent unit tests covering pinhole depth geometry, `solvePnP` pose recovery, blank-image handling, multi-view synthetic chessboard calibration, archive round-trip, and input validation.
- `requirements.txt` — Pinned Python dependencies (`numpy`, `opencv-contrib-python-headless`).
- `legacy/` — Byte-for-byte preserved original scripts, calibration archive (`camera_calib_data.npz`), chessboard/marker images (`Damier.jpg`, `test.png`, `6x6_1000-4.svg`), and notes (`TODO 8-11-2024.txt`).

## Supported runtime and hardware

- **Runtime:** Python 3.12+ (tested on Windows in an isolated `.venv` with pinned `requirements.txt`).
- **Hardware:** CPU only for `vision.py` and unit tests. A physical camera is required only if manually testing live capture outside this offline workflow.

## Installation (Windows PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Usage

Each subcommand writes `result.json` (and `annotated.png` or `camera_calib_data.npz`) into a **new** `--output` directory so existing outputs are never overwritten.

1. **Deterministic camera-free demo** (generates a synthetic `DICT_6X6_1000` marker ID `4` and estimates pose):

```powershell
.\.venv\Scripts\python.exe vision.py demo --output ..\..\..\VALIDATION\artefact-demo-check
```

Expected output: JSON with 1 marker (`id: 4`), `translation_m[2] ≈ 0.2013` m, and `reprojection_rmse_px < 0.1`.

2. **Detect ArUco markers in an existing image** (optional `--calibration` and `--marker-size-m` enable 3D pose estimation):

```powershell
.\.venv\Scripts\python.exe vision.py detect legacy\test.png --output ..\..\..\VALIDATION\artefact-real-check
```

Expected output on `legacy/test.png`: detects `DICT_6X6_1000` marker IDs `13`, `29`, and `26`.

3. **Calibrate from chessboard images** (requires at least 3 varied views with detectable inner corners):

```powershell
.\.venv\Scripts\python.exe vision.py calibrate <view1.jpg> <view2.jpg> <view3.jpg> --output <out-dir>
```

## Testing

```powershell
.\.venv\Scripts\python.exe -m unittest tests\test_vision.py -v
```

Expected output: 6 tests pass (`OK`).

## Known limitations and legacy notes

- `legacy/Test_camera.py` contains an unescaped Windows path literal (`"C:\Users\..."`) and undefined globals (`mtx`, `dist`), and `legacy/calibrage et image.py`, `calibrage et video.py`, `calibrate camera.py`, `traitement_image.py`, and `treat img.py` assume a live webcam (`VideoStream(src=0)` / `VideoCapture(0)`), OpenCV GUI windows (`cv.imshow`), or missing `./images/*.jpg` paths. They are retained verbatim under `legacy/` for historical reference; use `vision.py` for reproducible offline execution.
- `legacy/code_to_send.py`, `manhattan.py`, `genarate_json_server.py`, and `server de suivi.py` are standalone robot scheduling/movement/status snippets preserved from the same robotics project folder.
- No software license has been assigned yet.
