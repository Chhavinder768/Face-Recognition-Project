from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

class Students(BaseModel):
    id: str
    name: str
    roll_number: str
    photo: str
    face_encoding: Optional[list] = None
    created_at: datetime = Field(default_factory=datetime.now)


class AttendanceRecord(BaseModel):
    id: str
    student_id: str
    timestamp: datetime = Field(default_factory=datetime.now)
    status: str = "Present"  # e.g., "present", "absent"p