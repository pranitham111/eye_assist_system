import cv2
import mediapipe as mp
import time
import json
import os

def run_calibration():
    mp_face_mesh = mp.solutions.face_mesh
    face_mesh = mp_face_mesh.FaceMesh(max_num_faces=1, refine_landmarks=True)
    cap = cv2.VideoCapture(0)

    state = 0
    state_start_time = 0
    
    baseline_x, baseline_y = None, None
    max_dy = 0.0
    max_dx = 0.0
    
    print("Starting Head Calibration Tool...")

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            continue
            
        frame = cv2.flip(frame, 1)
        h, w, _ = frame.shape
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = face_mesh.process(rgb)

        nose_x, nose_y = None, None
        if results.multi_face_landmarks:
            face = results.multi_face_landmarks[0]
            nose = face.landmark[1]
            nose_x, nose_y = nose.x, nose.y

        instruction = ""
        color = (0, 255, 255)

        if state == 0:
            instruction = "Look at camera. Press 's' to start calibration."
            if cv2.waitKey(1) & 0xFF == ord('s'):
                state = 1
                state_start_time = time.time()
                
        elif state == 1:
            instruction = "Keep head perfectly still... (Setting Baseline)"
            if time.time() - state_start_time > 2.0:
                if nose_x is not None:
                    baseline_x, baseline_y = nose_x, nose_y
                    state = 2
                    state_start_time = time.time()
                    max_dy = 0.0
                    
        elif state == 2:
            instruction = "Nod UP and DOWN continuously!"
            color = (0, 255, 0)
            if nose_y is not None and baseline_y is not None:
                dy = abs(nose_y - baseline_y)
                if dy > max_dy:
                    max_dy = dy
            
            # Show progress bar
            cv2.putText(frame, f"Max dy recorded: {max_dy:.4f}", (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            
            if time.time() - state_start_time > 5.0:
                state = 3
                state_start_time = time.time()
                
        elif state == 3:
            instruction = "Keep head still again... (Resetting)"
            if time.time() - state_start_time > 2.0:
                if nose_x is not None:
                    baseline_x, baseline_y = nose_x, nose_y
                    state = 4
                    state_start_time = time.time()
                    max_dx = 0.0
                    
        elif state == 4:
            instruction = "Shake head LEFT and RIGHT continuously!"
            color = (0, 165, 255)
            if nose_x is not None and baseline_x is not None:
                dx = abs(nose_x - baseline_x)
                if dx > max_dx:
                    max_dx = dx
                    
            cv2.putText(frame, f"Max dx recorded: {max_dx:.4f}", (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 165, 255), 2)

            if time.time() - state_start_time > 5.0:
                state = 5
                
        elif state == 5:
            # We take 40% of their MAX movement as the reliable threshold for trigger.
            # Minimum safety threshold 0.02
            final_dy_thresh = max(0.02, max_dy * 0.4)
            final_dx_thresh = max(0.02, max_dx * 0.4)
            
            data = {
                "vertical_threshold": final_dy_thresh,
                "horizontal_threshold": final_dx_thresh
            }
            
            with open("head_calibration.json", "w") as f:
                json.dump(data, f)
                
            instruction = "Saved! Press 'q' to exit. You can now use the app."
            color = (0, 255, 0)

        # Draw box at bottom for text
        cv2.rectangle(frame, (0, h - 80), (w, h), (0, 0, 0), -1)
        cv2.putText(frame, instruction, (20, h - 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
        
        cv2.imshow("Head Movement Calibration", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    run_calibration()
