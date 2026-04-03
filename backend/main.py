from flask import Flask, request, jsonify, Response
from flask_cors import CORS
from flask_sock import Sock
import sqlite3
import json
import time
import logging
import os

# Import our AI Modules & Actions
from ai_modules.chatbot import get_gemini_response
from entertainment.youtube_api import play_comedy
from entertainment.music_player import play_music
from alerts.caretaker_alert import send_alert
from services.speech import speak

import cv2
import mediapipe as mp
import threading
from ai_modules.blink_detection import detect_blink, BlinkController, get_ear_from_results
from ai_modules.head_tracking import HeadMovementDetector
from ai_modules.eye_tracking import get_gaze_position

# New Database & Session Management
from backend.database.db import get_db, init_db
from backend.security.session_manager import get_user, set_user
from backend.api.register_patient import register_patient

app = Flask(__name__)
CORS(app)
sock = Sock(app)

# Initialize Logging
log_dir = os.path.join(os.getcwd(), "backend", "logs")
if not os.path.exists(log_dir):
    os.makedirs(log_dir)
logging.basicConfig(filename=os.path.join(log_dir, "system.log"), level=logging.INFO, 
                    format='%(asctime)s %(levelname)s:%(message)s')

logging.info("System starting up...")
init_db()

def connect_db():
    return sqlite3.connect("patients.db")

@app.route("/register_patient", methods=["POST"])
def route_register_patient():
    return register_patient()

@app.route("/get_session_user", methods=["GET"])
def get_session_user():
    user_id = get_user()
    return jsonify({"patient_id": user_id})

@app.route("/load_dashboard", methods=["GET"])
def load_dashboard_data():
    patient_id = get_user()
    if not patient_id:
        return jsonify({"error": "No user logged in"}), 401

    db = get_db()
    try:
        patient = db.execute("SELECT * FROM patients WHERE id=?", (patient_id,)).fetchone()
        if not patient:
            return jsonify({"error": "Patient not found"}), 404
        
        caretakers = db.execute("SELECT * FROM caretakers WHERE patient_id=?", (patient_id,)).fetchall()
        
        return jsonify({
            "patient": dict(patient),
            "caretakers": [dict(c) for c in caretakers]
        })
    finally:
        db.close()

pending_action = None
waiting_for_confirmation = False
confirmation_lock = threading.Lock()

def actually_execute_action(action_label):
    print(f"Confirmed Action from Frontend: {action_label}")
    if "youtube" in action_label:
        response = get_gemini_response("The patient just opened YouTube to watch a comedy video. Say something very short and friendly.")
        speak(response)
        play_comedy()
    elif "music" in action_label:
        response = get_gemini_response("The patient just opened Spotify to listen to music. Say a short, cheerful 1-sentence comment.")
        speak(response)
        play_music()
    elif "help" in action_label or "emergency" in action_label:
        send_alert()
    else:
        # Default Gemini interaction for standard custom buttons
        response = get_gemini_response(f"The patient pressed the {action_label} button on their communication dashboard. Create a 1 sentence helpful voice response confirming you received it.")
        speak(response)

@app.route("/message_send", methods=["POST"])
def execute_frontend_action():
    global pending_action, waiting_for_confirmation
    data = request.json
    action_label = data.get("message_text", "").lower()
    
    print(f"Requesting confirmation for Action: {action_label}")
    
    with confirmation_lock:
        pending_action = action_label
        waiting_for_confirmation = True

    threading.Thread(target=speak, args=(f"Do you want to open {action_label}? Move your face up and down for yes, or left and right for no.",)).start()

    return jsonify({"status": "confirmation requested"})

# WebSocket Global State
ws_clients = []

shared_frame = None
frame_lock = threading.Lock()

@app.route('/video_feed')
def video_feed():
    def generate():
        global shared_frame
        while True:
            with frame_lock:
                if shared_frame is None:
                    continue
                ret, jpeg = cv2.imencode('.jpg', shared_frame)
            if not ret:
                continue
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + jpeg.tobytes() + b'\r\n')
            time.sleep(0.04) # cap at ~25fps to save bandwidth
            
    return Response(generate(), mimetype='multipart/x-mixed-replace; boundary=frame')

@sock.route('/ws')
def tracking_ws(ws):
    ws_clients.append(ws)
    try:
        while True:
            # Just keep connection alive, camera tracking is handled via a background thread
            data = ws.receive()
            if data is None:
                break
    except Exception as e:
        print(f"WS error: {e}")
    finally:
        if ws in ws_clients:
            ws_clients.remove(ws)

def camera_tracking_loop():
    mp_face_mesh = mp.solutions.face_mesh
    face_mesh = mp_face_mesh.FaceMesh(max_num_faces=1, refine_landmarks=True)
    cap = cv2.VideoCapture(0)
    
    blink_controller = BlinkController()
    head_detector = HeadMovementDetector()
    global waiting_for_confirmation, pending_action

    while True:
        ret, frame = cap.read()
        if not ret:
            time.sleep(0.1)
            continue
            
        frame = cv2.flip(frame, 1)
        h, w, _ = frame.shape

        
        # Adding results parsing above requires it to be defined using process
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = face_mesh.process(frame_rgb)
        
        ear = get_ear_from_results(results)

        with confirmation_lock:
            in_confirmation = waiting_for_confirmation
            current_pending = pending_action

        if in_confirmation and results.multi_face_landmarks:
            if not head_detector.active:
                head_detector.start_detection()
                
            nose = results.multi_face_landmarks[0].landmark[1]
            movement = head_detector.process(nose.x, nose.y)
            
            if movement == "yes":
                threading.Thread(target=actually_execute_action, args=(current_pending,)).start()
                with confirmation_lock:
                    waiting_for_confirmation = False
                    pending_action = None
                head_detector.reset()
            elif movement == "no":
                threading.Thread(target=speak, args=("Action cancelled.",)).start()
                with confirmation_lock:
                    waiting_for_confirmation = False
                    pending_action = None
                head_detector.reset()

        elif len(ws_clients) > 0 and not in_confirmation:
            # 1. Blink Detection (2 long blinks)
            if blink_controller.process_frame(ear):
                for ws in ws_clients:
                    try:
                        # We send a "double_blink" to trigger selection on frontend
                        ws.send(json.dumps({"type": "blink", "pattern": "double_blink"}))
                    except:
                        pass
                time.sleep(0.5)

            # 2. Eye Tracking Gaze Coordinates
            gaze = get_gaze_position(frame, face_mesh)
            if gaze:
                # Gaze returns normalized 0.0-1.0 coords. Map roughly to screen resolution defaults (e.g. 1920x1080)
                # Ensure the React UI gets reasonable values
                gui_x = gaze[0] * 1920
                gui_y = gaze[1] * 1080
                for ws in ws_clients:
                    try:
                        ws.send(json.dumps({"type": "tracking", "x": gui_x, "y": gui_y}))
                    except:
                        pass
                        
        # Render the mesh and display the debug window
        if results.multi_face_landmarks:
            for face_landmarks in results.multi_face_landmarks:
                mp.solutions.drawing_utils.draw_landmarks(
                    image=frame,
                    landmark_list=face_landmarks,
                    connections=mp_face_mesh.FACEMESH_TESSELATION,
                    landmark_drawing_spec=None,
                    connection_drawing_spec=mp.solutions.drawing_styles.get_default_face_mesh_tesselation_style())

        global shared_frame
        with frame_lock:
            shared_frame = frame.copy()

        cv2.imshow("Eye Assist System - Camera Feed", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == '__main__':
    print("Starting FastAPI/Flask Server on port 8000...")
    # Run the Flask app in a background thread
    flask_thread = threading.Thread(target=lambda: app.run(debug=False, host='0.0.0.0', port=8000, threaded=True, use_reloader=False))
    flask_thread.start()
    
    # Face Login Phase
    logging.info("Starting login phase...")
    print("\n" + "="*30)
    print("  EYE ASSIST LOGIN PHASE")
    print("="*30)
    
    user_id = None
    try:
        from ai_modules.face_login import login_face
        user_id = login_face()
    except ImportError:
        logging.error("face_recognition library not found. Skipping face login.")
        print("\n[NOTICE] face_recognition library not found. Skipping biometric login.")
    except Exception as e:
        logging.error(f"Error during login: {e}")
        print(f"\n[ERROR] Login encounterd an issue: {e}")

    # Ensure we have an active user so the dashboard can load
    if not user_id:
        print("[INFO] No user logged in. Defaulting to Guest Patient (ID: 1)")
        set_user(1)
        user_id = 1
    
    logging.info(f"System active for Patient ID: {user_id}")
    print(f"\nWelcome! Active Patient ID: {user_id}")
    print("Starting Main Camera Tracking Loop...")
    
    try:
        camera_tracking_loop()
    except Exception as e:
        logging.error(f"Camera Loop Error: {e}")
        print(f"\n[CRITICAL] Camera tracking loop failed: {e}")
        print("Keeping Flask server running for UI access...")


    # Keep the main thread alive so the flask daemon thread continues (if it was daemon)
    # But since we removed daemon=True, we just join the flask thread or sleep.
    flask_thread.join()

