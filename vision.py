"""Offline camera calibration and ArUco analysis for the ARTEFACT project.

No camera, network access or file writes occur on import. Distances use metres.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import cv2 as cv
import numpy as np


def read_image(path):
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f"Image does not exist: {path}")
    image = cv.imdecode(np.fromfile(path, dtype=np.uint8), cv.IMREAD_COLOR)
    if image is None:
        raise ValueError(f"Cannot decode image: {path}")
    return image


def validate_calibration(matrix, distortion):
    matrix = np.asarray(matrix, dtype=np.float64)
    distortion = np.asarray(distortion, dtype=np.float64).reshape(-1)
    if matrix.shape != (3, 3) or not np.isfinite(matrix).all():
        raise ValueError("Camera matrix must be finite and 3 by 3.")
    if matrix[0, 0] <= 0 or matrix[1, 1] <= 0 or not np.allclose(matrix[2], [0, 0, 1]):
        raise ValueError("Camera focal lengths must be positive and last row [0, 0, 1].")
    if len(distortion) not in (4, 5, 8, 12, 14) or not np.isfinite(distortion).all():
        raise ValueError("Unsupported or nonfinite distortion coefficients.")
    return matrix, distortion


def load_calibration(path):
    with np.load(path, allow_pickle=False) as data:
        return validate_calibration(data['calibration_matrix'], data['distortion_matrix'])


def marker_object_points(size_m):
    if not np.isfinite(size_m) or size_m <= 0:
        raise ValueError("Marker size must be a positive finite length in metres.")
    half = size_m / 2
    # OpenCV IPPE square order: top left, top right, bottom right, bottom left.
    return np.array([[-half, half, 0], [half, half, 0],
                     [half, -half, 0], [-half, -half, 0]], dtype=np.float64)


def estimate_pose(corners, size_m, matrix, distortion):
    matrix, distortion = validate_calibration(matrix, distortion)
    points = np.asarray(corners, dtype=np.float64).reshape(4, 2)
    if not np.isfinite(points).all():
        raise ValueError("Marker corners must be finite.")
    objects = marker_object_points(size_m)
    ok, rotation, translation = cv.solvePnP(
        objects, points, matrix, distortion, flags=cv.SOLVEPNP_IPPE_SQUARE)
    if not ok or not np.isfinite(rotation).all() or not np.isfinite(translation).all():
        raise ValueError("Marker pose could not be estimated.")
    if translation[2, 0] <= 0:
        raise ValueError("Estimated marker is behind the camera.")
    projected, _ = cv.projectPoints(objects, rotation, translation, matrix, distortion)
    error = float(np.sqrt(np.mean(np.sum((projected.reshape(4, 2) - points) ** 2, axis=1))))
    return rotation, translation, error


def detect_markers(image, dictionary='DICT_6X6_1000', calibration=None, size_m=None):
    if image is None or image.ndim not in (2, 3) or image.size == 0:
        raise ValueError("A nonempty grayscale or colour image is required.")
    if not dictionary.startswith('DICT_') or not hasattr(cv.aruco, dictionary):
        raise ValueError("Unknown ArUco dictionary.")
    if (calibration is None) != (size_m is None):
        raise ValueError("Pose requires both calibration and physical marker size.")
    marker_dictionary = cv.aruco.getPredefinedDictionary(getattr(cv.aruco, dictionary))
    corners, ids, _ = cv.aruco.ArucoDetector(marker_dictionary).detectMarkers(image)
    annotated = cv.cvtColor(image, cv.COLOR_GRAY2BGR) if image.ndim == 2 else image.copy()
    records = []
    if ids is not None:
        cv.aruco.drawDetectedMarkers(annotated, corners, ids)
        for marker_id, points in zip(ids.ravel(), corners):
            record = {'id': int(marker_id), 'corners_px': points.reshape(4, 2).tolist()}
            if calibration is not None:
                rotation, translation, error = estimate_pose(points, size_m, *calibration)
                record.update(translation_m=translation.ravel().tolist(),
                              rotation_vector=rotation.ravel().tolist(),
                              reprojection_rmse_px=error)
            records.append(record)
    return records, annotated


def calibrate_images(paths, board=(7, 6), square_m=0.02):
    if min(board) < 2 or not np.isfinite(square_m) or square_m <= 0:
        raise ValueError("Board is inner-corner columns/rows; square length must be positive.")
    objects = np.zeros((board[0] * board[1], 3), np.float32)
    objects[:, :2] = np.mgrid[0:board[0], 0:board[1]].T.reshape(-1, 2) * square_m
    object_views, image_views, used = [], [], []
    image_size = None
    for path in paths:
        gray = cv.cvtColor(read_image(path), cv.COLOR_BGR2GRAY)
        size = gray.shape[::-1]
        if image_size is not None and image_size != size:
            raise ValueError("Calibration images must have identical dimensions.")
        image_size = size
        found, points = cv.findChessboardCorners(gray, board)
        if found:
            refined = cv.cornerSubPix(gray, points, (11, 11), (-1, -1),
                                     (cv.TERM_CRITERIA_EPS + cv.TERM_CRITERIA_MAX_ITER, 30, 0.001))
            object_views.append(objects.copy())
            image_views.append(refined)
            used.append(str(path))
    if len(used) < 3:
        raise ValueError("Need at least three detected board views; use varied orientations.")
    rms, matrix, distortion, _, _ = cv.calibrateCamera(
        object_views, image_views, image_size, None, None)
    matrix, distortion = validate_calibration(matrix, distortion)
    if not np.isfinite(rms):
        raise ValueError("Calibration failed to produce finite reprojection error.")
    return matrix, distortion, {'rms_px': float(rms), 'views': used, 'image_size': list(image_size)}


def synthetic_fixture():
    dictionary = cv.aruco.getPredefinedDictionary(cv.aruco.DICT_6X6_1000)
    image = np.full((480, 640), 255, np.uint8)
    image[160:320, 240:400] = cv.aruco.generateImageMarker(dictionary, 4, 160)
    matrix = np.array([[800., 0, 320.], [0, 800., 240.], [0, 0, 1.]])
    return image, matrix, np.zeros(5)


def new_output(path):
    path = Path(path)
    path.mkdir(parents=True, exist_ok=False)
    return path


def write_png(path, image):
    ok, data = cv.imencode('.png', image)
    if not ok:
        raise ValueError("Image encoding failed.")
    with Path(path).open('xb') as stream:
        stream.write(data.tobytes())


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    demo = sub.add_parser('demo', help='Deterministic camera-free marker/pose example')
    demo.add_argument('--output', type=Path, required=True)
    detect = sub.add_parser('detect', help='Detect markers in an existing image')
    detect.add_argument('image', type=Path)
    detect.add_argument('--dictionary', default='DICT_6X6_1000')
    detect.add_argument('--calibration', type=Path)
    detect.add_argument('--marker-size-m', type=float)
    detect.add_argument('--output', type=Path, required=True)
    calibrate = sub.add_parser('calibrate', help='Calibrate from varied chessboard views')
    calibrate.add_argument('images', type=Path, nargs='+')
    calibrate.add_argument('--board-cols', type=int, default=7)
    calibrate.add_argument('--board-rows', type=int, default=6)
    calibrate.add_argument('--square-size-m', type=float, default=0.02)
    calibrate.add_argument('--output', type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == 'calibrate':
            matrix, distortion, result = calibrate_images(
                args.images, (args.board_cols, args.board_rows), args.square_size_m)
            output = new_output(args.output)
            np.savez(output / 'camera_calib_data.npz', calibration_matrix=matrix,
                     distortion_matrix=distortion)
        else:
            if args.command == 'demo':
                image, matrix, distortion = synthetic_fixture()
                records, annotated = detect_markers(image, calibration=(matrix, distortion), size_m=0.04)
                if len(records) != 1 or records[0]['id'] != 4:
                    raise ValueError("Synthetic fixture detection failed.")
                result = {'fixture': 'synthetic; not a physical camera calibration', 'markers': records}
            else:
                image = read_image(args.image)
                calibration = load_calibration(args.calibration) if args.calibration else None
                records, annotated = detect_markers(image, args.dictionary, calibration, args.marker_size_m)
                result = {'image': str(args.image), 'markers': records}
            output = new_output(args.output)
            write_png(output / 'annotated.png', annotated)
        (output / 'result.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n', encoding='utf-8')
        print(json.dumps(result, allow_nan=False))
    except (ValueError, OSError, KeyError, cv.error) as error:
        parser.exit(2, f"Error: {error}\n")


if __name__ == '__main__':
    main()
