import cv2
import sys
import imutils
from imutils.video import VideoStream


arucoDict = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_6X6_50)


# # ----- IMAGE -----

# image = cv2.imread("damier_5X5.jpg")

# # Detect ArUco markers in the image 
# (corners, ids, rejected) = cv2.aruco.detectMarkers(image, arucoDict)

# # Draw detected markers on the image
# if ids is not None:
#     cv2.aruco.drawDetectedMarkers(image, corners, ids)

# print(ids)
# cv2.imshow("Image", image)
# cv2.waitKey(0)


# # ----- LIVE VIDEO -----
# CACHED_PTS = None
# CACHED_IDS = None
# Line_Pts = None
# measure = None

# vs = VideoStream(src=0).start()
# while True:
#     frame = vs.read()
#     frame = imutils.resize(frame, width=1000)
#     (corners, ids, rejected) = cv2.aruco.detectMarkers(frame, arucoDict)
#     print(ids, corners)
    
    
    # if len(corners) <= 0:
    #     if CACHED_PTS is not None:
    #         corners = CACHED_PTS
    # if len(corners) > 0:
    #     CACHED_PTS = corners
    #     if ids is not None:
    #        ids = ids.flatten()
    #        CACHED_IDS = ids
    #     else:
    #        if CACHED_IDS is not None:
    #           ids = CACHED_IDS
    #     if len(corners) < 2:
    #        if len(CACHED_PTS) >= 2:
    #           corners = CACHED_PTS
    #     for (markerCorner, markerId) in zip(corners, ids):
    #         print("[INFO] Marker detected")
    #         corners_abcd = markerCorner.reshape((4, 2))
    #         (topLeft, topRight, bottomRight, bottomLeft) = corners_abcd
    #         topRightPoint = (int(topRight[0]), int(topRight[1]))
    #         topLeftPoint = (int(topLeft[0]), int(topLeft[1]))
    #         bottomRightPoint = (int(bottomRight[0]), int(bottomRight[1]))
    #         bottomLeftPoint = (int(bottomLeft[0]), int(bottomLeft[1]))
    #         cv2.line(frame, topLeftPoint, topRightPoint, (0, 255, 0), 2)
    #         cv2.line(frame, topRightPoint, bottomRightPoint, (0, 255, 0), 2)
    #         cv2.line(frame, bottomRightPoint, bottomLeftPoint, (0, 255, 0), 2)
    #         cv2.line(frame, bottomLeftPoint, topLeftPoint, (0, 255, 0), 2)
    #         cX = int((topLeft[0] + bottomRight[0])//2)
    #         cY = int((topLeft[1] + bottomRight[1])//2)
    
    
    
""""return from the camera's video stream"""

import cv2 as cv
import imutils
from imutils.video import VideoStream
import time
import numpy as np

# List of all predefined ArUco dictionaries in OpenCV
aruco_dicts = [
    cv.aruco.DICT_6X6_50,
   
]

# Initialize the video stream (using the default webcam)
vs = VideoStream(src=0).start()  # `src=0` means using the first available camera
time.sleep(2.0)  # Give the camera time to warm up

print("Press 'q' to exit.")

while True:
    # Capture a frame from the video stream
    frame = vs.read()

    # Get the image width and height for the camera matrix
    h, w = frame.shape[:2]

    # Set a default camera matrix and distortion coefficients
    mtx = np.array([[1000, 0, w / 2], 
                    [0, 1000, h / 2], 
                    [0, 0, 1]], dtype=np.float32)
    dist = np.zeros(4, dtype=np.float32)  # No distortion

    # Loop through each ArUco dictionary
    for arucoDictType in aruco_dicts:
        arucoDict = cv.aruco.getPredefinedDictionary(arucoDictType)

        # Detect ArUco markers in the frame for the current dictionary
        (corners, ids, rejected) = cv.aruco.detectMarkers(frame, arucoDict)

        # If markers are detected
        if ids is not None:
            for i in range(len(ids)):
                # Get the corner coordinates and marker ID
                corner = corners[i]
                marker_id = ids[i][0]

                # Print the marker ID
                print(f"Detected Marker ID: {marker_id}")

                # Print the corner coordinates
                print("Corner Coordinates:")
                for j, point in enumerate(corner[0]):
                    print(f"  Corner {j + 1}: (X={point[0]:.2f}, Y={point[1]:.2f})")
                markerlength=0.1
                # Estimate the pose of the marker (rotation and translation vectors)
                retval, rvec, tvec = cv.aruco.estimatePoseSingleMarkers(corner, markerlength, mtx, dist)
                if retval is not None and retval.size > 0:  # Ensure pose estimation was successful
                    # Extract the translation vector (position)
                    x, y, z = tvec[0][0]
                    print(f"  Position: X={x:.2f}, Y={y:.2f}, Z={z:.2f} meters")
                    # Extract the rotation vector (orientation)
                    print(f"  Rotation Vector: {rvec[0][0]}")

    # Exit the loop when the user presses the 'q' key
    key = cv.waitKey(1) & 0xFF
    if key == ord("q"):
        break

# Release the video stream
vs.stop()
print("Exited.")

