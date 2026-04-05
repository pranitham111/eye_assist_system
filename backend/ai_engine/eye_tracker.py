import cv2
import mediapipe as mp
import numpy as np

# MediaPipe FaceMesh landmarks for eyes
LEFT_EYE = [362, 382, 381, 380, 374, 373, 390, 249, 263, 466, 388, 387, 386, 385, 384, 398]
RIGHT_EYE = [33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246]
LEFT_PUPIL = [468] # Alternatively average of left eye indices
RIGHT_PUPIL = [473] # Alternatively average of right eye indices

import urllib.request
import os
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

MODEL_URL = 'https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task'
MODEL_PATH = os.path.join(os.path.dirname(__file__), 'face_landmarker.task')

class EyeTracker:
    def __init__(self):
        if not os.path.exists(MODEL_PATH):
            print("Downloading face_landmarker model...")
            urllib.request.urlretrieve(MODEL_URL, MODEL_PATH)
            
        base_options = python.BaseOptions(model_asset_path=MODEL_PATH)
        options = vision.FaceLandmarkerOptions(
            base_options=base_options,
            output_face_blendshapes=False,
            output_facial_transformation_matrixes=False,
            num_faces=1,
            min_face_detection_confidence=0.5,
            min_face_presence_confidence=0.5,
            min_tracking_confidence=0.5
        )
        self.detector = vision.FaceLandmarker.create_from_options(options)

    def _euclidean_distance(self, point1, point2):
        return np.linalg.norm(np.array(point1) - np.array(point2))

    def _calculate_ear(self, eye_points, landmarks, img_w, img_h):
        """Calculates Eye Aspect Ratio (EAR) given eye landmark indices."""
        # Eye landmarks ordered along the contour
        # Extracting specific vertical and horizontal points according to standard EAR formula
        # MediaPipe provides many points, we select vertical opposites and horizontal extremes.
        # This is a simplified reliable mapping for MediaPipe points:
        
        # Horizontal
        p_left = np.array([landmarks[eye_points[0]].x * img_w, landmarks[eye_points[0]].y * img_h])
        p_right = np.array([landmarks[eye_points[8]].x * img_w, landmarks[eye_points[8]].y * img_h])
        
        # Vertical 1
        p_top1 = np.array([landmarks[eye_points[12]].x * img_w, landmarks[eye_points[12]].y * img_h])
        p_bot1 = np.array([landmarks[eye_points[4]].x * img_w, landmarks[eye_points[4]].y * img_h])
        
        # Vertical 2
        p_top2 = np.array([landmarks[eye_points[11]].x * img_w, landmarks[eye_points[11]].y * img_h])
        p_bot2 = np.array([landmarks[eye_points[5]].x * img_w, landmarks[eye_points[5]].y * img_h])

        horiz_dist = self._euclidean_distance(p_left, p_right)
        vert_dist1 = self._euclidean_distance(p_top1, p_bot1)
        vert_dist2 = self._euclidean_distance(p_top2, p_bot2)

        if horiz_dist == 0:
            return 0.0
            
        ear = (vert_dist1 + vert_dist2) / (2.0 * horiz_dist)
        return ear

    def process_frame(self, frame):
        """
        Process the frame to extract EAR and average pupil coordinates.
        Returns: (ear, pupil_x, pupil_y) or (None, None, None) if no face found.
        """
        img_h, img_w, _ = frame.shape
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
        results = self.detector.detect(mp_image)
        
        if not results.face_landmarks:
            return None, None, None
            
        landmarks = results.face_landmarks[0]
        
        # Calculate EAR for both eyes
        left_ear = self._calculate_ear(LEFT_EYE, landmarks, img_w, img_h)
        right_ear = self._calculate_ear(RIGHT_EYE, landmarks, img_w, img_h)
        avg_ear = (left_ear + right_ear) / 2.0
        
        # Get pupil position
        # Note: MediaPipe returns pupil center directly when refine_landmarks=True
        # 468 = left pupil, 473 = right pupil.
        l_pupil_x = landmarks[468].x
        l_pupil_y = landmarks[468].y
        r_pupil_x = landmarks[473].x
        r_pupil_y = landmarks[473].y
        
        # Average pupil coordinates in normalized space [0.0, 1.0]
        avg_pupil_x = (l_pupil_x + r_pupil_x) / 2.0
        avg_pupil_y = (l_pupil_y + r_pupil_y) / 2.0
        
        return avg_ear, avg_pupil_x, avg_pupil_y
