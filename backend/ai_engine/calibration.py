import numpy as np

class GazeCalibrator:
    def __init__(self):
        self.is_calibrated = False
        # Store bounds: [x_min, x_max, y_min, y_max] based on user looking at screen edges
        self.x_min = 1.0
        self.x_max = 0.0
        self.y_min = 1.0
        self.y_max = 0.0
        
        # Temporary storage during calibration steps
        self.calibration_points = {
            "center": [],
            "left": [],
            "right": [],
            "up": [],
            "down": []
        }

    def add_point(self, position: str, x: float, y: float):
        if position in self.calibration_points:
            self.calibration_points[position].append((x, y))

    def compute_calibration(self):
        """
        Calculates the bounding box of pupil movement based on collected data.
        """
        # Average the points for each position
        avg_pts = {}
        for pos, pts in self.calibration_points.items():
            if len(pts) > 0:
                avg_pts[pos] = np.mean(pts, axis=0)

        if "left" in avg_pts and "right" in avg_pts:
            # Note: Webcam is typically mirrored. 
            # If x values are lower when looking right conceptually, min/max handles it.
            self.x_min = min(avg_pts["left"][0], avg_pts["right"][0])
            self.x_max = max(avg_pts["left"][0], avg_pts["right"][0])
            
        if "up" in avg_pts and "down" in avg_pts:
            self.y_min = min(avg_pts["up"][1], avg_pts["down"][1])
            self.y_max = max(avg_pts["up"][1], avg_pts["down"][1])

        # Add some padding to avoid extreme edges being unreachable
        x_pad = (self.x_max - self.x_min) * 0.1
        y_pad = (self.y_max - self.y_min) * 0.1
        
        self.x_min += x_pad
        self.x_max -= x_pad
        self.y_min += y_pad
        self.y_max -= y_pad

        # Prevent invalid bounds
        if self.x_min >= self.x_max: self.x_max = self.x_min + 0.01
        if self.y_min >= self.y_max: self.y_max = self.y_min + 0.01

        self.is_calibrated = True
        return True

    def map_to_screen(self, pupil_x, pupil_y, screen_w=1920, screen_h=1080):
        """
        Maps raw normalized pupil coordinates to screen pixels based on calibration.
        """
        if not self.is_calibrated:
            # Fallback naive mapping (assume user looking at center is 0.5, 0.5)
            # Typically pupil_x moves around 0.45 to 0.55
            mapped_x = (pupil_x - 0.4) * 5.0 
            mapped_y = (pupil_y - 0.4) * 5.0
            
            mapped_x = np.clip(mapped_x, 0.0, 1.0)
            mapped_y = np.clip(mapped_y, 0.0, 1.0)
            return int(mapped_x * screen_w), int(mapped_y * screen_h)

        # Scale based on bounds
        # X mapping (mirror aware)
        norm_x = (pupil_x - self.x_min) / (self.x_max - self.x_min)
        # Mirror the x coordinate because camera acts as mirror
        norm_x = 1.0 - norm_x 
        
        # Y mapping
        norm_y = (pupil_y - self.y_min) / (self.y_max - self.y_min)

        norm_x = np.clip(norm_x, 0.0, 1.0)
        norm_y = np.clip(norm_y, 0.0, 1.0)
        
        return int(norm_x * screen_w), int(norm_y * screen_h)

    def determine_direction(self, pupil_x, pupil_y):
        """
        Alternatively to raw pixels, returns a discrete focus grid direction: left/right/up/down
        """
        if not self.is_calibrated:
            return "center"
            
        norm_x = (pupil_x - self.x_min) / (self.x_max - self.x_min)
        norm_y = (pupil_y - self.y_min) / (self.y_max - self.y_min)
        
        # Mirror X
        norm_x = 1.0 - norm_x
        
        direction = "center"
        if norm_x < 0.33: direction = "left"
        elif norm_x > 0.66: direction = "right"
        elif norm_y < 0.33: direction = "up"
        elif norm_y > 0.66: direction = "down"
        
        return direction
