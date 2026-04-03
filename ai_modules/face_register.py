import face_recognition
import cv2
import numpy as np
from backend.database.db import get_db

def register_face(patient_id):
    cap = cv2.VideoCapture(0)
    print("Camera active. Please look at the camera for face registration.")

    db = get_db()
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # Performance optimization: Resize frame
        small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
        rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

        # Detect faces
        face_locations = face_recognition.face_locations(rgb_small_frame)
        
        if len(face_locations) > 0:
            # Encode the first face found
            face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)
            if face_encodings:
                encoding = face_encodings[0]
                
                # Save as BLOB to DB
                try:
                    db.execute(
                        "INSERT INTO face_encodings(patient_id, encoding) VALUES (?, ?)",
                        (patient_id, encoding.tobytes())
                    )
                    db.commit()
                    print(f"Face encoding saved for patient ID: {patient_id}")
                    break
                except Exception as e:
                    print(f"Error saving encoding: {e}")
                    db.rollback()
                    break

        cv2.imshow("Register Face - Look directly at the camera", frame)

        if cv2.waitKey(1) == 27: # ESC to cancel
            break

    cap.release()
    cv2.destroyAllWindows()
    db.close()
