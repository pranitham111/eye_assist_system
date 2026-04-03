import face_recognition
import cv2
import numpy as np
import mediapipe as mp
from backend.database.db import get_db
from backend.security.session_manager import set_user, get_user
from ai_modules.blink_detection import get_ear_from_results
import time
import logging

def login_face():
    db = get_db()
    logging.info("Face login session started.")
    
    # Load all known encodings from DB
    known_data = db.execute("SELECT patient_id, encoding FROM face_encodings").fetchall()
    
    known_face_encodings = []
    known_face_patient_ids = []
    
    for row in known_data:
        encoding = np.frombuffer(row['encoding'], dtype=np.float64)
        known_face_encodings.append(encoding)
        known_face_patient_ids.append(row['patient_id'])

    cap = cv2.VideoCapture(0)
    mp_face_mesh = mp.solutions.face_mesh
    face_mesh = mp_face_mesh.FaceMesh(max_num_faces=1, refine_landmarks=True)

    print("\n[LOGIN] Please look at the camera.")
    
    login_state = "DETECT_FACE" # DETECT_FACE -> WAIT_FOR_BLINK -> VERIFY_MATCH
    blink_detected = False
    target_patient_id = None
    
    while True:
        ret, frame = cap.read()
        if not ret: break
        
        frame = cv2.flip(frame, 1)
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = face_mesh.process(rgb_frame)
        
        # 1. DETECT FACE & OPTIMIZE
        small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
        rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
        
        status_text = "Searching for face..."
        color = (0, 255, 255) # Yellow

        if results.multi_face_landmarks:
            if login_state == "DETECT_FACE":
                status_text = "Face detected! PLEASE BLINK to verify liveness."
                login_state = "WAIT_FOR_BLINK"
            
            elif login_state == "WAIT_FOR_BLINK":
                ear = get_ear_from_results(results)
                if ear and ear < 0.20: # Threshold for blink
                    print("[LOGIN] Blink detected! Verifying identity...")
                    status_text = "Verifying identity..."
                    login_state = "VERIFY_MATCH"
                else:
                    status_text = "PLEASE BLINK NOW"
                    color = (0, 165, 255) # Orange
            
            elif login_state == "VERIFY_MATCH":
                face_locations = face_recognition.face_locations(rgb_small_frame)
                face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)
                
                match_found = False
                for face_encoding in face_encodings:
                    matches = face_recognition.compare_faces(known_face_encodings, face_encoding)
                    if True in matches:
                        idx = matches.index(True)
                        target_patient_id = known_face_patient_ids[idx]
                        match_found = True
                        break
                
                if match_found:
                    set_user(target_patient_id)
                    logging.info(f"Successful login for Patient ID: {target_patient_id}")
                    break
                else:
                    print("[LOGIN] Identity mismatch. Restarting...")
                    login_state = "DETECT_FACE"

        # Display Feedback
        cv2.putText(frame, status_text, (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
        cv2.imshow("Secure Face Login", frame)
        
        if cv2.waitKey(1) == 27: # ESC
            logging.info("Login cancelled by user.")
            break

    cap.release()
    cv2.destroyAllWindows()
    db.close()
    return get_user()
