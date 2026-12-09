# -*- coding: utf-8 -*-
"""
Created on Fri Nov  8 16:18:12 2024
Calibration de la camera
@author: ntang
"""

import numpy as np
import cv2 as cv
import glob
 
# termination criteria
criteria = (cv.TERM_CRITERIA_EPS + cv.TERM_CRITERIA_MAX_ITER, 30, 0.001)
 
# prepare object points, like (0,0,0), (1,0,0), (2,0,0) ....,(6,5,0)
objp = np.zeros((6*7,3), np.float32)
objp[:,:2] = np.mgrid[0:7,0:6].T.reshape(-1,2)
 
# Arrays to store object points and image points from all the images.
objpoints = [] # 3d point in real world space
imgpoints = [] # 2d points in image plane.
 
images = glob.glob('*.jpg')
 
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







# """"test caméra"""

import sys
import imutils
from imutils.video import VideoStream


# arucoDict = cv.aruco.getPredefinedDictionary(cv.aruco.DICT_6X6_50)


# # ----- IMAGE -----

# image = cv.imread("testmarker.jpg")

# # Detect ArUco markers in the image
# (corners, ids, rejected) = cv.aruco.detectMarkers(image, arucoDict)

# # Draw detected markers on the image
# if ids is not None:
#     cv.aruco.drawDetectedMarkers(image, corners, ids)

# print(ids)
# cv.imshow("Image", image)
# cv.waitKey(0)


# ----- LIVE VIDEO -----
CACHED_PTS = None
CACHED_IDS = None
Line_Pts = None
measure = None
arucoDict=cv.aruco.getPredefinedDictionary(cv.aruco.DICT_6X6_50)
vs = VideoStream(src=0).start()
while True:
    frame = vs.read()
    frame = imutils.resize(frame, width=1000)
    (corners, ids, rejected) = cv.aruco.detectMarkers(frame, arucoDict)

    
    markerSizeInCM = 10
    rvec , tvec, _ = cv.aruco.estimatePoseSingleMarkers(corners, markerSizeInCM, mtx, dist)
    # if tvec is None or tvec.size < 3:
    #     print('rien à signaler')
    # else:
    print(tvec, ids)


 # Partie test caméra




