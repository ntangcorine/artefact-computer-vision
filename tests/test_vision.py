import tempfile
import unittest
from pathlib import Path

import cv2 as cv
import numpy as np
import vision


class VisionTests(unittest.TestCase):
    def test_marker_detection_and_analytic_depth(self):
        image, matrix, distortion = vision.synthetic_fixture()
        records, annotated = vision.detect_markers(image, calibration=(matrix, distortion), size_m=0.04)
        self.assertEqual([x['id'] for x in records], [4])
        # Pinhole geometry: z = focal_px * physical_side / observed_side_px.
        self.assertAlmostEqual(records[0]['translation_m'][2], 800 * 0.04 / 159, delta=0.003)
        self.assertLess(records[0]['reprojection_rmse_px'], 0.1)
        self.assertEqual(annotated.shape, (480, 640, 3))

    def test_pose_recovers_known_camera_projection(self):
        _, matrix, distortion = vision.synthetic_fixture()
        translation = np.array([0.02, -0.01, 0.5])
        corners, _ = cv.projectPoints(vision.marker_object_points(0.04),
                                      np.array([0.2, -0.1, 0.05]), translation, matrix, distortion)
        _, recovered, error = vision.estimate_pose(corners, 0.04, matrix, distortion)
        np.testing.assert_allclose(recovered.ravel(), translation, atol=1e-8)
        self.assertLess(error, 1e-6)

    def test_blank_image_returns_no_markers(self):
        records, _ = vision.detect_markers(np.full((100, 100), 255, np.uint8))
        self.assertEqual(records, [])

    def test_calibration_recovers_synthetic_camera(self):
        # Render varied views using an independently specified pinhole camera.
        _, matrix, _ = vision.synthetic_fixture()
        board = np.zeros((420, 480), np.uint8)
        for row in range(7):
            for col in range(8):
                board[row*60:(row+1)*60, col*60:(col+1)*60] = 255 * ((row + col) % 2)
        world = np.array([[-.02, -.02, 0], [.14, -.02, 0],
                          [.14, .12, 0], [-.02, .12, 0]], np.float64)
        pixel = np.array([[0, 0], [479, 0], [479, 419], [0, 419]], np.float32)
        with tempfile.TemporaryDirectory() as folder:
            paths = []
            for i, rotation in enumerate([[.1, .2, .02], [-.2, .15, -.1],
                                           [.25, -.2, .1], [-.15, -.25, -.1],
                                           [.1, -.3, .15], [-.25, .1, .05]]):
                translation = np.array([-.06 + (i % 3 - 1)*.025, -.05, .55 + i*.025])
                corners, _ = cv.projectPoints(world, np.array(rotation), translation, matrix, np.zeros(5))
                transform = cv.getPerspectiveTransform(pixel, corners.reshape(4, 2).astype(np.float32))
                image = cv.warpPerspective(board, transform, (640, 480), borderValue=127)
                path = Path(folder) / f'view-{i}.png'
                vision.write_png(path, image)
                paths.append(path)
            recovered, _, result = vision.calibrate_images(paths)
            self.assertEqual(len(result['views']), 6)
            self.assertLess(result['rms_px'], .6)
            self.assertAlmostEqual(recovered[0, 0], 800, delta=60)
            self.assertAlmostEqual(recovered[1, 1], 800, delta=60)

    def test_invalid_inputs(self):
        with self.assertRaises(FileNotFoundError):
            vision.read_image('this-file-does-not-exist.png')
        with self.assertRaises(ValueError):
            vision.validate_calibration(np.zeros((3, 3)), np.zeros(5))
        with self.assertRaises(ValueError):
            vision.marker_object_points(0)
        with self.assertRaises(ValueError):
            vision.calibrate_images([])
        with self.assertRaises(ValueError):
            vision.detect_markers(np.zeros((100, 100), np.uint8), size_m=0.04)

    def test_calibration_archive_round_trip_and_output_preservation(self):
        _, matrix, distortion = vision.synthetic_fixture()
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'calibration.npz'
            np.savez(path, calibration_matrix=matrix, distortion_matrix=distortion)
            loaded, coeffs = vision.load_calibration(path)
            np.testing.assert_array_equal(matrix, loaded)
            np.testing.assert_array_equal(distortion, coeffs)
            with self.assertRaises(FileExistsError):
                vision.new_output(folder)


if __name__ == '__main__':
    unittest.main()
