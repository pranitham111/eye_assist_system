from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from database import get_db_connection, init_db
from models import CaretakerCreate, PatientCreate, ShortcutCreate, MessageLog
import logging
import asyncio
import time

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Eye Assist Communication System API")

# Setup CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, restrict this
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize DB on startup
@app.on_event("startup")
def startup_event():
    init_db()

# --- REST Endpoints ---

@app.post("/register_caretaker")
def register_caretaker(caretaker: CaretakerCreate):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO caretakers (name, email, password_hash, phone) VALUES (?, ?, ?, ?)",
            (caretaker.name, caretaker.email, caretaker.password, caretaker.phone)
        )
        conn.commit()
        return {"status": "success", "message": "Caretaker registered"}
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        conn.close()

@app.post("/register_patient")
def register_patient(patient: PatientCreate):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO patients (caretaker_id, name, age, condition) VALUES (?, ?, ?, ?)",
            (patient.caretaker_id, patient.name, patient.age, patient.condition)
        )
        conn.commit()
        patient_id = cursor.lastrowid
        return {"status": "success", "patient_id": patient_id}
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        conn.close()

@app.post("/create_shortcut")
def create_shortcut(shortcut: ShortcutCreate):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO shortcuts (patient_id, phrase_text, icon_name, grid_position) VALUES (?, ?, ?, ?)",
            (shortcut.patient_id, shortcut.phrase_text, shortcut.icon_name, shortcut.grid_position)
        )
        conn.commit()
        return {"status": "success"}
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        conn.close()

@app.get("/patient_shortcuts/{patient_id}")
def get_patient_shortcuts(patient_id: int):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM shortcuts WHERE patient_id = ?", (patient_id,))
    rows = cursor.fetchall()
    conn.close()
    return {"shortcuts": [dict(r) for r in rows]}

@app.post("/message_send")
def message_send(message: MessageLog):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO message_history (patient_id, message_text) VALUES (?, ?)",
            (message.patient_id, message.message_text)
        )
        conn.commit()
        # Optionally trigger text-to-speech here or on frontend
        return {"status": "success"}
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        conn.close()

@app.get("/message_history/{patient_id}")
def get_message_history(patient_id: int):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM message_history WHERE patient_id = ? ORDER BY timestamp DESC", (patient_id,))
    rows = cursor.fetchall()
    conn.close()
    return {"history": [dict(r) for r in rows]}

from ai_engine.camera import camera_manager
from ai_engine.face_auth import face_authenticator
from ai_engine.eye_tracker import EyeTracker
from ai_engine.blink_classifier import BlinkClassifier
from ai_engine.calibration import GazeCalibrator
import cv2

# Global AI instances
eye_tracker = EyeTracker()
blink_classifier = BlinkClassifier()
gaze_calibrator = GazeCalibrator()

@app.post("/train_face_model")
def train_face_model(patient_id: int):
    # Instead of pulling from camera here, we use the active stream
    frames = []
    logger.info(f"Capturing dataset for patient {patient_id}")
    for _ in range(30):
        frame = camera_manager.get_frame()
        if frame is not None:
            frames.append(frame)
        time.sleep(0.1)
    
    saved = face_authenticator.collect_dataset(patient_id, frames)
    success = face_authenticator.train_model()
    
    if success:
        return {"status": "success", "message": f"Model trained with {saved} face images."}
    else:
        raise HTTPException(status_code=500, detail="Failed to train face model. Face not detected cleanly.")

@app.post("/login_face")
def login_face():
    # Attempt to authenticate using current camera frame
    for _ in range(10): # Try multiple frames if needed
        frame = camera_manager.get_frame()
        if frame is None:
            time.sleep(0.1)
            continue
            
        patient_id, conf = face_authenticator.authenticate(frame)
        if patient_id is not None:
            # Check DB to confirm patient exists
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM patients WHERE patient_id = ?", (patient_id,))
            row = cursor.fetchone()
            conn.close()
            
            if row:
                return {"status": "success", "patient_id": patient_id, "name": row['name'], "confidence": conf}
                
        time.sleep(0.2)
        
    # If loop finishes without return
    return {"status": "failed", "message": "Face not recognized."}

# --- WebSocket Server ---

class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"Client connected. Total: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
        logger.info(f"Client disconnected. Total: {len(self.active_connections)}")

    async def broadcast_json(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                pass # Client safely disconnected

manager = ConnectionManager()

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_json()
            # Handle incoming client events like calibration triggers if needed
            if data.get("type") == "calibrate_point":
                pos = data.get("position")
                # Add to GazeCalibrator if we wanted full feedback loop
                pass
    except WebSocketDisconnect:
        manager.disconnect(websocket)

async def real_streaming():
    camera_manager.start()
    
    while True:
        await asyncio.sleep(0.05) # ~20 FPS Broadcast Loop
        
        if len(manager.active_connections) == 0:
            continue
            
        frame = camera_manager.get_frame()
        if frame is None:
            continue
            
        # Process eye tracking
        avg_ear, pupil_x, pupil_y = eye_tracker.process_frame(frame)
        
        if avg_ear is not None:
            # 1. Process Blinks
            blink_event = blink_classifier.process(avg_ear)
            if blink_event:
                await manager.broadcast_json({"type": "blink", "pattern": blink_event})
                
            # 2. Process Gaze Tracking
            if pupil_x is not None and pupil_y is not None:
                screen_x, screen_y = gaze_calibrator.map_to_screen(pupil_x, pupil_y)
                direction = gaze_calibrator.determine_direction(pupil_x, pupil_y)
                
                await manager.broadcast_json({"type": "tracking", "x": screen_x, "y": screen_y})
                await manager.broadcast_json({"type": "direction", "value": direction})

@app.on_event("startup")
async def start_real_stream():
    # Attempt to load trained model on startup
    face_authenticator.train_model() 
    asyncio.create_task(real_streaming())

@app.on_event("shutdown")
def shutdown_event():
    camera_manager.stop()
