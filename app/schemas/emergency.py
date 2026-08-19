from enum import Enum
from typing import List
from pydantic import BaseModel, Field

class EmergencyType(str, Enum):
    MEDICAL = "MEDICAL"
    FIRE = "FIRE"
    ACCIDENT = "ACCIDENT"
    NATURAL_DISASTER = "NATURAL_DISASTER"

class SOSRequest(BaseModel):
    sos_id: str
    user_id: str
    latitude: float
    longitude: float
    emergency_type: EmergencyType
    severity: int = Field(..., ge=1, le=5)

class RankedVolunteerResult(BaseModel):
    volunteer_id: str
    name: str
    phone: str
    distance_km: float
    predicted_eta_minutes: float
    svsa_score: float
    skills: List[str]