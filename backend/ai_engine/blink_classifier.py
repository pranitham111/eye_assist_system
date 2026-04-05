import time

class BlinkClassifier:
    def __init__(self, ear_threshold=0.20, frames_below_threshold=2):
        self.ear_threshold = ear_threshold
        self.frames_below_threshold = frames_below_threshold
        self.consecutive_frames = 0
        
        # Timing constants (in seconds)
        self.max_double_blink_gap = 0.5   # Max time between blinks to count as double
        self.max_triple_blink_gap = 0.8   # Max time for 3 blinks
        self.long_blink_duration = 0.7    # Min time holding eyelids closed for long blink
        
        self.state = 'OPEN'
        self.last_blink_time = 0.0
        self.blink_close_time = 0.0
        
        self.recent_blinks = [] # List of timestamps

    def process(self, current_ear):
        current_time = time.time()
        event = None

        if current_ear < self.ear_threshold:
            self.consecutive_frames += 1
            if self.state == 'OPEN' and self.consecutive_frames >= self.frames_below_threshold:
                self.state = 'CLOSED'
                self.blink_close_time = current_time
        else:
            if self.state == 'CLOSED':
                # Eye just opened
                self.state = 'OPEN'
                self.consecutive_frames = 0
                closed_duration = current_time - self.blink_close_time
                
                if closed_duration >= self.long_blink_duration:
                    event = "long_blink"
                    self.recent_blinks.clear()
                else:
                    # Normal blink
                    self.recent_blinks.append(current_time)
                    
                    # Clean up old blinks (older than 2 seconds)
                    self.recent_blinks = [t for t in self.recent_blinks if current_time - t <= 2.0]
                    
                    if len(self.recent_blinks) == 5:
                        gap = self.recent_blinks[-1] - self.recent_blinks[0]
                        if gap <= 3.0: # 5 blinks in 3 seconds
                            event = "emergency_blink"
                            self.recent_blinks.clear()
                    elif len(self.recent_blinks) == 3:
                        gap = self.recent_blinks[-1] - self.recent_blinks[0]
                        if gap <= self.max_triple_blink_gap:
                            event = "triple_blink"
                            self.recent_blinks.clear()
                    elif len(self.recent_blinks) == 2:
                        gap = self.recent_blinks[-1] - self.recent_blinks[0]
                        if gap <= self.max_double_blink_gap:
                            event = "double_blink"
                            # We don't clear here immediately because a triple blink might follow
            else:
                self.consecutive_frames = 0

        # If we have 2 blinks but the time window expired, we emit the double blink or drop it?
        # A bit tricky for triple blinks. In a real scenario we'd use a small timeout to "commit" 
        # to a double or single blink.
        
        # Here we just return the raw event strings directly at the moment they qualify.
        return event
