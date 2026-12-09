# -*- coding: utf-8 -*-
"""
Created on Tue Nov 19 15:09:39 2024

@author: ntang
"""

"""test matrice de distortion"""
import cv2
import numpy as np

def test_camera_matrix(matrix_camera, dist_coeffs, image_path, checkerboard_size=(7, 7), square_size=2):
    # Vérification de la forme de la matrice
    if matrix_camera.shape != (3, 3):
        print("Erreur : La matrice de caméra n'est pas de dimension 3x3.")
        return False
    if matrix_camera[0, 0] <= 0 or matrix_camera[1, 1] <= 0:
        print("Erreur : Les éléments de focale (fx, fy) doivent être positifs.")
        return False
    print("Matrice de caméra valide en termes de dimensions et de valeurs.")

    # Chargement de l'image
    image = cv2.imread(image_path)
    if image is None:
        print("Erreur : Impossible de charger l'image.")
        return False
    # Convertir en niveaux de gris
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # Définir les points du checkerboard dans le monde réel (3D)
    objp = np.zeros((checkerboard_size[0] * checkerboard_size[1], 3), np.float32)
    objp[:, :2] = np.mgrid[0:checkerboard_size[1], 0:checkerboard_size[0]].T.reshape(-1, 2) * square_size
    # Rechercher les coins du checkerboard
    ret, corners = cv2.findChessboardCorners(gray, checkerboard_size, None)
    if not ret:
        print("Erreur : Checkerboard non trouvé dans l'image.")
        return False

    # Projection des points 3D dans l'image
    retval, rvec, tvec = cv2.solvePnP(objp, corners, matrix_camera, dist_coeffs)
    if not retval:
        print("Erreur : Échec de la pose estimation avec les points du checkerboard.")
        return False

    # Calculer la projection
    imgpts, _ = cv2.projectPoints(objp, rvec, tvec, matrix_camera, dist_coeffs)
    print(imgpts)
    # Dessiner les points projetés pour visualiser l'alignement
    for pt in imgpts:
        cv2.circle(image, tuple(pt[0].astype(int)), 5, (0, 255, 0), -1)

    # Afficher l'image avec les projections
    cv2.imshow("Image avec Points Projet", image)
    cv2.waitKey(0)
    cv2.destroyAllWindows()

    print("La matrice de caméra semble bonne et les projections sont visibles sur l'image.")
    return True

# Exemple d'utilisation
matrix_camera = mtx

dist_coeffs = dist # Exemple de distorsion

image_path = "C:\Users\ntang\Desktop\ARTEFACT\images\WIN_20241119_09_24_49_Pro.jpg"
test_camera_matrix(matrix_camera, dist_coeffs, image_path)












"""No touch"""