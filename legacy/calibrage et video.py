# -*- coding: utf-8 -*-
"""
Created on Tue Nov 19 11:10:23 2024
cALIBRATION TEST WITH VIDEO
@author: ntang
"""
"""
Created on Tue Nov 19 10:40:06 2024
Je calibre, ensuite je detecte les distance
@author: ntang
"""

import numpy as np
import cv2 as cv
import glob
import cv2 as cv

from imutils.video import VideoStream
import time

 
# termination criteria
criteria = (cv.TERM_CRITERIA_EPS + cv.TERM_CRITERIA_MAX_ITER, 30, 0.001)
 
# prepare object points, like (0,0,0), (1,0,0), (2,0,0) ....,(6,5,0)
objp = np.zeros((6*7,3), np.float32)
objp[:,:2] = np.mgrid[0:7,0:6].T.reshape(-1,2)
 
# Arrays to store object points and image points from all the images.
objpoints = [] # 3d point in real world space
imgpoints = [] # 2d points in image plane.
 
images = glob.glob('./images/*.jpg')
 
for fname in images:
    img = cv.imread(fname)
    gray = cv.cvtColor(img, cv.COLOR_BGR2GRAY)
 
    # Find the chess board corners
    ret, corners = cv.findChessboardCorners(gray, (7,6), None)
 
    # If found, add object points, image points (after refining them)
    if ret == True:
        objpoints.append(objp)
 
        corners2 = cv.cornerSubPix(gray,corners, (11,11), (-1,-1), criteria)
        imgpoints.append(corners2)
 
        # Draw and display the corners
        cv.drawChessboardCorners(img, (7,6), corners2, ret)
        cv.imshow('img', img)
        cv.waitKey(500)
 
cv.destroyAllWindows()

ret, mtx, dist, rvecs, tvecs = cv.calibrateCamera(objpoints, imgpoints, gray.shape[::-1], None, None)

print(tvecs)







# List of all predefined ArUco dictionaries in OpenCV
aruco_dicts = [
    cv.aruco.DICT_6X6_50,
   
]

vs = VideoStream(src=0).start()  
time.sleep(2.0)  

print("Press 'q' to exit.")

while True:
    # Capture a frame from the video stream
    frame = vs.read()

    # Get the image width and height for the camera matrix
    h, w = frame.shape[:2]



    arucoDict = cv.aruco.getPredefinedDictionary(cv.aruco.DICT_6X6_50)

        # Detect ArUco markers in the frame for the current dictionary
    (corners, ids, rejected) = cv.aruco.detectMarkers(frame, arucoDict)

        # If markers are detected
    if ids is not None:
        rVec, tVec, _ = cv.aruco.estimatePoseSingleMarkers(corners,0.1,mtx,dist)
        print(ids)
        print("X", tVec[0][0][0])
        print("Y", tVec[0][0][1])
        print("Distance de la camera", tVec[0][0][2]*10 ) # distance corrigée en cm

vs.stop()
print("Exited.")

