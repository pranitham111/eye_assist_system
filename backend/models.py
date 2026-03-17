from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class CaretakerCreate(BaseModel):
    name: str
    email: str
    password: str
    phone: Optional[str] = None

class PatientCreate(BaseModel):
    caretaker_id: int
    name: str
    age: int
    condition: str

class ShortcutCreate(BaseModel):
    patient_id: int
    phrase_text: str
    icon_name: str
    grid_position: str

class MessageLog(BaseModel):
    patient_id: int
    message_text: str
