import cv2
import mediapipe as mp
import time
import pyautogui
from ai_modules.blink_detection import LEFT_EYE, eye_aspect_ratio, detect_blink
from ai_modules.eye_tracking import get_gaze_position
from ai_modules.voice_command import listen_command
from frontend.dashboard.dashboard_interaction import DashboardInteraction
# You can also import backend.main if running Flask simultaneously, or run it separately.

def run_system():
    mp_face_mesh = mp.solutions.face_mesh
    face_mesh = mp_face_mesh.FaceMesh(max_num_faces=1, refine_landmarks=True)
    
    cap = cv2.VideoCapture(0)
    
    dashboard = DashboardInteraction()

    print("System started. Press 'q' to quit.")
    
    # Optional: Open the frontend dashboard in the browser
    import webbrowser
    import os
    index_path = f"file:///{os.path.abspath('frontend/dashboard/index.html')}"
    webbrowser.open(index_path)

    screen_w, screen_h = pyautogui.size()

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
        
        # Flip the frame for a selfie-view
        frame = cv2.flip(frame, 1)

        # Blink Detection
        if detect_blink(frame, face_mesh):
            # Try to grab current cursor position or simulate click based on regions
            # In a real scenario, you map cursor to UI elements.
            # Here we just pass an empty string and the dashboard handles pending actions.
            dashboard.handle_blink("unknown_button")
            time.sleep(1) # Prevent double click
        
        # Eye Tracking
        gaze = get_gaze_position(frame, face_mesh)
        if gaze:
            # Map normalized gazed coords to screen coords. 
            # (Note: This is a rough estimation and may need calibration)
            x = int(gaze[0] * screen_w)
            y = int(gaze[1] * screen_h)
            
            # Smooth out cursor movement here ideally
            # pyautogui.moveTo(x, y) # Disabled by default to avoid taking over cursor instantly.

        cv2.imshow("Eye Assist Camera", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    # Use try-except to catch any runtime errors the user mentioned.
    try:
        run_system()
    except Exception as e:
        print("An error occurred:", e)
