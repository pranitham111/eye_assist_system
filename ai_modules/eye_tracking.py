import cv2
import mediapipe as mp
import numpy as np

mp_face_mesh = mp.solutions.face_mesh
LEFT_IRIS = [474, 475, 476, 477]
RIGHT_IRIS = [469, 470, 471, 472]

def get_gaze_position(frame, face_mesh):
    """
    Returns the normalized (x, y) coordinates of the user's gaze 
    based on the center of the irises.
    Returns None if no face is detected.
    """
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = face_mesh.process(rgb)
    
    if results.multi_face_landmarks:
        for face in results.multi_face_landmarks:
            landmarks = []
            for lm in face.landmark:
                landmarks.append(np.array([lm.x, lm.y]))
            
            # Calculate center of left iris
            left_iris_pts = np.array([landmarks[pt] for pt in LEFT_IRIS])
            left_center = left_iris_pts.mean(axis=0)
            
            # Calculate center of right iris 
            right_iris_pts = np.array([landmarks[pt] for pt in RIGHT_IRIS])
            right_center = right_iris_pts.mean(axis=0)
            
            # Average the two centers to get a rough gaze estimate
            gaze_x = (left_center[0] + right_center[0]) / 2.0
            gaze_y = (left_center[1] + right_center[1]) / 2.0
            
            return gaze_x, gaze_y
            
    return None
