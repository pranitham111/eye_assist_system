import cv2
import mediapipe as mp
import numpy as np

mp_face_mesh = mp.solutions.face_mesh

LEFT_EYE = [33,160,158,133,153,144]

def eye_aspect_ratio(eye_points, landmarks):
    p1 = landmarks[eye_points[0]]
    p2 = landmarks[eye_points[1]]
    p3 = landmarks[eye_points[2]]
    p4 = landmarks[eye_points[3]]
    p5 = landmarks[eye_points[4]]
    p6 = landmarks[eye_points[5]]

    vertical = np.linalg.norm(p2 - p6) + np.linalg.norm(p3 - p5)
    horizontal = np.linalg.norm(p1 - p4)

    ear = vertical / (2.0 * horizontal)
    return ear


def detect_blink(frame, face_mesh):
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = face_mesh.process(rgb)

    if results.multi_face_landmarks:
        for face in results.multi_face_landmarks:
            landmarks = []
            for lm in face.landmark:
                landmarks.append(np.array([lm.x, lm.y]))

            ear = eye_aspect_ratio(LEFT_EYE, landmarks)

            if ear < 0.25:
                # Blink detected
                return True

    return False

def get_ear_from_results(results):
    if results and results.multi_face_landmarks:
        for face in results.multi_face_landmarks:
            landmarks = [np.array([lm.x, lm.y]) for lm in face.landmark]
            return eye_aspect_ratio(LEFT_EYE, landmarks)
    return None

import time

class BlinkController:
    def __init__(self):
        self.blink_start_time = 0.0
        self.long_blink_count = 0
        self.last_long_blink_time = 0.0

    def process_frame(self, ear):
        current_time = time.time()
        if ear is None:
            return False
            
        if ear < 0.25:
            if self.blink_start_time == 0.0:
                self.blink_start_time = current_time
        else:
            if self.blink_start_time > 0.0:
                duration = current_time - self.blink_start_time
                if duration > 0.6:  # Configurable duration for "long" blink (>0.6s)
                    if current_time - self.last_long_blink_time > 4.0:
                        self.long_blink_count = 1  # Reset if too much time passed
                    else:
                        self.long_blink_count += 1
                    self.last_long_blink_time = current_time
                    print(f"Long blink detected! Count: {self.long_blink_count}")
                    
                self.blink_start_time = 0.0
                
        if self.long_blink_count >= 2:
            self.long_blink_count = 0
            return True
        return False
