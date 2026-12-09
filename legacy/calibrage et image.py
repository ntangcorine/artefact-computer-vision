# -*- coding: utf-8 -*-
"""
Created on Tue Nov 19 10:40:06 2024
Je calibre, ensuite je detecte les distance
@author: ntang
"""

import numpy as np
import cv2 as cv
import glob
 
def calibcam():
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
             
            cv.waitKey(500)
     
    cv.destroyAllWindows()
    
    ret, mtx, dist, rvecs, tvecs = cv.calibrateCamera(objpoints, imgpoints, gray.shape[::-1], None, None)
    np.savez('camera_calib_data.npz', calibration_matrix=mtx, distortion_matrix=dist)
    


""""test caméra"""

import sys
import imutils
from imutils.video import VideoStream
def camera(pathimage, marker_size):
     data = np.load('camera_calib_data.npz')
     mtx = data['calibration_matrix']
     dist = data['distortion_matrix']

     arucoDict = cv.aruco.getPredefinedDictionary(cv.aruco.DICT_6X6_50)
     if pathimage=="":
         cap=cv.VideoCapture(0)
         ret,cap=cap.read()
         cv.imwrite('capture.jpg', cap)
         image=cv.imread('capture.jpg')
     else:
         image = cv.imread(pathimage)

     if image is None:
       print("image non trouvée")
       return []

   # Detect ArUco markers in the image
     corners, ids, rejected = cv.aruco.detectMarkers(image, arucoDict)
     results = []

     if ids is not None:
           for i, mesids in enumerate(ids):
           # Estimate pose for each marker
               rVec, tVec, _ = cv.aruco.estimatePoseSingleMarkers(
               [corners[i]], marker_size, mtx, dist
           )
           
           # Extract translation vector (x, y, z)
           x, y, z = tVec[0][0]
           
           # Append results as (id, x, y, z)
           results.append((int(mesids[0]), x, y, z-0.3))
   
           return results
       
        
calibcam()
camera('Damier.jpg', 0.02)

       















