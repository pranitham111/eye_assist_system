import time
import json
import os

class HeadMovementDetector:
    def __init__(self):
        self.baseline_x = None
        self.baseline_y = None
        self.start_time = 0.0
        self.active = False
        
        self.vertical_thresh = 0.04
        self.horizontal_thresh = 0.04
        self.load_calibration()
        
    def load_calibration(self):
        calib_path = "head_calibration.json"
        if os.path.exists(calib_path):
            try:
                with open(calib_path, "r") as f:
                    data = json.load(f)
                    
                    # We cap the maximum threshold to 0.045 so they don't have to exaggerate their nods
                    # even if their calibration recorded a huge movement.
                    v_thresh = data.get("vertical_threshold", 0.04)
                    h_thresh = data.get("horizontal_threshold", 0.04)
                    
                    self.vertical_thresh = min(0.045, max(0.02, v_thresh))
                    self.horizontal_thresh = min(0.045, max(0.02, h_thresh))
                    
                    print(f"Loaded Head Calibration: V={self.vertical_thresh:.4f}, H={self.horizontal_thresh:.4f}")
            except Exception as e:
                print("Could not load calibration:", e)

    def reset(self):
        self.baseline_x = None
        self.baseline_y = None
        self.active = False
        
    def start_detection(self):
        self.reset()
        self.start_time = time.time()
        self.active = True
        self.load_calibration() # Reload each time to catch new calibrations immediately
        print("HeadMovementDetector started. Waiting for baseline...")
        
    def process(self, nose_x, nose_y):
        if not self.active:
            return None
            
        # Wait 1.0 second before establishing baseline to let user settle after voice prompt
        if time.time() - self.start_time < 1.0:
            self.baseline_x = nose_x
            self.baseline_y = nose_y
            return None
            
        if self.baseline_x is None:
            self.baseline_x = nose_x
            self.baseline_y = nose_y
            return None

        dx = nose_x - self.baseline_x
        dy = nose_y - self.baseline_y

        if abs(dx) > self.horizontal_thresh or abs(dy) > self.vertical_thresh:
            # We want one axis to clearly dominate to avoid ambiguous diagonal movements
            # Check ratio based on raw deltas, not thresholds
            if abs(dy) > abs(dx) * 1.2 and abs(dy) > self.vertical_thresh:
                print(f"Vertical head movement detected: dy={dy:.3f}, dx={dx:.3f}")
                return "yes"
            elif abs(dx) > abs(dy) * 1.2 and abs(dx) > self.horizontal_thresh:
                print(f"Horizontal head movement detected: dx={dx:.3f}, dy={dy:.3f}")
                return "no"
            
        return None
