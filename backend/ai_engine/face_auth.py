import cv2
import numpy as np
import os
import shutil

DATASET_DIR = "face_dataset"
os.makedirs(DATASET_DIR, exist_ok=True)

class FaceAuthenticator:
    def __init__(self):
        # We use standard Haar cascade for robust face detection before recognizing
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        self.recognizer = cv2.face.LBPHFaceRecognizer_create()
        self.model_path = "face_dataset/lbph_model.yml"
        
        if os.path.exists(self.model_path):
            self.recognizer.read(self.model_path)
            self.is_trained = True
        else:
            self.is_trained = False

    def collect_dataset(self, patient_id: int, frames: list):
        """
        Takes a list of raw frames (e.g. 30 frames), detects face,
        and saves them to the dataset directory for the patient.
        """
        patient_dir = os.path.join(DATASET_DIR, str(patient_id))
        os.makedirs(patient_dir, exist_ok=True)
        
        saved_count = 0
        for i, frame in enumerate(frames):
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)
            
            # If a face is found, crop and save it
            for (x, y, w, h) in faces:
                face_img = gray[y:y+h, x:x+w]
                cv2.imwrite(os.path.join(patient_dir, f"{saved_count}.jpg"), face_img)
                saved_count += 1
                break  # only one face per frame
                
        return saved_count

    def train_model(self):
        """
        Reads all images in DATASET_DIR, trains the LBPH model, and saves it.
        """
        faces = []
        ids = []
        
        for patient_id_str in os.listdir(DATASET_DIR):
            patient_dir = os.path.join(DATASET_DIR, patient_id_str)
            if not os.path.isdir(patient_dir):
                continue
                
            try:
                patient_id = int(patient_id_str)
            except ValueError:
                continue
                
            for img_name in os.listdir(patient_dir):
                if img_name.endswith(".jpg"):
                    img_path = os.path.join(patient_dir, img_name)
                    img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
                    faces.append(img)
                    ids.append(patient_id)
                    
        if len(faces) > 0:
            self.recognizer.train(faces, np.array(ids))
            self.recognizer.save(self.model_path)
            self.is_trained = True
            return True
        return False

    def authenticate(self, frame):
        """
        Takes a raw frame, detects face, and attempts to recognize it.
        Returns the patient_id if recognized with high confidence, else None.
        """
        if not self.is_trained:
            return None, "Model not trained"
            
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)
        
        for (x, y, w, h) in faces:
            face_img = gray[y:y+h, x:x+w]
            patient_id, confidence = self.recognizer.predict(face_img)
            
            # Confidence in LBPH is distance (lower is better, 0 is exact match)
            if confidence < 80: # Adjust threshold as needed
                return patient_id, confidence
                
        return None, "No face found or low confidence"

face_authenticator = FaceAuthenticator()
